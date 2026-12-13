from __future__ import annotations

import asyncio
import itertools
import json
import logging
import os
import re
import secrets
import time
import unicodedata
from collections import deque
from dataclasses import dataclass, field
from http import HTTPStatus

from websockets.asyncio.server import ServerConnection, broadcast, serve
from websockets.exceptions import ConnectionClosed

HOST = "0.0.0.0"
try:
    PORT = int(os.environ.get("PORT", "8765"))
except ValueError:
    PORT = 8765

MAX_ROOM_LEN = 20
MAX_USERNAME_LEN = 16
MAX_MESSAGE_LEN = 200
MAX_ROOM_USERS = 20
MAX_ROOMS = 1000
MAX_CONNECTIONS = 500

RATE_LIMIT_COUNT = 5
RATE_LIMIT_WINDOW = 3.0
MAX_FLOOD_HITS = 25
MAX_STRIKES = 5
INVITE_COOLDOWN = 3.0

MAX_FRAME_BYTES = 4096
JOIN_TIMEOUT = 10.0

MAX_LISTED_USERS = 100
USERS_COOLDOWN = 0.5
TYPING_COOLDOWN = 1.0
ZWJ = "\u200d"
NAME_TAKEN = "That username is already taken. Choose another one."

TOKEN_RE = re.compile(r"[0-9A-Za-z]{8,64}")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("sync")


@dataclass(eq=False)
class Client:
    ws: ServerConnection
    uid: int
    room: str | None = None
    username: str | None = None
    is_host: bool = False
    removed: bool = False
    sent: deque = field(default_factory=deque)
    strikes: int = 0
    flood_hits: int = 0
    last_invite: float = 0.0
    last_list: float = 0.0
    last_typing: float = 0.0
    is_typing: bool = False
    instance: str = ""


rooms: dict[str, set[ServerConnection]] = {}
room_keys: dict[str, str] = {}
clients: dict[ServerConnection, Client] = {}
online: dict[str, set[Client]] = {}
_uids = itertools.count(1)
_background: set[asyncio.Task] = set()


def spawn(coro) -> None:
    task = asyncio.create_task(coro)
    _background.add(task)
    task.add_done_callback(_background.discard)


def sanitize(value: object, max_len: int, keep_joiner: bool = False) -> str:
    if not isinstance(value, str):
        return ""
    cleaned = []
    for ch in value:
        if ch in "\t\r\n":
            cleaned.append(" ")
        elif keep_joiner and ch == ZWJ:
            cleaned.append(ch)
        elif unicodedata.category(ch).startswith("C"):
            continue
        else:
            cleaned.append(ch)
    return "".join(cleaned).strip()[:max_len].strip()


def encode(**payload: object) -> str:
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def system_message(text: str) -> str:
    return encode(type="system", message=text)


def error_message(text: str, code: str | None = None) -> str:
    if code:
        return encode(type="error", message=text, code=code)
    return encode(type="error", message=text)


def parse_payload(raw: object) -> dict | None:
    if not isinstance(raw, str):
        return None
    try:
        data = json.loads(raw)
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def is_rate_limited(client: Client) -> bool:
    now = time.monotonic()
    while client.sent and now - client.sent[0] > RATE_LIMIT_WINDOW:
        client.sent.popleft()
    if len(client.sent) >= RATE_LIMIT_COUNT:
        return True
    client.sent.append(now)
    return False


async def safe_send(ws: ServerConnection, payload: str) -> None:
    try:
        await ws.send(payload)
    except ConnectionClosed:
        pass


def name_key(name: str) -> str:
    return unicodedata.normalize("NFKC", name).casefold()


def claim_identity(client: Client, data: dict, username: str) -> bool:
    token = data.get("instance")
    client.instance = token if isinstance(token, str) and TOKEN_RE.fullmatch(token) else f"#{client.uid}"
    return all(peer.instance == client.instance for peer in online.get(name_key(username), ()))


def register(client: Client) -> None:
    online.setdefault(name_key(client.username), set()).add(client)


def unregister(client: Client) -> None:
    if client.username is None:
        return
    key = name_key(client.username)
    peers = online.get(key)
    if peers is None:
        return
    peers.discard(client)
    if not peers:
        del online[key]


def push_members(room: str) -> None:
    members = rooms.get(room)
    if not members:
        return
    listing = [{"id": clients[ws].uid, "name": clients[ws].username, "host": clients[ws].is_host}
               for ws in members]
    broadcast(members, encode(type="members", members=listing))


def leave_room(client: Client) -> None:
    room = client.room
    if room is None:
        return
    client.room = None
    members = rooms.get(room)
    if members is None:
        return
    members.discard(client.ws)
    if members:
        broadcast(members, system_message(f"{client.username} left"))
        push_members(room)
    else:
        rooms.pop(room, None)
        room_keys.pop(room, None)
    log.info("Leave: users_left=%d", len(members))


async def handle_hello(client: Client, data: dict) -> bool:
    username = sanitize(data.get("username"), MAX_USERNAME_LEN)
    if not username:
        await safe_send(client.ws, error_message("A username is required."))
        return False
    if not claim_identity(client, data, username):
        await safe_send(client.ws, error_message(NAME_TAKEN, "name_taken"))
        return False
    client.username = username
    register(client)
    return True


async def handle_join(client: Client, data: dict) -> bool:
    if data.get("type") != "join":
        await safe_send(client.ws, error_message("First message must be a join request."))
        return False

    room = sanitize(data.get("room"), MAX_ROOM_LEN).upper()
    username = sanitize(data.get("username"), MAX_USERNAME_LEN)
    if not room or not username:
        await safe_send(client.ws, error_message("A room code and a username are required."))
        return False
    if not claim_identity(client, data, username):
        await safe_send(client.ws, error_message(NAME_TAKEN, "name_taken"))
        return False

    creating = data.get("create") is True
    checking = data.get("check") is True
    host_key = data.get("host_key") if creating else None
    key_ok = isinstance(host_key, str) and TOKEN_RE.fullmatch(host_key) is not None

    members = rooms.get(room)
    if members is None:
        if not creating:
            await safe_send(client.ws, error_message("Room not found. Check the code and try again."))
            return False
        if len(rooms) >= MAX_ROOMS:
            await safe_send(client.ws, error_message("Server is busy. Try again later."))
            return False
    elif len(members) >= MAX_ROOM_USERS:
        await safe_send(client.ws, error_message(f"Room is full ({MAX_ROOM_USERS} users max)."))
        return False

    if checking:
        await safe_send(client.ws, encode(type="checked"))
        await client.ws.close(1000, "Check complete")
        return False

    if members is None:
        members = rooms[room] = set()
        room_keys[room] = host_key if key_ok else ""
    members.add(client.ws)
    client.room, client.username = room, username
    register(client)
    stored = room_keys.get(room, "")
    client.is_host = bool(key_ok and stored and secrets.compare_digest(host_key, stored))

    await safe_send(client.ws, encode(type="joined", room=room, id=client.uid, host=client.is_host,
                                      typing=True))
    await safe_send(client.ws, system_message(f"Joined the room ({len(members)} online)"))
    broadcast(members - {client.ws}, system_message(f"{username} joined"))
    push_members(room)
    log.info("Join: users=%d host=%s", len(members), client.is_host)
    return True


async def handle_chat(client: Client, data: dict) -> None:
    message = sanitize(data.get("message"), MAX_MESSAGE_LEN, keep_joiner=True)
    if not message:
        return

    if is_rate_limited(client):
        client.flood_hits += 1
        if client.flood_hits >= MAX_FLOOD_HITS:
            await client.ws.close(1008, "Flooding")
            return
        await safe_send(client.ws, error_message("You are sending messages too fast."))
        return

    broadcast(rooms.get(client.room, set()), encode(username=client.username, message=message))


async def handle_invite(client: Client, data: dict) -> None:
    if client.room is None:
        await safe_send(client.ws, error_message("Join a room before inviting players."))
        return
    name = sanitize(data.get("to"), MAX_USERNAME_LEN)
    if not name:
        await safe_send(client.ws, error_message("Enter a username to invite."))
        return
    now = time.monotonic()
    if now - client.last_invite < INVITE_COOLDOWN:
        await safe_send(client.ws, error_message("Please wait a moment before inviting again."))
        return
    targets = [peer.ws for peer in online.get(name_key(name), ()) if peer.room != client.room]
    if not targets:
        await safe_send(client.ws, error_message(f"{name} isn't online or is already in this room."))
        return
    client.last_invite = now
    broadcast(targets, encode(type="invite", sender=client.username, room=client.room))
    await safe_send(client.ws, system_message(f"Invite sent to {name}"))


async def handle_typing(client: Client, data: dict) -> None:
    members = rooms.get(client.room) if client.room is not None else None
    if not members:
        return
    typing = data.get("typing") is not False
    now = time.monotonic()
    if typing:
        if now - client.last_typing < TYPING_COOLDOWN:
            return
        client.last_typing = now
        client.is_typing = True
    elif client.is_typing:
        client.is_typing = False
    else:
        return
    broadcast(members - {client.ws}, encode(type="typing", id=client.uid, name=client.username, typing=typing))


async def handle_users(client: Client) -> None:
    now = time.monotonic()
    if now - client.last_list < USERS_COOLDOWN:
        return
    client.last_list = now
    own = name_key(client.username)
    listing = sorted(
        (key, next(iter(peers)).username)
        for key, peers in online.items()
        if key != own and all(peer.room != client.room for peer in peers)
    )[:MAX_LISTED_USERS]
    await safe_send(client.ws, encode(type="users", users=[name for _key, name in listing]))


async def handle_kick(client: Client, data: dict) -> None:
    if not client.is_host:
        await safe_send(client.ws, error_message("Only the host can remove members."))
        return
    target_id = data.get("id")
    target = None
    if isinstance(target_id, int) and not isinstance(target_id, bool):
        for ws in rooms.get(client.room, ()):
            if clients[ws].uid == target_id:
                target = clients[ws]
                break
    if target is None or target is client:
        await safe_send(client.ws, error_message("That member could not be removed."))
        return
    await safe_send(target.ws, encode(type="kicked", message="You were removed from the room by the host."))
    leave_room(target)
    target.removed = True
    spawn(target.ws.close(1008, "Removed by host"))


async def handle_delete(client: Client) -> None:
    if not client.is_host or client.room is None:
        await safe_send(client.ws, error_message("Only the host can delete the room."))
        return
    room = client.room
    members = list(rooms.pop(room, ()))
    room_keys.pop(room, None)
    broadcast(members, encode(type="closed", message="The host closed this room."))
    for ws in members:
        member = clients[ws]
        member.room = None
        member.removed = True
        spawn(ws.close(1000, "Room closed"))
    log.info("Room deleted by host (%d members removed)", len(members))


async def handler(ws: ServerConnection) -> None:
    if len(clients) >= MAX_CONNECTIONS:
        await ws.close(1013, "Server busy, try again later")
        return

    client = Client(ws, uid=next(_uids))
    clients[ws] = client
    try:
        try:
            raw = await asyncio.wait_for(ws.recv(), JOIN_TIMEOUT)
        except asyncio.TimeoutError:
            await ws.close(1008, "Join timeout")
            return
        data = parse_payload(raw)
        if data is None:
            await ws.close(1008, "Invalid join")
            return
        opener = handle_hello if data.get("type") == "hello" else handle_join
        if not await opener(client, data):
            await ws.close(1008, "Invalid join")
            return

        async for raw in ws:
            if client.removed:
                break
            data = parse_payload(raw)
            kind = data.get("type") if data else None
            if kind == "chat":
                await handle_chat(client, data)
            elif kind == "invite":
                await handle_invite(client, data)
            elif kind == "typing":
                await handle_typing(client, data)
            elif kind == "users":
                await handle_users(client)
            elif kind == "kick":
                await handle_kick(client, data)
            elif kind == "delete":
                await handle_delete(client)
            else:
                client.strikes += 1
                if client.strikes >= MAX_STRIKES:
                    await ws.close(1008, "Too many invalid messages")
                    return
                await safe_send(ws, error_message("Invalid message."))

    except ConnectionClosed:
        pass
    except Exception:
        log.exception("Unexpected error in connection handler")
    finally:
        clients.pop(ws, None)
        unregister(client)
        leave_room(client)


def health_check(connection: ServerConnection, request):
    if request.headers.get("Upgrade", "").lower() != "websocket":
        return connection.respond(HTTPStatus.OK, "Sync relay is running.\n")
    return None


async def main() -> None:
    async with serve(
        handler,
        HOST,
        PORT,
        max_size=MAX_FRAME_BYTES,
        compression=None,
        process_request=health_check,
    ):
        log.info("Relay listening on %s:%d", HOST, PORT)
        await asyncio.get_running_loop().create_future()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log.info("Shutting down.")
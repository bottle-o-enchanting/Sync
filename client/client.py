from __future__ import annotations

import asyncio
import base64
import ctypes
import hashlib
import io
import json
import os
import queue
import random
import re
import secrets
import subprocess
import sys
import tempfile
import threading
import time
import tkinter as tk
import unicodedata
from ctypes import wintypes
from pathlib import Path
from tkinter import font as tkfont
from tkinter import messagebox
from urllib.parse import urlparse
from urllib.request import Request, urlopen

if sys.platform != "win32":
    sys.exit("Sync only runs on Windows.")

import keyboard
import winsound

try:
    import emoji as emoji_lib
except ImportError:
    emoji_lib = None

try:
    from PIL import Image, ImageDraw, ImageFont, features as pil_features
except ImportError:
    Image = None
from websockets.asyncio.client import connect

APP_NAME = "Sync"
APP_VERSION = "1.0.0"
GITHUB_REPO = "bottle-o-enchanting/Sync"
INSTALLER_NAME = "Sync-Setup.exe"
DEFAULT_SERVER_URL = "wss://sync-smlc.onrender.com"

DEFAULT_HOTKEY = "0"
QUIT_HOTKEY = "ctrl+shift+q"
AUTO_MODE = "--auto" in sys.argv

ROOM_CODE_LEN = 6
ROOM_CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
MAX_USERNAME_LEN = 16
MAX_ROOM_LEN = 20
MAX_MESSAGE_LEN = 200

SHOW_SECONDS = 8.0
FADE_SECONDS = 1.0
MAX_HISTORY = 100
RECONNECT_DELAY = 5
GAME_CLOSED_CHECKS = 2
INVITE_SECONDS = 60

OVERLAY_WIDTH = 520
OVERLAY_HEIGHT = 380
OVERLAY_ALPHA = 0.93
OFFSET_LEFT = 12
OFFSET_BOTTOM = 72
GROUP_GAP = 6
BUTTON_GAP = 4

ACTIVE_POLL_MS = 40
FADE_POLL_MS = 100
IDLE_POLL_MS = 150
LAUNCHER_POLL_MS = 250
PRESENCE_DELAY_MS = 800
MAINTAIN_SECONDS = 3.0
WATCH_INTERVAL = 5
ECO_MODE = True

MIN_WIDTH = 320
MIN_HEIGHT = 220
MAX_WIDTH = 1600
MAX_HEIGHT = 1000
GRIP = 6
FONT_SIZE_BASE = 11
FONT_SIZE_MIN = 8
FONT_SIZE_MAX = 32
CAPS_SCAN = 58
TYPING_TTL = 5.0
TYPING_SEND_INTERVAL = 2.5
ZWJ = "\u200d"
EMOJI_PLACEHOLDER = "\ue000"
SKIN_TONES = re.compile("[\U0001F3FB-\U0001F3FF]")
USERS_REFRESH_SECONDS = 1.0
DROPDOWN_ROWS = 5
PICKER_WIDTH = 330
PICKER_HEIGHT = 250
PICKER_CELL = 34
PICKER_EMOJI = 22
FALLBACK_EMOJIS = tuple("😀😂🤣😊😍😘😎😭😡😱🤔😴👍👎👏🙏💪👀🔥💀🎉💯✅❌⭐💎🐷🐮🐔🍎🍞🎮")

SHIFT_KEYS = frozenset(("shift", "left shift", "right shift"))
CTRL_KEYS = frozenset(("ctrl", "left ctrl", "right ctrl"))
ALTGR_KEYS = frozenset(("alt gr", "right alt"))
MODIFIER_KEYS = SHIFT_KEYS | CTRL_KEYS | ALTGR_KEYS
PASS_KEYS = frozenset(("alt", "left alt", "windows", "left windows", "right windows"))
EDIT_KEYS = frozenset(("backspace", "delete", "left", "right", "home", "end"))

NATIVE_CHAT_GUARD = True
NATIVE_CHAT_KEYS = ("t", "/")
NATIVE_CHAT_TIMEOUT = 120

SIDE_WIDTH = 230
FORM_WIDTH = 340

KEY = "#010101"
C_BG = "#12151a"
C_SIDE = "#0c0f13"
C_PANEL = "#1a1f26"
C_EDGE = "#2a313b"
C_TEXT = "#e8ebef"
C_MUTED = "#8a94a0"
C_ACCENT = "#2f6fe4"
C_ACCENT_HI = "#4583ee"
C_BTN = "#262d36"
C_BTN_HI = "#323b46"
C_DANGER = "#b8433d"
C_DANGER_HI = "#d0544d"
C_ERROR = "#ff7b73"
C_OK = "#3fb950"
C_MSG_BG = "#0f1318"
C_MSG_FG = "#ffffff"
C_SYS_FG = "#e6c46a"
NAME_COLORS = ("#ff6b6b", "#ff922b", "#fcc419", "#c0eb75", "#69db7c", "#38d9a9", "#66d9e8",
               "#74c0fc", "#4c6ef5", "#9775fa", "#da77f2", "#f783ac", "#ffa8a8", "#d0a77c",
               "#ced4da", "#a9e34b")
FONT = "Segoe UI"
MONO = "Consolas"

LOGO_LARGE = "iVBORw0KGgoAAAANSUhEUgAAAEgAAABICAYAAABV7bNHAAALg0lEQVR42u2cf4wd1XXHP+femffmvbdr7w83DibCYKCxAePEDkSYpEYiAbdUjSq6jpNUsmgFQYQAlUopVds1jYoEihocfgQ3qbBLUyBbBZEIA0lwQ+qCcDCtF8eGOsTml4PBXnu9+96+NzP3nv4x761/4F/s867XXl/t+2fuzsy93znne7/nnJkrHLapdHVhenrEAZz3F2925CS6HNXPgb9Y1Z+O6u8wnpvI+yLmHTBrEflZrNVnN37rjD6Ari61PT14ED3k6Ye8cNcPLD2LHMCcW357PsbeIOr/SEzwMUyAugQ0Rb0b3/gYCxIgNgSfoj59W8X8CO8eWH/Pab86cK5HBVDXD9T2LBI35+YtbSKlb6jhqzYshT4eRF1NVcSLiiAqIDKuEUIVFa3/GbF5MbkWXFJOxLNctfx365edtbsx5yMCtKBbg+fukPSCr225xOZbVtqweK6r7kJVUwGLjHdAjoiXKjgRCWzUjksqm11tcMmG+896oTH3QwLU+IcLb3pzsQ2LK4GcSyqpiAk4CZuqT21YDIDYJZUlvd8+49EDQZID3erCG3/zRZuf/Ki6mnrvvIhYTuKmqs4Ya8TmxdX6F/feN+Oxfd3NAHR3q+lZJO4TN715kclPeti72Kt3erKDky1yYtU79S72Jj/p4U/c9OZFPYvEdXerySxIVViKXNy3s6Vqa+utzZ/pkiE3EcA50JJsWLDO1bZGLj9nbUfnIEtR07UIwx3iqzJ0Zxi1n5lxzsQCp2FJLqmkYdR+ZlWG7uQO8V2LMAIw++bffNyY0q9QB+rNYfXRSW5IiPGIxfvy+a8sm/GayYgovMXmWqx6pxMYHABR79TmWqwhvAVA5t3WNzmtll8Tk5uqLtYTXuccAzISmxP18fYgKn3cuFr58yYoTlUX+wkPTp2M1MXeBMWprlb+fOBVrgyMRQWVY3J96sw29s0rqB4DIxJUjMWlcmWA6qfVJYgizbCPkYy9arESp+CPxUg/1P2FXAD5nIBmYI2ciJAsGNdPByJMU01pBh5roFxTnIezPhJw9kcDJpfMGLG9oCj9Zc+v303Z+l6KNVDKC86P+JKimiLCtACkM0tZjIx/rIHdZc+FZ+a4fuEkLp0V0RIdHx8brCrPb6ry4NN7WL81pq1kRgiSSB2TTplz89vajOXsLnv+ZH6Jf/hyO/lwfHB8LVH+/t938R/Pl5sAKWtBM+DsqXg+N6fAXUs6hn0+SWHt5irb+hxjJapEYFqH5eJzIwILYSDctaSD3WXP6t4qk4ojd7dgZC4KiYO2kqV7cTuqGUlveCPmb/5tF5vejvEeNNOmYwKQNTDzYznu/NN2LpieQxW6F7fz8uvvUkvBysiGMiKAjIH+sucLv9fCtA6LKryz03HdAzt4v98xqWiOi2ttfCvmugd20HPbR5jWHjCtw7JwbpHv/2KQ9hG62ohnIsD8WRGq2RNcsXqAbX2O9pZsIMfj19Fi2NbnWLl6EJFME82fFTXl5iMCyCvkQ+G0dju89vVujYlCIT2OOfzUQRQKvVviYdc7rd2SD2XEusg04/eB2QtY6nR8hLkCidNhQALTXFnBcKqdAqiZFoyh5WPqj+Ngq8m+/cMS4SDa63D9JyxAItmkBspZRqUUZYGf7tuvMFDJkCtFBiN7I/PGirSnoqhq1m+OTeR+3AESgThRipHh8jklqrFnzaYaaN0iBJJUCQPhqnlFAH6xsTp8DAVXXxmv+GSBfCj818YqlaonF8qogxSMNjjOQWvR8N2vTWH29BwAT788xF8+tBMr2QTDQHjgq1O4ZGYegBderXHD8h3DGsur8s1rOlk4twDAK2/EXHv/Dio1xY6yJY0qSRuBwarn9+cWmT09R5Jm/LNwboF55+Spxkqlpiw4P+KSmXkSl4Uwl8zMs+D8iEpNqcbKvLPzLJxbwPks1ps9PccfzCsyOORHPTkXjAU7H+wB7/vUdR+iPvDYocK5scrHjaoFeYWWyPDUugrrt8aEQcY7q9ZVWPd6jSgnFPPCcxuqrNlUJbAQWFizqcpzG6oU80KUE9a9XuOpdUNYA2EA67fGrFpXoaVgmsocHncL0joRD1Y9f37vDi6dlacWK//9ag0rmWmJZCr8xuU7+cx5EQBrNlZxXgnqIbgV4a9W9vHE2jxRKKzZVGMo9uSCE5ykGyDlAiFJlSdfqiAcsMwrBDab6NMvV4DM6hrHGvpHgWfXV1GUUt6MCThjpoMa+aLJRYMeROg1Jjq5niZx/uAc1VoUBMnOHyMOGjMlrYdQ0Pu2I/V7z5i3U7HYKYCOI0D765fxUdFojEUOo6FGHSAhU7T9ZZ9VLgRO77SkTo9b2bmh3BOnnN6ZZTqVrCyVpCN/fCMDqD6Q9Vvj4Rsv/mwJrxnRBjZLXXzonxwdCPYg5wYWXL3k/MXPlIYfZO/WmMTpiLOKI1rFvEIhJ6xaN8R1V7RijDB/ZsTtV7dx9+P9OKdYK0dv43VRZC0U83LY1apc0w/2C8P3vP3qNi6dFdUT+cqql4Yo5Eaekx4RQFoHaNPbMf/ys0GuX9hKnCrXXtHK3LNzPPFihe273VFrFdXMCnYNev5nS0xr4eAgqcKnzsln/QekwKe2Wb5wcZF55+SJUyUXCN/9yQCvvhM3VV1tqvQMEKfK3Us6+MOLik1ziPOw9JFdPPzzQTpb95+U1PNGP7x9Kr87LTzitZ58qcKtK/rIBc2RYlNCUQRCK9y6oo/Nv0245vJW2krNKYdvfKWdUiQsf2aA9haDHvDOTzXOKhZe91ZV9m39Zc9Dzw6w/JkBcoEMZyOPC0AN14hC4b4n9/DjX1a47IICs6eHtJXsURFjwzLOmhpy9kcDklT566vbKEWGbz3Rn71GI/v/f4PMf/nrGgNDigH6yo4Nb8T8fEOVN95LmVQwWaqlyXW+6VCjMYC2kuG93Y4VqwfqCfijM20hI9PJRcOyazv57HkRtUT5+lWTaImEf+zZTWtkEPPB85Y+spverTHFvJA6RTUj+WHOOQbx2jGLxZzPUqft9VdgjnpsmoFZTZQbHtzBN6/p5MpPFqgmyjWXt9ISGf72+7so5OQDMqCUF1oLWU5J6y8QNqTGuAw1VPfWyf3R/jQrGeesICLc/L2d/PCFMlGYgdZ1aYl/+rMOUqckbn+t5HXvdRr3PdZR/riJxRqkG4XCbSv7+Nf/HCQKhVqiXPWpIvdfPwURqKUTOFj19QxjS8Gw9NFdfOepPeRDIU6zxP73bpxCKT+2scy4+w6sUeppKxrufryfwapy6x9PJnUwf2a032o2YdMdDe3T0WK4f9Uelj6yK4u1/N6k2UlR1TgWGcjOVsOK1YPc+lBfNmCTHZ/QFnSgfJgyydDzfJmv//MOBoc81mTvQ27ZnpAf5fJzALpTTNCpPtXx+gVz6jJL+sn/DvHWjvc5d1rIi/9XpZroKFU3VMUEoj7dGaiyzUjQqZo2+THC6FvS5KLh9XcTNr4VUxzN0o+iIoF4TbcZRF4UG6KCngjuFoVZKBHY0SNqFVRsCCIvGiP6jHqXfcxyArRGKDGavCOKqHcY0WeMzZd+6tPKdrE5g6oy0Vv2QZ3xaWW7zZd+atbd1dEPPG5yLSi4CY8POJNrAXh83V0d/QbAk9zj4kEnxgowka1IxVhx8aDzJPcAmK4uta8sm/GauvjBIGqzOt63cxlV7/IuiNqsuvjBV5bNeK2rS+2pjQX2Us/BNxZARLuBtfdO2WO8W6SQiAkEVT+RTEdMIAqJ8W7R2nun7OnOImI9tbnJ0WxuAtCzSNyCbg1675vxmEvKXxKbS2xYsKo+PYkNJ7VhwYrNJS4pf6n3vhmPLejWYN+NlvYLVp+7Q9IF3Rr0fvuMR5PqwGVedXNQ6AzqSKcnhU5SVVVNAYJCZ+BVNyfVgcsOtncQnNqi68Nv0bUPSqc2eeOIb4Wc2ibw/wEQjlfIJzZXvwAAAABJRU5ErkJggg=="
LOGO_SMALL = "iVBORw0KGgoAAAANSUhEUgAAABYAAAAWCAYAAADEtGw7AAADiUlEQVR42pWVT2hcVRTGf+feN5mZZPI/ow0BR4ziQmOhXXSjMS5dWBcyQhVciQupqXYbXGkL7myJICIWxJURF9KqC1dB0CoRaVZVqQYNbcyfJjPpJG/eu+e4eJOYfxh7l5dzvnvOd77zXalWzU9NSXjszI0Tzne9aZqOYqEEJvyvI4b4dXHRtIbaW9cuPHC1WjUvACOn56o+X/pYRAqabADG3R3B5YqY2WaI11+anaxMycj43HHn81dFxGsaBxHnAZwAh9VsoK0azDS4KO/NLGiIT0QOf875vA/NehBxXgTMoL6hBP1vXO+EjoIgAuC8pnHwbZ2ekJ6LQEY1bdgWaBoyIsYeLdLV7lDbX7i1Oqo1lO9+iREg8lvgDQMZjRCKmLXayRLefbmf/k7HYk3J+f2MC5AEKHc5Xqgrr3+4vAUBZoJIMdpK8w5uryvPP95Bb8nxzNsLRD57KCitdrPHvcu4TQN8MXEvTx8v8um3d+gtuRZ9RrSzkqAw0OW5Pt/EgL6SY33T6CwKzZDFtHnYaBqlgrCwplyfbzLQ5ffNw+0dSKqQz2XlOSccG86DQKXsqZQ9CBwbzuNcFtOWkwOH7DiAPxDixBjq83zyRpkjPZ6zJ7s5e7KbIz3Z3VCfJ04MkANVGR0gTcDI54Q/l1KePb/AzZXA+c9WAVipa+subXVmB65TtF+b0EwMIRvYjVsJ+ZywWNNMNQ5+u5lQKmR1NhPDu0OocA5u15UHB3OkaizWlEZsrNSVekNRM3IZzSzVlKDG8GCOlbri9oDL0TN/2V7hT77ST7FNuLW6Q8cG731Z44dfY158ssRTIwUGeyM2msrpD5b3LdIuKpxAGoxX31/miUcKdLdnZcSJcV854tJ4mefeWeDhoRw9HY4Ll9e49keTNBiRl3+XZC+wGdsBX800tg3GCTRi4/eFhEvjZf5eC3z90waXf2xw/z3RPtAWsOyyya2A7g633Vq2LPD59w0Wa8pHrw3wzc8b9HS4XTk7RStHx+cbOArY4cYeeVi9ozw0mGMzMZZqSuT2eImIoWw6sGkXtYuZhsOA0wDd7Y65xZTFA0AzT24XsGmnhAkNccukDwcPrZXf63pbRq8hDkqYcLMXKzOaxKeQaNO3lfzh30bG6W5eBd9W8ki0qUl8avZiZcZVq+ZnJytTmq6NmeoVxNdB7uLTE0N83VSvaLo2NjtZmapWzf8DMCqxSip9whwAAAAASUVORK5CYII="


def app_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def config_dir() -> Path:
    base = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA")
    folder = (Path(base) if base else Path.home()) / APP_NAME
    try:
        folder.mkdir(parents=True, exist_ok=True)
        return folder
    except OSError:
        return app_dir()


CONFIG_PATH = config_dir() / "config.json"
_LEGACY_CONFIG = app_dir() / "config.json"
if _LEGACY_CONFIG != CONFIG_PATH and _LEGACY_CONFIG.exists():

    try:
        if not CONFIG_PATH.exists():
            CONFIG_PATH.write_bytes(_LEGACY_CONFIG.read_bytes())
        _LEGACY_CONFIG.unlink()
    except OSError:
        pass
DEBUG = "--debug" in sys.argv or (app_dir() / "debug.txt").exists()
DEBUG_PATH = app_dir() / "sync_debug.log"


def dlog(message: str) -> None:
    if not DEBUG:
        return
    try:
        with open(DEBUG_PATH, "a", encoding="utf-8") as fh:
            fh.write(f"{time.strftime('%H:%M:%S')} {message}\n")
    except Exception:
        pass

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

user32.GetForegroundWindow.restype = wintypes.HWND
user32.SetForegroundWindow.argtypes = [wintypes.HWND]
user32.SetForegroundWindow.restype = wintypes.BOOL
user32.BringWindowToTop.argtypes = [wintypes.HWND]
user32.BringWindowToTop.restype = wintypes.BOOL
user32.IsWindow.argtypes = [wintypes.HWND]
user32.IsWindow.restype = wintypes.BOOL
user32.IsWindowVisible.argtypes = [wintypes.HWND]
user32.IsWindowVisible.restype = wintypes.BOOL
user32.IsIconic.argtypes = [wintypes.HWND]
user32.IsIconic.restype = wintypes.BOOL
user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
user32.ShowWindow.restype = wintypes.BOOL
user32.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
user32.FindWindowW.restype = wintypes.HWND
user32.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
user32.GetAncestor.restype = wintypes.HWND
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
user32.GetWindowThreadProcessId.restype = wintypes.DWORD
user32.AttachThreadInput.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.BOOL]
user32.AttachThreadInput.restype = wintypes.BOOL
user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
user32.GetWindowTextLengthW.restype = ctypes.c_int
user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.GetWindowTextW.restype = ctypes.c_int
user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
user32.GetWindowLongW.restype = ctypes.c_long
user32.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_long]
user32.SetWindowLongW.restype = ctypes.c_long
user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
                                ctypes.c_int, ctypes.c_int, wintypes.UINT]
user32.SetWindowPos.restype = wintypes.BOOL
user32.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.GetClientRect.restype = wintypes.BOOL
user32.ClientToScreen.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]
user32.ClientToScreen.restype = wintypes.BOOL
user32.EnumWindows.argtypes = [WNDENUMPROC, wintypes.LPARAM]
user32.EnumWindows.restype = wintypes.BOOL
user32.GetSystemMetrics.argtypes = [ctypes.c_int]
user32.GetSystemMetrics.restype = ctypes.c_int
user32.GetKeyboardLayout.argtypes = [wintypes.DWORD]
user32.GetKeyboardLayout.restype = wintypes.HKL
user32.MapVirtualKeyExW.argtypes = [wintypes.UINT, wintypes.UINT, wintypes.HKL]
user32.MapVirtualKeyExW.restype = wintypes.UINT
user32.ToUnicodeEx.argtypes = [wintypes.UINT, wintypes.UINT, ctypes.POINTER(ctypes.c_ubyte),
                               wintypes.LPWSTR, ctypes.c_int, wintypes.UINT, wintypes.HKL]
user32.ToUnicodeEx.restype = ctypes.c_int
user32.GetKeyState.argtypes = [ctypes.c_int]
user32.GetKeyState.restype = ctypes.c_short
user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
user32.GetAsyncKeyState.restype = ctypes.c_short
HOOKPROC = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)
user32.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOKPROC, wintypes.HMODULE, wintypes.DWORD]
user32.SetWindowsHookExW.restype = wintypes.HHOOK
user32.CallNextHookEx.argtypes = [wintypes.HHOOK, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM]
user32.CallNextHookEx.restype = ctypes.c_ssize_t
user32.UnhookWindowsHookEx.argtypes = [wintypes.HHOOK]
user32.UnhookWindowsHookEx.restype = wintypes.BOOL
user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
user32.GetMessageW.restype = ctypes.c_int
user32.PostThreadMessageW.argtypes = [wintypes.DWORD, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.PostThreadMessageW.restype = wintypes.BOOL
user32.OpenClipboard.argtypes = [wintypes.HWND]
user32.OpenClipboard.restype = wintypes.BOOL
user32.EmptyClipboard.restype = wintypes.BOOL
user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
user32.SetClipboardData.restype = wintypes.HANDLE
user32.CloseClipboard.restype = wintypes.BOOL
kernel32.GetCurrentThreadId.restype = wintypes.DWORD
kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
kernel32.GetModuleHandleW.restype = wintypes.HMODULE
kernel32.GetCurrentProcess.restype = wintypes.HANDLE
kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel32.OpenProcess.restype = wintypes.HANDLE
kernel32.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD,
                                                wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
kernel32.QueryFullProcessImageNameW.restype = wintypes.BOOL
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
kernel32.CloseHandle.restype = wintypes.BOOL
kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalLock.restype = wintypes.LPVOID
kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalUnlock.restype = wintypes.BOOL
kernel32.GlobalFree.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalFree.restype = wintypes.HGLOBAL

GWL_EXSTYLE = -20
WS_EX_TOPMOST = 0x00000008
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_LAYERED = 0x00080000
WS_EX_NOACTIVATE = 0x08000000
SWP_NOSIZE, SWP_NOMOVE, SWP_NOACTIVATE, SWP_FRAMECHANGED = 0x1, 0x2, 0x10, 0x20
HWND_TOPMOST = wintypes.HWND(-1)
GA_ROOT = 2
SW_RESTORE = 9
SM_XVIRTUALSCREEN, SM_YVIRTUALSCREEN, SM_CXVIRTUALSCREEN, SM_CYVIRTUALSCREEN = 76, 77, 78, 79
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
GMEM_MOVEABLE = 0x0002
CF_UNICODETEXT = 13
BEDROCK_PROCESS = "minecraft.windows.exe"


def window_title(hwnd) -> str:
    length = user32.GetWindowTextLengthW(hwnd)
    buf = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buf, length + 1)
    return buf.value


def process_name(hwnd) -> str:
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value)
    if not handle:
        return ""
    try:
        buf = ctypes.create_unicode_buffer(1024)
        size = wintypes.DWORD(len(buf))
        if kernel32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size)):
            return os.path.basename(buf.value).lower()
        return ""
    finally:
        kernel32.CloseHandle(handle)


def is_minecraft_window(hwnd) -> bool:
    if not hwnd:
        return False
    proc = process_name(hwnd)
    if proc:
        return proc == BEDROCK_PROCESS
    return window_title(hwnd) == "Minecraft"


def find_minecraft_window():
    hwnd = user32.FindWindowW(None, "Minecraft")
    if hwnd and is_minecraft_window(hwnd):
        return hwnd
    found: list = []

    def callback(candidate, _lparam):
        if user32.IsWindowVisible(candidate) and is_minecraft_window(candidate):
            found.append(candidate)
            return False
        return True

    user32.EnumWindows(WNDENUMPROC(callback), 0)
    return found[0] if found else None


def client_area(hwnd):
    rect = wintypes.RECT()
    point = wintypes.POINT(0, 0)
    if not user32.GetClientRect(hwnd, ctypes.byref(rect)):
        return None
    if not user32.ClientToScreen(hwnd, ctypes.byref(point)):
        return None
    return point.x, point.y, rect.right, rect.bottom


def force_foreground(hwnd) -> bool:
    if not hwnd or not user32.IsWindow(hwnd):
        return False
    if user32.IsIconic(hwnd):
        user32.ShowWindow(hwnd, SW_RESTORE)
    foreground = user32.GetForegroundWindow()
    current_tid = kernel32.GetCurrentThreadId()
    foreground_tid = user32.GetWindowThreadProcessId(foreground, None) if foreground else 0
    attached = False
    if foreground_tid and foreground_tid != current_tid:
        attached = bool(user32.AttachThreadInput(current_tid, foreground_tid, True))
    try:
        user32.BringWindowToTop(hwnd)
        user32.SetForegroundWindow(hwnd)
    finally:
        if attached:
            user32.AttachThreadInput(current_tid, foreground_tid, False)
    return user32.GetForegroundWindow() == hwnd


def set_overlay_mode(hwnd, interactive: bool, focusable: bool = True) -> None:
    style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
    style |= WS_EX_LAYERED | WS_EX_TOOLWINDOW | WS_EX_TOPMOST
    if interactive:
        style &= ~WS_EX_TRANSPARENT
        if focusable:
            style &= ~WS_EX_NOACTIVATE
        else:
            style |= WS_EX_NOACTIVATE
    else:
        style |= WS_EX_TRANSPARENT | WS_EX_NOACTIVATE
    user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)
    user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0,
                        SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_FRAMECHANGED)


def translate_key(scan_code: int, shift: bool, altgr: bool, caps: bool) -> str:
    layout = (user32.GetKeyboardLayout(user32.GetWindowThreadProcessId(user32.GetForegroundWindow(), None))
              or user32.GetKeyboardLayout(0))
    vk = user32.MapVirtualKeyExW(scan_code, 3, layout)
    if not vk:
        return ""
    state = (ctypes.c_ubyte * 256)()
    state[0x10] = 0x80 if shift else 0
    state[0x14] = 1 if caps else 0
    if altgr:
        state[0x11] = state[0x12] = 0x80
    buf = ctypes.create_unicode_buffer(8)
    count = user32.ToUnicodeEx(vk, scan_code, state, buf, len(buf), 4, layout)
    return buf.value[:count] if count > 0 else ""


def key_down(vk: int) -> bool:
    return bool(user32.GetAsyncKeyState(vk) & 0x8000)


WH_KEYBOARD_LL = 13
WM_QUIT = 0x0012
WM_KEYUP, WM_SYSKEYUP = 0x0101, 0x0105
LLKHF_INJECTED = 0x10

VK_NAMES = {
    0x08: "backspace", 0x09: "tab", 0x0D: "enter", 0x1B: "esc", 0x20: "space",
    0x21: "page up", 0x22: "page down", 0x23: "end", 0x24: "home",
    0x25: "left", 0x26: "up", 0x27: "right", 0x28: "down", 0x2E: "delete",
    0x14: "caps lock", 0x10: "shift", 0xA0: "shift", 0xA1: "right shift",
    0x11: "ctrl", 0xA2: "ctrl", 0xA3: "right ctrl",
    0x12: "alt", 0xA4: "alt", 0xA5: "alt gr",
    0x5B: "left windows", 0x5C: "right windows",
}
KEYPAD_NAMES = {0x6A: "*", 0x6B: "+", 0x6D: "-", 0x6E: ".", 0x6F: "/"}


def vk_name(vk: int) -> tuple[str, bool]:
    if 0x41 <= vk <= 0x5A or 0x30 <= vk <= 0x39:
        return chr(vk).lower(), False
    if 0x60 <= vk <= 0x69:
        return str(vk - 0x60), True
    if vk in KEYPAD_NAMES:
        return KEYPAD_NAMES[vk], True
    return VK_NAMES.get(vk, f"vk{vk:02x}"), False


class KBDLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [("vkCode", wintypes.DWORD), ("scanCode", wintypes.DWORD), ("flags", wintypes.DWORD),
                ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


class KeyEvent:
    __slots__ = ("name", "scan_code", "event_type", "is_keypad")

    def __init__(self, name: str, scan_code: int, event_type: str, is_keypad: bool) -> None:
        self.name, self.scan_code, self.event_type, self.is_keypad = name, scan_code, event_type, is_keypad


class LowLevelKeyboardHook(threading.Thread):

    def __init__(self, handler) -> None:
        super().__init__(daemon=True)
        self.handler = handler
        self.ready = threading.Event()
        self.thread_id = 0
        self.hook = None
        self._proc = HOOKPROC(self._callback)

    def _callback(self, code, wparam, lparam):
        try:
            if code == 0:
                info = ctypes.cast(lparam, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
                if not info.flags & LLKHF_INJECTED:
                    down = wparam not in (WM_KEYUP, WM_SYSKEYUP)
                    if self.handler(info.vkCode, info.scanCode, down):
                        return 1
        except Exception:
            pass
        return user32.CallNextHookEx(self.hook, code, wparam, lparam)

    def run(self) -> None:
        self.thread_id = kernel32.GetCurrentThreadId()
        self.hook = user32.SetWindowsHookExW(WH_KEYBOARD_LL, self._proc,
                                             kernel32.GetModuleHandleW(None), 0)
        self.ready.set()
        if not self.hook:
            return
        msg = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            pass
        user32.UnhookWindowsHookEx(self.hook)

    def stop(self) -> None:
        if self.thread_id:
            user32.PostThreadMessageW(self.thread_id, WM_QUIT, 0, 0)


def keep_on_top(hwnd) -> None:
    user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE)


def top_level(widget: tk.Misc):
    return user32.GetAncestor(widget.winfo_id(), GA_ROOT) or widget.winfo_id()


def dark_title_bar(root: tk.Tk) -> None:
    try:
        root.update_idletasks()
        value = ctypes.c_int(1)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            ctypes.c_void_p(top_level(root)), 20, ctypes.byref(value), ctypes.sizeof(value))
    except Exception:
        pass


def enable_eco_mode() -> None:
    class PowerThrottling(ctypes.Structure):
        _fields_ = [("Version", wintypes.ULONG), ("ControlMask", wintypes.ULONG),
                    ("StateMask", wintypes.ULONG)]

    try:
        state = PowerThrottling(1, 1, 1)
        kernel32.SetProcessInformation.argtypes = [wintypes.HANDLE, ctypes.c_int,
                                                   ctypes.c_void_p, wintypes.DWORD]
        kernel32.SetProcessInformation(kernel32.GetCurrentProcess(), 4,
                                       ctypes.byref(state), ctypes.sizeof(state))
    except Exception:
        pass


def copy_to_clipboard(root: tk.Misc, text: str) -> None:
    try:
        data = text.encode("utf-16-le") + b"\x00\x00"
        handle = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data))
        pointer = kernel32.GlobalLock(handle)
        ctypes.memmove(pointer, data, len(data))
        kernel32.GlobalUnlock(handle)
        opened = False
        for _ in range(5):
            if user32.OpenClipboard(top_level(root)):
                opened = True
                break
            time.sleep(0.02)
        if not opened:
            kernel32.GlobalFree(handle)
            raise OSError("clipboard busy")
        try:
            user32.EmptyClipboard()
            if not user32.SetClipboardData(CF_UNICODETEXT, handle):
                kernel32.GlobalFree(handle)
        finally:
            user32.CloseClipboard()
    except Exception:
        try:
            root.clipboard_clear()
            root.clipboard_append(text)
            root.update()
        except tk.TclError:
            pass


class FLASHWINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.UINT), ("hwnd", wintypes.HWND), ("dwFlags", wintypes.DWORD),
                ("uCount", wintypes.UINT), ("dwTimeout", wintypes.DWORD)]


user32.FlashWindowEx.argtypes = [ctypes.POINTER(FLASHWINFO)]
user32.FlashWindowEx.restype = wintypes.BOOL
FLASHW_TRAY_UNTIL_FOREGROUND = 0x2 | 0xC


def flash_taskbar(hwnd) -> None:
    if hwnd and user32.IsWindow(hwnd):
        info = FLASHWINFO(ctypes.sizeof(FLASHWINFO), hwnd, FLASHW_TRAY_UNTIL_FOREGROUND, 0, 0)
        user32.FlashWindowEx(ctypes.byref(info))


def play_invite_sound() -> None:
    try:
        winsound.PlaySound("SystemNotification", winsound.SND_ALIAS | winsound.SND_ASYNC)
    except RuntimeError:
        pass


def emojize(text: str) -> str:
    if emoji_lib is None or ":" not in text:
        return text
    try:
        return emoji_lib.emojize(text, language="alias")
    except TypeError:
        try:
            return emoji_lib.emojize(text, use_aliases=True)
        except Exception:
            return text
    except Exception:
        return text


def clean_text(value: object, max_len: int, joiner: bool = False) -> str:
    if not isinstance(value, str):
        return ""
    out = []
    for ch in value:
        if ch in "\t\r\n":
            out.append(" ")
        elif joiner and ch == ZWJ:
            out.append(ch)
        elif not unicodedata.category(ch).startswith("C"):
            out.append(ch)
    return "".join(out).strip()[:max_len].strip()


def blend(c1: str, c2: str, t: float) -> str:
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def wrap_text(text: str, measure, max_px: int) -> str:
    lines: list[str] = []
    cur = ""
    for token in re.findall(r"\s+|\S+", text):
        if measure(cur + token) <= max_px:
            cur += token
        elif token.isspace():
            lines.append(cur.rstrip())
            cur = ""
        elif measure(token) <= max_px:
            if cur.strip():
                lines.append(cur.rstrip())
            cur = token
        else:
            for ch in token:
                if cur and measure(cur + ch) > max_px:
                    lines.append(cur)
                    cur = ""
                cur += ch
    if cur.strip():
        lines.append(cur.rstrip())
    return "\n".join(lines)


UPDATES_ENABLED = getattr(sys, "frozen", False) and not GITHUB_REPO.startswith("YOUR_")
_update_state: dict = {"info": None, "asked": False}


def version_tuple(text: str) -> tuple[int, ...]:
    return tuple(int(n) for n in re.findall(r"\d+", text)[:4])


def fetch_update() -> None:
    try:
        request = Request(f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest",
                          headers={"Accept": "application/vnd.github+json",
                                   "User-Agent": f"{APP_NAME}/{APP_VERSION}"})
        with urlopen(request, timeout=10) as response:
            release = json.load(response)
        tag = str(release.get("tag_name", ""))
        if version_tuple(tag) <= version_tuple(APP_VERSION):
            return
        prefix = f"https://github.com/{GITHUB_REPO}/releases/download/"
        for asset in release.get("assets", ()):
            url = str(asset.get("browser_download_url", ""))
            if asset.get("name") == INSTALLER_NAME and url.startswith(prefix):
                digest = str(asset.get("digest") or "")
                _update_state["info"] = {
                    "version": tag.lstrip("vV"), "url": url, "size": asset.get("size"),
                    "sha256": digest.split(":", 1)[1].lower() if digest.startswith("sha256:") else "",
                }
                return
    except Exception as exc:
        dlog(f"update check failed: {exc}")


def download_update(info: dict) -> Path | None:
    try:
        folder = Path(tempfile.gettempdir()) / f"{APP_NAME}-update"
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / INSTALLER_NAME
        digest = hashlib.sha256()
        size = 0
        with urlopen(Request(info["url"], headers={"User-Agent": f"{APP_NAME}/{APP_VERSION}"}),
                     timeout=30) as response, open(target, "wb") as out:
            while chunk := response.read(1 << 16):
                out.write(chunk)
                digest.update(chunk)
                size += len(chunk)
        if info["size"] and size != info["size"]:
            return None
        if info["sha256"] and digest.hexdigest() != info["sha256"]:
            return None
        return target
    except Exception as exc:
        dlog(f"update download failed: {exc}")
        return None


def install_update(installer: Path) -> None:
    relaunch = " /ARGS=--auto" if AUTO_MODE else ""
    command = (f'cmd /c "ping -n 3 127.0.0.1 >nul & "{installer}" /VERYSILENT /SUPPRESSMSGBOXES '
               f'/NORESTART /CLOSEAPPLICATIONS /UPDATE=1{relaunch}"')
    subprocess.Popen(command, creationflags=0x08000000 | 0x00000008, close_fds=True)
    os._exit(0)


def new_room_code() -> str:
    return "".join(secrets.choice(ROOM_CODE_ALPHABET) for _ in range(ROOM_CODE_LEN))


def new_host_key() -> str:
    return secrets.token_hex(16)


def load_config() -> dict:
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def update_config(**changes) -> None:
    data = load_config()
    data.update(changes)
    try:
        CONFIG_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except OSError:
        pass


def save_settings(saved: dict, **changes) -> dict:
    update_config(**changes)
    return {**saved, **load_config(), **changes}


def client_id() -> str:
    value = load_config().get("client_id")
    if isinstance(value, str) and re.fullmatch(r"[0-9A-Za-z]{8,64}", value):
        return value
    value = secrets.token_hex(16)
    update_config(client_id=value)
    return value


CLIENT_ID = client_id()


def clamp_size(raw: object) -> tuple[int, int]:
    if isinstance(raw, (list, tuple)) and len(raw) == 2 and all(isinstance(v, (int, float)) for v in raw):
        return (max(MIN_WIDTH, min(MAX_WIDTH, int(raw[0]))),
                max(MIN_HEIGHT, min(MAX_HEIGHT, int(raw[1]))))
    return OVERLAY_WIDTH, OVERLAY_HEIGHT


def runtime_config(saved: dict) -> dict:
    create = bool(saved.get("create"))
    raw = saved.get("offset")
    offset = (0, 0)
    if isinstance(raw, (list, tuple)) and len(raw) == 2 and all(isinstance(v, (int, float)) for v in raw):
        offset = (int(raw[0]), int(raw[1]))
    return {
        "server_url": str(saved.get("server_url") or DEFAULT_SERVER_URL),
        "username": saved["username"],
        "room": saved["room"],
        "create": create,
        "host_key": str(saved.get("host_key") or "") if create else "",
        "hotkey": saved["hotkey"],
        "offset": offset,
        "size": clamp_size(saved.get("size")),
        "minecraft_only": saved.get("minecraft_only") is not False,
        "keep_open": saved.get("keep_open") is True,
        "no_pause": saved.get("no_pause") is not False,
    }


class EmojiRenderer:

    def __init__(self) -> None:
        self.font = None
        self.size = 96
        self.shaping = False
        self._glyphs: dict = {}
        self._flat: dict = {}
        self._photos: dict = {}
        if Image is None or emoji_lib is None:
            dlog("emoji renderer off: Pillow or emoji package missing")
            return
        path = os.environ.get("SYNC_EMOJI_FONT") or os.path.join(
            os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "seguiemj.ttf")
        for size in (96, 109, 128):
            try:
                self.font = ImageFont.truetype(path, size)
                self.size = size
                break
            except Exception:
                continue
        try:
            self.shaping = bool(pil_features.check("raqm"))
        except Exception:
            self.shaping = False
        dlog(f"emoji renderer {'on' if self.font else 'off (font not found)'}: {path}, shaping={self.shaping}")

    @property
    def available(self) -> bool:
        return self.font is not None

    def _glyph(self, text: str):
        if text in self._glyphs:
            return self._glyphs[text]
        image = None
        try:
            shown = text
            if not self.shaping:
                shown = SKIN_TONES.sub("", text.split(ZWJ)[0]).replace("\ufe0f", "") or text
            width = int(self.font.getlength(shown)) + 16
            canvas = Image.new("RGBA", (max(width, 16), self.size * 2), (0, 0, 0, 0))
            ImageDraw.Draw(canvas).text((8, 8), shown, font=self.font, embedded_color=True)
            box = canvas.getbbox()
            image = canvas.crop(box) if box else None
        except Exception as exc:
            dlog(f"emoji render failed for {text!r}: {exc}")
        self._glyphs[text] = image
        return image

    def _flat_image(self, text: str, px: int, bg: str):
        key = (text, px, bg)
        if key not in self._flat:
            glyph = self._glyph(text)
            result = None
            if glyph is not None:
                scale = px / max(glyph.size)
                size = (max(1, round(glyph.width * scale)), max(1, round(glyph.height * scale)))
                resample = getattr(Image, "Resampling", Image).LANCZOS
                small = glyph.resize(size, resample)
                tile = Image.new("RGBA", (px, px), tuple(int(bg[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
                tile.alpha_composite(small, ((px - size[0]) // 2, (px - size[1]) // 2))
                result = tile.convert("RGB")
            self._flat[key] = result
        return self._flat[key]

    def photo(self, master, text: str, px: int, level: float = 0.0, bg: str = C_MSG_BG):
        step = round(level * 10)
        key = (text, px, step, bg)
        if key not in self._photos:
            flat = self._flat_image(text, px, bg)
            photo = None
            if flat is not None:
                if step:
                    veil = Image.new("RGB", flat.size, tuple(int(KEY[i:i + 2], 16) for i in (1, 3, 5)))
                    flat = Image.blend(flat, veil, step / 10)
                buf = io.BytesIO()
                flat.save(buf, "PNG")
                photo = tk.PhotoImage(master=master, data=base64.b64encode(buf.getvalue()))
            self._photos[key] = photo
        return self._photos[key]


def picker_emojis(shaping: bool) -> list[str]:
    if emoji_lib is None:
        return list(FALLBACK_EMOJIS)

    build = getattr(sys, "getwindowsversion", lambda: None)()
    newest = 15 if build is not None and build.build >= 22000 else 12
    found = []
    for char, info in emoji_lib.EMOJI_DATA.items():
        if info.get("status") != emoji_lib.STATUS["fully_qualified"] or info.get("E", 0) > newest:
            continue
        if SKIN_TONES.search(char) or "\U0001F1E6" <= char[0] <= "\U0001F1FF":
            continue
        if not shaping and (ZWJ in char or "\u20e3" in char):
            continue
        if clean_text(char, 32, joiner=True) == char:
            found.append(char)

    def order(char: str):
        code = ord(char[0])
        if 0x1F600 <= code <= 0x1F64F:
            return 0, char
        if 0x1F910 <= code <= 0x1F97A:
            return 1, char
        return (2 if code >= 0x1F300 else 3), char

    return sorted(found, key=order)


class EmojiPicker(tk.Frame):

    def __init__(self, parent, renderer: EmojiRenderer, pick, scale: float) -> None:
        super().__init__(parent, bg=C_MSG_BG, highlightthickness=1, highlightbackground=C_ACCENT)
        self.renderer, self.pick = renderer, pick
        self.cell, self.px = int(PICKER_CELL * scale), int(PICKER_EMOJI * scale)
        self.chars: list[str] = []
        self.columns = 1
        self._hover = None
        self.canvas = tk.Canvas(self, bg=C_MSG_BG, highlightthickness=0, bd=0, cursor="hand2",
                                yscrollincrement=self.cell)
        bar = tk.Scrollbar(self, orient="vertical", command=self._scroll_to, width=int(12 * scale))
        self.canvas.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda _e: self._layout())
        self.canvas.bind("<Motion>", self._motion)
        self.canvas.bind("<Leave>", lambda _e: self._highlight(None))
        self.canvas.bind("<ButtonRelease-1>", self._click)

    def _layout(self) -> None:
        if not self.chars:
            self.chars = picker_emojis(self.renderer.shaping or not self.renderer.available)
        self.columns = max(1, self.canvas.winfo_width() // self.cell)
        rows = -(-len(self.chars) // self.columns)
        self.canvas.configure(scrollregion=(0, 0, self.columns * self.cell, rows * self.cell))
        self._draw()

    def _draw(self) -> None:
        canvas, cell = self.canvas, self.cell
        canvas.delete("all")
        self._hover = None
        top = max(0, int(canvas.canvasy(0)) // cell)
        bottom = int(canvas.canvasy(canvas.winfo_height())) // cell + 1
        for index in range(top * self.columns, min(len(self.chars), bottom * self.columns)):
            row, column = divmod(index, self.columns)
            x, y = column * cell + cell // 2, row * cell + cell // 2
            char = self.chars[index]
            photo = (self.renderer.photo(self, char, self.px, bg=C_MSG_BG)
                     if self.renderer.available else None)
            if photo is not None:
                canvas.create_image(x, y, image=photo)
            else:
                canvas.create_text(x, y, text=char, fill=C_TEXT, font=("Segoe UI Emoji", 14))

    def _scroll_to(self, *args) -> None:
        self.canvas.yview(*args)
        self._draw()

    def scroll(self, rows: int) -> None:
        self.canvas.yview_scroll(rows, "units")
        self._draw()

    def _index_at(self, event):
        column = int(self.canvas.canvasx(event.x)) // self.cell
        row = int(self.canvas.canvasy(event.y)) // self.cell
        index = row * self.columns + column
        return index if 0 <= column < self.columns and 0 <= index < len(self.chars) else None

    def _highlight(self, index) -> None:
        if index == self._hover:
            return
        self._hover = index
        self.canvas.delete("hover")
        if index is not None:
            row, column = divmod(index, self.columns)
            x, y = column * self.cell, row * self.cell
            self.canvas.create_rectangle(x, y, x + self.cell, y + self.cell, fill=C_BTN_HI,
                                         outline="", tags="hover")
            self.canvas.tag_lower("hover")

    def _motion(self, event) -> None:
        self._highlight(self._index_at(event))

    def _click(self, event) -> None:
        index = self._index_at(event)
        if index is not None:
            self.pick(self.chars[index])


class FlatButton(tk.Label):
    STYLES = {"normal": (C_BTN, C_BTN_HI), "accent": (C_ACCENT, C_ACCENT_HI),
              "danger": (C_DANGER, C_DANGER_HI)}

    def __init__(self, parent, text: str, command, style: str = "normal",
                 font=(FONT, 10, "bold"), padx: int = 14, pady: int = 6) -> None:
        self._base, self._hover = self.STYLES[style]
        super().__init__(parent, text=text, bg=self._base, fg=C_TEXT, font=font, padx=padx,
                         pady=pady, cursor="hand2", bd=0)
        self._command = command
        self._enabled = True
        self.bind("<Enter>", lambda _e: self._enabled and self.configure(bg=self._hover))
        self.bind("<Leave>", lambda _e: self.configure(bg=self._base))
        self.bind("<ButtonRelease-1>", self._clicked)

    def _clicked(self, event) -> None:
        if self._enabled and 0 <= event.x < self.winfo_width() and 0 <= event.y < self.winfo_height():
            self._command()

    def set_style(self, style: str) -> None:
        self._base, self._hover = self.STYLES[style]
        self.configure(bg=self._base)

    def set_enabled(self, enabled: bool) -> None:
        self._enabled = enabled
        self.configure(bg=self._base if enabled else C_BTN, fg=C_TEXT if enabled else C_MUTED,
                       cursor="hand2" if enabled else "arrow")


def make_entry(parent, variable: tk.StringVar, font=(FONT, 11), **kwargs) -> tk.Entry:
    return tk.Entry(parent, textvariable=variable, font=font, bg=C_PANEL, fg=C_TEXT,
                    insertbackground=C_TEXT, relief="flat", highlightthickness=1,
                    highlightbackground=C_EDGE, highlightcolor=C_ACCENT, **kwargs)


def make_check(parent, text: str, variable: tk.BooleanVar) -> tk.Checkbutton:
    return tk.Checkbutton(parent, text=text, variable=variable, font=(FONT, 10), fg=C_TEXT,
                          bg=C_BG, activeforeground=C_TEXT, activebackground=C_BG,
                          selectcolor=C_PANEL, highlightthickness=0, bd=0, cursor="hand2",
                          anchor="w")


def logo_label(parent: tk.Misc, data: str, bg: str) -> tk.Label:
    image = tk.PhotoImage(master=parent, data=data)
    label = tk.Label(parent, image=image, bg=bg, bd=0)
    label.image = image
    return label


def set_window_icon(root: tk.Tk) -> None:
    try:
        root.icon = tk.PhotoImage(master=root, data=LOGO_LARGE)
        root.iconphoto(True, root.icon)
    except tk.TclError:
        pass


def check_server(url: str, username: str, room: str, create: bool) -> str | None:
    async def probe() -> str | None:
        async with connect(url, open_timeout=8, max_size=16384, compression=None) as ws:
            await ws.send(json.dumps({"type": "join", "room": room, "username": username,
                                      "create": create, "check": True, "instance": CLIENT_ID},
                                     ensure_ascii=False))
            data = json.loads(await asyncio.wait_for(ws.recv(), 8))
            if data.get("type") == "checked":
                return None
            if data.get("type") == "error":
                return clean_text(data.get("message"), 120) or "The server rejected the request."
            return "Unexpected reply from the server."

    try:
        return asyncio.run(probe())
    except Exception:
        return "Could not reach the server. Check your internet connection and try again."


class NetworkClient(threading.Thread):
    def __init__(self, url: str, username: str, events: queue.Queue, room: str | None = None,
                 create: bool = False, host_key: str = "") -> None:
        super().__init__(daemon=True)
        self.url, self.username, self.room = url, username, room
        self.create, self.host_key = create, host_key
        self.events = events
        self.connected = threading.Event()
        self._fatal = False
        self._ready = threading.Event()
        self._loop: asyncio.AbstractEventLoop | None = None
        self._outbox: asyncio.Queue | None = None
        self._stop_event: asyncio.Event | None = None

    def send(self, payload: dict) -> bool:
        if not self._ready.wait(1.0) or self._loop is None or self._outbox is None:
            return False
        self._loop.call_soon_threadsafe(self._outbox.put_nowait, payload)
        return True

    def stop(self) -> None:
        if self._ready.wait(1.0) and not self._loop.is_closed():
            try:
                self._loop.call_soon_threadsafe(self._stop_event.set)
            except RuntimeError:
                pass
        self.join(timeout=2.0)

    def run(self) -> None:
        self._loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self._loop)
        try:
            self._loop.run_until_complete(self._main())
        finally:
            self._loop.close()

    async def _main(self) -> None:
        self._outbox = asyncio.Queue()
        self._stop_event = asyncio.Event()
        self._ready.set()
        while not self._stop_event.is_set() and not self._fatal:
            try:
                await self._session()
            except Exception:
                pass
            self.connected.clear()
            if self._stop_event.is_set() or self._fatal:
                break
            self.events.put(("status", "Reconnecting...", 0))
            try:
                await asyncio.wait_for(self._stop_event.wait(), RECONNECT_DELAY)
            except asyncio.TimeoutError:
                pass

    def _opening_payload(self) -> dict:
        if self.room is None:
            return {"type": "hello", "username": self.username, "instance": CLIENT_ID}
        payload = {"type": "join", "room": self.room, "username": self.username,
                   "create": self.create, "instance": CLIENT_ID}
        if self.create and self.host_key:
            payload["host_key"] = self.host_key
        return payload

    async def _session(self) -> None:
        async with connect(self.url, open_timeout=10, ping_interval=25, ping_timeout=25,
                           max_size=16384, compression=None) as ws:
            await ws.send(json.dumps(self._opening_payload(), ensure_ascii=False,
                                     separators=(",", ":")))
            while not self._outbox.empty():
                self._outbox.get_nowait()
            self.connected.set()
            self.events.put(("status", "Connected", 3))

            tasks = [
                asyncio.create_task(self._receiver(ws)),
                asyncio.create_task(self._sender(ws)),
                asyncio.create_task(self._stop_event.wait()),
            ]
            try:
                done, _pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
                for task in done:
                    task.result()
            finally:
                for task in tasks:
                    task.cancel()
                await asyncio.gather(*tasks, return_exceptions=True)
                self.connected.clear()

    async def _receiver(self, ws) -> None:
        async for raw in ws:
            try:
                data = json.loads(raw)
            except (ValueError, TypeError):
                continue
            if not isinstance(data, dict):
                continue
            kind = data.get("type")
            text = clean_text(data.get("message"), MAX_MESSAGE_LEN, joiner=True)

            if kind is None and text and isinstance(data.get("username"), str):
                self.events.put(("chat", clean_text(data["username"], MAX_USERNAME_LEN), text))
            elif kind == "error" and data.get("code") == "name_taken":
                self._fatal = True
                self.events.put(("fatal", "taken", text or "That username is already taken."))
                return
            elif kind in ("system", "error") and text:
                self.events.put(("system", text))
            elif kind == "users" and isinstance(data.get("users"), list):
                names = (clean_text(name, MAX_USERNAME_LEN) for name in data["users"][:200])
                self.events.put(("users", [name for name in names if name]))
            elif kind == "invite":
                sender = clean_text(data.get("sender"), MAX_USERNAME_LEN)
                room = clean_text(data.get("room"), MAX_ROOM_LEN).upper()
                if sender and room:
                    self.events.put(("invite", sender, room))
            elif kind == "joined":
                uid = data.get("id")
                self.events.put(("joined", data.get("host") is True,
                                 uid if isinstance(uid, int) else None, data.get("typing") is True))
            elif kind == "typing":
                uid, name = data.get("id"), clean_text(data.get("name"), MAX_USERNAME_LEN)
                if isinstance(uid, int) and not isinstance(uid, bool) and name:
                    self.events.put(("typing", uid, name, data.get("typing") is not False))
            elif kind == "members" and isinstance(data.get("members"), list):
                members = []
                for item in data["members"][:50]:
                    if isinstance(item, dict) and isinstance(item.get("id"), int):
                        members.append({"id": item["id"], "host": item.get("host") is True,
                                        "name": clean_text(item.get("name"), MAX_USERNAME_LEN)})
                self.events.put(("members", members))
            elif kind in ("kicked", "closed"):
                self._fatal = True
                default = ("The host closed this room." if kind == "closed"
                           else "You were removed from the room by the host.")
                self.events.put(("fatal", kind, text or default))
                return

    async def _sender(self, ws) -> None:
        while True:
            payload = await self._outbox.get()
            await ws.send(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))


class Launcher:
    def __init__(self, saved: dict, notice: str = "", bring_to_front: bool = False) -> None:
        self.result: dict | None = None
        self.url = str(saved.get("server_url") or DEFAULT_SERVER_URL)
        self.events: queue.Queue = queue.Queue()
        self.presence: NetworkClient | None = None
        self.presence_name = ""
        self.invite_room: str | None = None
        self._busy = False
        self._updating = False
        self._presence_job = None
        self._invite_job = None

        root = self.root = tk.Tk()
        root.title(APP_NAME)
        root.configure(bg=C_BG)
        root.resizable(False, False)
        set_window_icon(root)

        saved_room = clean_text(saved.get("room"), MAX_ROOM_LEN).upper()
        saved_create = bool(saved.get("create"))
        saved_key = str(saved.get("host_key") or "")
        if saved_create and saved_room and saved_key:
            self.code, self.host_key = saved_room, saved_key
        else:
            self.code, self.host_key = new_room_code(), new_host_key()
        self.mode = "join" if (saved_room and not saved_create) else "create"

        self.username = tk.StringVar(value=str(saved.get("username") or ""))
        self.join_code = tk.StringVar(value="" if saved_create else saved_room)
        self.hotkey = tk.StringVar(value=str(saved.get("hotkey") or DEFAULT_HOTKEY))
        self.minecraft_only = tk.BooleanVar(value=saved.get("minecraft_only") is not False)
        self.keep_open = tk.BooleanVar(value=saved.get("keep_open") is True)
        self.no_pause = tk.BooleanVar(value=saved.get("no_pause") is not False)
        self.error = tk.StringVar()

        self._build_side()
        self._build_form(notice)

        self._limit(self.username, MAX_USERNAME_LEN, upper=False)
        self._limit(self.join_code, ROOM_CODE_LEN, upper=True)
        self.username.trace_add("write", self._username_edited)
        self._set_mode(self.mode)
        self._sync_presence()
        root.bind("<Return>", lambda _e: self._submit())
        root.after(LAUNCHER_POLL_MS, self._poll)
        self._center()
        dark_title_bar(root)
        (self.name_entry if not self.username.get() else self.join_entry).focus_set()
        if bring_to_front:
            root.attributes("-topmost", True)
            root.update()
            force_foreground(top_level(root))
            root.after(1200, lambda: root.attributes("-topmost", False))

    def _build_side(self) -> None:
        side = tk.Frame(self.root, bg=C_SIDE, width=SIDE_WIDTH)
        side.grid(row=0, column=0, sticky="ns")
        side.pack_propagate(False)
        logo_label(side, LOGO_LARGE, C_SIDE).pack(pady=(46, 14))
        tk.Label(side, text=APP_NAME, font=(FONT, 22, "bold"), fg=C_TEXT, bg=C_SIDE).pack()
        tk.Label(side, text="Chat with privacy\non Minecraft Bedrock", font=(FONT, 10), fg=C_MUTED,
                 bg=C_SIDE, justify="center").pack(pady=(6, 0))

        self.presence_label = tk.Label(side, text="", font=(FONT, 9), fg=C_MUTED, bg=C_SIDE)
        self.presence_label.pack(side="bottom", pady=(0, 18))

        self.invite_card = tk.Frame(side, bg=C_PANEL, padx=12, pady=10)
        self.invite_text = tk.Label(self.invite_card, font=(FONT, 10), fg=C_TEXT, bg=C_PANEL,
                                    wraplength=SIDE_WIDTH - 64, justify="left", anchor="w")
        self.invite_text.pack(fill="x")
        buttons = tk.Frame(self.invite_card, bg=C_PANEL)
        buttons.pack(anchor="w", pady=(8, 0))
        FlatButton(buttons, "Accept", self._accept_invite, style="accent",
                   font=(FONT, 9, "bold"), padx=12, pady=4).pack(side="left")
        FlatButton(buttons, "Decline", self._dismiss_invite, font=(FONT, 9, "bold"),
                   padx=12, pady=4).pack(side="left", padx=(BUTTON_GAP, 0))

    def _build_form(self, notice: str) -> None:
        main = tk.Frame(self.root, bg=C_BG, padx=36, pady=30)
        main.grid(row=0, column=1, sticky="nsew")

        tk.Label(main, text="Sync", font=(FONT, 18, "bold"), fg=C_TEXT,
                 bg=C_BG).pack(anchor="w")
        tk.Label(main, text=notice or "Create a room or join one with a code.", font=(FONT, 10),
                 fg=C_SYS_FG if notice else C_MUTED, bg=C_BG, wraplength=FORM_WIDTH,
                 justify="left", anchor="w").pack(fill="x", pady=(2, 20))

        tk.Label(main, text="Username", font=(FONT, 9), fg=C_MUTED, bg=C_BG).pack(anchor="w")
        self.name_entry = make_entry(main, self.username, width=38)
        self.name_entry.pack(fill="x", ipady=5, pady=(4, 16))

        tabs = tk.Frame(main, bg=C_BG)
        tabs.pack(fill="x", pady=(0, 14))
        tabs.grid_columnconfigure((0, 1), weight=1, uniform="tabs")
        self.tab_create = FlatButton(tabs, "Create room", lambda: self._set_mode("create"))
        self.tab_join = FlatButton(tabs, "Join room", lambda: self._set_mode("join"))
        self.tab_create.grid(row=0, column=0, sticky="ew", padx=(0, BUTTON_GAP // 2))
        self.tab_join.grid(row=0, column=1, sticky="ew", padx=(BUTTON_GAP // 2, 0))

        panels = tk.Frame(main, bg=C_BG, height=76)
        panels.pack(fill="x")
        panels.pack_propagate(False)

        self.create_panel = tk.Frame(panels, bg=C_BG)
        tk.Label(self.create_panel, text="Room code", font=(FONT, 9), fg=C_MUTED,
                 bg=C_BG).pack(anchor="w", pady=(0, 4))
        row = tk.Frame(self.create_panel, bg=C_BG)
        row.pack(fill="x")
        self.code_label = tk.Label(row, text=self.code, font=(MONO, 20, "bold"), fg=C_TEXT,
                                   bg=C_PANEL, padx=14, pady=2)
        self.code_label.pack(side="left")
        self.copy_btn = FlatButton(row, "Copy", self._copy_code, padx=12, pady=8)
        self.copy_btn.pack(side="left", padx=(BUTTON_GAP * 2, 0))
        FlatButton(row, "New", self._regenerate, padx=12, pady=8).pack(
            side="left", padx=(BUTTON_GAP, 0))

        self.join_panel = tk.Frame(panels, bg=C_BG)
        tk.Label(self.join_panel, text="Room code", font=(FONT, 9), fg=C_MUTED,
                 bg=C_BG).pack(anchor="w", pady=(0, 4))
        self.join_entry = make_entry(self.join_panel, self.join_code, font=(MONO, 18, "bold"),
                                     width=8)
        self.join_entry.pack(anchor="w", ipady=3)

        key_row = tk.Frame(main, bg=C_BG)
        key_row.pack(fill="x", pady=(16, 0))
        tk.Label(key_row, text="Hotkey", font=(FONT, 9), fg=C_MUTED, bg=C_BG).pack(side="left")
        make_entry(key_row, self.hotkey, font=(FONT, 10), width=9).pack(
            side="left", padx=(10, 0), ipady=3)

        for text, var in (("Only open the chat while Minecraft is focused", self.minecraft_only),
                          ("Keep the chat open after sending a message", self.keep_open),
                          ("Don't pause the game while typing", self.no_pause)):
            make_check(main, text, var).pack(anchor="w", pady=(6, 0))

        tk.Label(main, textvariable=self.error, bg=C_BG, fg=C_ERROR, font=(FONT, 9), height=2,
                 wraplength=FORM_WIDTH, justify="left", anchor="nw").pack(fill="x", pady=(8, 0))
        self.launch_btn = FlatButton(main, "Launch", self._submit, style="accent",
                                     font=(FONT, 11, "bold"), pady=9)
        self.launch_btn.pack(fill="x")

    @staticmethod
    def _limit(var: tk.StringVar, max_len: int, upper: bool) -> None:
        def fix(*_args):
            value = var.get()
            fixed = (value.upper() if upper else value)[:max_len]
            if fixed != value:
                var.set(fixed)
        var.trace_add("write", fix)

    def _center(self) -> None:
        self.root.update_idletasks()
        w, h = self.root.winfo_reqwidth(), self.root.winfo_reqheight()
        x = (self.root.winfo_screenwidth() - w) // 2
        y = (self.root.winfo_screenheight() - h) // 3
        self.root.geometry(f"+{x}+{y}")

    def _set_mode(self, mode: str) -> None:
        self.mode = mode
        self.error.set("")
        self.tab_create.set_style("accent" if mode == "create" else "normal")
        self.tab_join.set_style("accent" if mode == "join" else "normal")
        self.create_panel.pack_forget()
        self.join_panel.pack_forget()
        (self.create_panel if mode == "create" else self.join_panel).pack(fill="x")

    def _regenerate(self) -> None:
        self.code, self.host_key = new_room_code(), new_host_key()
        self.code_label.configure(text=self.code)

    def _copy_code(self) -> None:
        copy_to_clipboard(self.root, self.code)
        self.copy_btn.configure(text="Copied")
        self.root.after(1500, lambda: self.copy_btn.configure(text="Copy"))

    def _set_presence(self, text: str, color: str) -> None:
        self.presence_label.configure(text=text, fg=color)

    def _username_edited(self, *_args) -> None:
        if self._presence_job is not None:
            self.root.after_cancel(self._presence_job)
        self._presence_job = self.root.after(PRESENCE_DELAY_MS, self._sync_presence)

    def _sync_presence(self) -> None:
        self._presence_job = None
        name = clean_text(self.username.get(), MAX_USERNAME_LEN)
        if name == self.presence_name:
            return
        self._stop_presence()
        self.presence_name = name
        self.error.set("")
        if not name:
            self._set_presence("", C_MUTED)
            return
        self.presence = NetworkClient(self.url, name, self.events)
        self.presence.start()
        self._set_presence("Connecting...", C_MUTED)

    def _stop_presence(self) -> None:
        if self.presence is not None:
            self.presence.stop()
            self.presence = None

    def _poll(self) -> None:
        while True:
            try:
                event = self.events.get_nowait()
            except queue.Empty:
                break
            if event[0] == "invite":
                self._show_invite(event[1], event[2])
            elif event[0] == "status":
                if event[1] == "Connected":
                    self._set_presence("● Online", C_OK)
                else:
                    self._set_presence("● Offline", C_MUTED)
            elif event[0] == "fatal":
                self._set_presence("● Name taken", C_ERROR)
                self.error.set(event[2])
            elif event[0] == "update_ready":
                install_update(event[1])
            elif event[0] == "update_failed":
                self._updating = False
                self.error.set("The update could not be downloaded. Try again later.")
        self._offer_update()
        self.root.after(LAUNCHER_POLL_MS, self._poll)

    def _offer_update(self) -> None:
        info = _update_state["info"]
        if info is None or _update_state["asked"] or self._busy or self._updating:
            return
        _update_state["asked"] = True
        if not messagebox.askyesno(APP_NAME, f"Version {info['version']} is available "
                                   f"(you have {APP_VERSION}).\n\nUpdate now? Sync will restart.",
                                   parent=self.root):
            return
        self._updating = True
        self.error.set("Downloading update...")

        def work() -> None:
            path = download_update(info)
            self.events.put(("update_ready", path) if path else ("update_failed",))

        threading.Thread(target=work, daemon=True).start()

    def _show_invite(self, sender: str, room: str) -> None:
        self.invite_room = room
        self.invite_text.configure(text=f"{sender} invited you to join their room")
        self.invite_card.pack(side="bottom", fill="x", padx=16, pady=(0, 12))
        play_invite_sound()
        flash_taskbar(top_level(self.root))
        if self._invite_job is not None:
            self.root.after_cancel(self._invite_job)
        self._invite_job = self.root.after(INVITE_SECONDS * 1000, self._dismiss_invite)

    def _dismiss_invite(self) -> None:
        if self._invite_job is not None:
            self.root.after_cancel(self._invite_job)
            self._invite_job = None
        self.invite_room = None
        self.invite_card.pack_forget()

    def _accept_invite(self) -> None:
        room = self.invite_room
        self._dismiss_invite()
        if room:
            self.join_code.set(room)
            self._set_mode("join")
            self._submit()

    def _submit(self) -> None:
        if self._busy:
            return
        username = clean_text(self.username.get(), MAX_USERNAME_LEN)
        hotkey = self.hotkey.get().strip().lower()
        create = self.mode == "create"
        room = self.code if create else clean_text(self.join_code.get(), ROOM_CODE_LEN).upper()

        if not username:
            self.error.set("Please enter a username.")
            return
        if not create and len(room) != ROOM_CODE_LEN:
            self.error.set(f"Enter the {ROOM_CODE_LEN}-character room code.")
            return
        if not hotkey or hotkey in ("esc", "escape"):
            self.error.set("Choose a Hot key other than Esc.")
            return
        try:
            keyboard.parse_hotkey(hotkey)
        except Exception:
            self.error.set(f"'{hotkey}' is not a valid key. Try 0, y, f9 or ctrl+y.")
            return
        parsed = urlparse(self.url)
        if parsed.scheme not in ("ws", "wss") or not parsed.hostname:
            self.error.set("The built-in server address is invalid. Rebuild the app with a valid one.")
            return

        self.error.set("")
        self._busy = True
        self.launch_btn.configure(text="Connecting...")
        self.launch_btn.set_enabled(False)
        self.root.update()
        problem = check_server(self.url, username, room, create)
        self._busy = False
        self.launch_btn.configure(text="Launch")
        self.launch_btn.set_enabled(True)
        if problem:
            self.error.set(problem)
            return

        self.result = {"username": username, "room": room, "create": create, "hotkey": hotkey,
                       "host_key": self.host_key if create else "",
                       "minecraft_only": self.minecraft_only.get(),
                       "keep_open": self.keep_open.get(), "no_pause": self.no_pause.get()}
        self.root.destroy()

    def run(self) -> dict | None:
        self.root.mainloop()
        self._stop_presence()
        return self.result


class ChatLine:
    __slots__ = ("view", "fg", "born", "author", "text", "name_fg", "level", "emojis")

    def __init__(self, view: tk.Text, fg: str, born: float, author: str, text: str,
                 name_fg: str | None) -> None:
        self.view, self.fg, self.born, self.author, self.text = view, fg, born, author, text
        self.name_fg = name_fg
        self.level = -1.0
        self.emojis: list = []


class Overlay:
    def __init__(self, cfg: dict, auto_exit: bool = False) -> None:
        self.auto_exit = auto_exit
        self.game_closed = False
        self.hotkey: str = cfg["hotkey"]
        self.room: str = cfg["room"]
        self.url: str = cfg["server_url"]
        self.username: str = cfg["username"]
        self.offset: tuple[int, int] = cfg.get("offset") or (0, 0)
        self.size: tuple[int, int] = cfg["size"]
        self.minecraft_only: bool = cfg["minecraft_only"]
        self.keep_open: bool = cfg["keep_open"]
        self.no_pause: bool = cfg["no_pause"]
        self.events: queue.Queue = queue.Queue()
        self.net = NetworkClient(self.url, self.username, self.events, self.room,
                                 bool(cfg.get("create")), cfg.get("host_key", ""))

        self.active = False
        self.lines: list[ChatLine] = []
        self._visible_ids: tuple = ()
        self._status_job = None
        self._return_hwnd = None
        self._mc_hwnd = None
        self._pos: tuple | None = None
        self._drag: tuple | None = None
        self._got_focus = False
        self._focus_lost_at: float | None = None
        self._swallow_until = 0.0
        self._last_close = 0.0
        self._next_maintain = 0.0
        self._missed_checks = 0
        self._quitting = False
        self._native_chat_since = 0.0
        self.exit_kind: str | None = None
        self.exit_notice = ""
        self.next_room = ""
        self._scroll = 0
        self._swallow_char = self.hotkey if len(self.hotkey) == 1 else None
        self.capture = False
        self._hook = None
        self._held: set = set()
        self._mods: set = set()
        self._pass: set = set()
        self._caps = False
        self._caps_down: set = set()
        self._opening_codes: set = set()
        self._capture_root = None
        self._resize: tuple | None = None
        self._cursor = ""
        self._palette = random.sample(NAME_COLORS, len(NAME_COLORS))
        self._name_colors: dict[str, str] = {}
        self.online_users: list[str] = []
        self._dropdown_names: list[str] = []
        self._users_at = 0.0
        self._picking = False
        self.emoji = EmojiRenderer()
        saved_opacity = load_config().get("bg_opacity", 100)
        self.bg_opacity = (max(0, min(100, int(saved_opacity)))
                           if isinstance(saved_opacity, (int, float)) else 100)
        self.picker_open = False
        self._backdrop_state = None
        self.typing_ok = False
        self._typing: dict[int, tuple[str, float]] = {}
        self._typing_shown = ""
        self._typing_sent = 0.0
        self._typing_on = False

        self.is_host = False
        self.my_id: int | None = None
        self.members: list[dict] = []
        self._member_ids: list[int] = []
        self.dead = False
        self.settings_open = False
        self.invite_room: str | None = None
        self._invite_job = None
        self._confirm_job = None

        self._build_window()
        keyboard.add_hotkey(self.hotkey, lambda: self.events.put(("hotkey", time.monotonic())))
        keyboard.add_hotkey(QUIT_HOTKEY, lambda: self.events.put(("quit",)))
        if NATIVE_CHAT_GUARD:
            for key in NATIVE_CHAT_KEYS:
                if key != self.hotkey:
                    self._watch_key(key, "native_open")
            for key in ("enter", "esc"):
                if key != self.hotkey:
                    self._watch_key(key, "native_close")

    def _watch_key(self, key: str, event_name: str) -> None:
        try:
            keyboard.add_hotkey(key, lambda: self.events.put((event_name, time.monotonic())))
        except Exception:
            pass

    def _build_window(self) -> None:
        root = self.root = tk.Tk()
        root.title(APP_NAME)
        root.configure(bg=KEY)
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        root.attributes("-transparentcolor", KEY)
        root.attributes("-alpha", OVERLAY_ALPHA)

        self.scale = root.winfo_fpixels("1i") / 96.0
        self.min_w, self.min_h = int(MIN_WIDTH * self.scale), int(MIN_HEIGHT * self.scale)
        self.max_w = min(int(MAX_WIDTH * self.scale), root.winfo_screenwidth() - 40)
        self.max_h = min(int(MAX_HEIGHT * self.scale), root.winfo_screenheight() - 40)
        self.w, self.h = self._fit(int(self.size[0] * self.scale), int(self.size[1] * self.scale))
        root.geometry(f"{self.w}x{self.h}+0+0")

        self.font = tkfont.Font(root=root, family=FONT, size=self._font_size())
        self.text_px = self.w - int(30 * self.scale)
        self._update_emoji_metrics()

        root.grid_columnconfigure(0, weight=1)
        root.grid_rowconfigure(2, weight=1)

        self.header = tk.Frame(root, bg=C_PANEL, highlightthickness=1, highlightbackground=C_EDGE)
        self.header.grid(row=0, column=0, sticky="ew")
        icon = logo_label(self.header, LOGO_SMALL, C_PANEL)
        icon.pack(side="left", padx=(8, 0), pady=5)
        title = tk.Label(self.header, text=APP_NAME, font=(FONT, 10, "bold"), fg=C_TEXT, bg=C_PANEL)
        title.pack(side="left", padx=(8, 0))
        self.settings_btn = FlatButton(self.header, "Settings", self._toggle_settings,
                                       font=(FONT, 9, "bold"), padx=10, pady=2)
        self.settings_btn.pack(side="right", padx=6, pady=5)
        for widget in (self.header, icon, title):
            self._bind_drag(widget)
        self.header.grid_remove()

        self._build_invite_card()

        self.content = tk.Frame(root, bg=KEY, height=1)
        self.content.grid_propagate(False)
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid(row=2, column=0, sticky="nsew")

        self.msg_frame = tk.Frame(self.content, bg=KEY, height=1)
        self.msg_frame.pack_propagate(False)
        self.msg_frame.grid(row=0, column=0, sticky="nsew")
        self._build_settings()

        self.status_label = tk.Label(root, text="", bg=KEY, fg=C_MUTED, font=(FONT, 9), anchor="w")
        self.status_label.grid(row=3, column=0, sticky="w", padx=4)
        self.status_label.grid_remove()

        self.input_frame = tk.Frame(root, bg=C_PANEL, padx=6, pady=6, highlightthickness=1,
                                    highlightbackground=C_EDGE)
        self.input_frame.grid(row=4, column=0, sticky="ew")
        self.entry_var = tk.StringVar()
        self.entry_var.trace_add("write", self._limit_entry)
        self.emoji_btn = FlatButton(self.input_frame, "\u263a", self._toggle_picker,
                                    font=("Segoe UI Symbol", 13), padx=8, pady=0)
        self.emoji_btn.pack(side="right", fill="y", padx=(BUTTON_GAP, 0))
        self.entry = make_entry(self.input_frame, self.entry_var, font=self.font)
        self.entry.pack(side="left", fill="x", expand=True, ipady=4)
        self.input_frame.grid_remove()

        self.typing_font = tkfont.Font(root=root, family=FONT, size=max(FONT_SIZE_MIN, self.font.cget("size") - 2),
                                       slant="italic")
        self.typing_label = tk.Label(root, text="", font=self.typing_font, fg=C_MUTED, bg=C_MSG_BG,
                                     anchor="w", padx=8)
        self.typing_label.grid(row=5, column=0, sticky="ew")
        self.typing_label.grid_remove()

        self.entry.bind("<Key>", self._swallow_hotkey_char)
        root.bind("<Return>", self._submit)
        root.bind("<KP_Enter>", self._submit)
        root.bind("<Escape>", self._cancel)
        root.bind("<MouseWheel>", self._on_wheel)
        root.bind("<ButtonPress-1>", self._edge_press, add="+")
        root.bind("<B1-Motion>", self._resize_move, add="+")
        root.bind("<ButtonRelease-1>", self._resize_end, add="+")
        root.bind("<Motion>", self._edge_hover, add="+")
        root.bind("<Prior>", lambda _e: self._scroll_by(5))
        root.bind("<Next>", lambda _e: self._scroll_by(-5))
        root.protocol("WM_DELETE_WINDOW", self.quit)

        self.picker = EmojiPicker(root, self.emoji, self._pick_emoji, self.scale)
        self._build_backdrop()

        root.update()
        self.hwnd = top_level(root)
        set_overlay_mode(self.hwnd, interactive=False)
        self._reposition()
        self._set_backdrop_mode(interactive=False)
        self._apply_opacity()

    def _build_backdrop(self) -> None:


        back = self.backdrop = tk.Toplevel(self.root, bg=KEY)
        back.overrideredirect(True)
        back.attributes("-topmost", True)
        back.attributes("-transparentcolor", KEY)
        self.back_canvas = tk.Canvas(back, bg=KEY, highlightthickness=0, bd=0)
        self.back_canvas.pack(fill="both", expand=True)
        self._bind_drag(self.back_canvas)
        self.back_canvas.bind("<MouseWheel>", self._on_wheel)
        back.update_idletasks()
        self.back_hwnd = top_level(back)
        back.withdraw()

    def _set_backdrop_mode(self, interactive: bool) -> None:
        set_overlay_mode(self.back_hwnd, interactive=interactive, focusable=False)
        self._stack_backdrop()

    def _stack_backdrop(self) -> None:
        user32.SetWindowPos(self.back_hwnd, self.hwnd, 0, 0, 0, 0,
                            SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE)

    @property
    def _see_through(self) -> bool:
        return self.bg_opacity < 100

    def _line_bg(self, level: float = 0.0) -> str:
        return KEY if self._see_through else blend(C_MSG_BG, KEY, level)

    def _apply_opacity(self) -> None:

        self.backdrop.attributes("-alpha", max(0.01, self.bg_opacity / 100 * OVERLAY_ALPHA))
        self.typing_label.configure(bg=self._line_bg())
        for line in self.lines:
            line.level = -1.0
        self._backdrop_state = None
        self._render(time.monotonic())

    def _sync_backdrop(self) -> None:
        rects = []
        if self._see_through and not self.settings_open:
            self.root.update_idletasks()
            left, top = self.root.winfo_rootx(), self.root.winfo_rooty()
            boxes = [(line.view, max(0.0, line.level)) for line in self.lines
                     if id(line) in self._visible_ids]
            if self._typing_shown:
                boxes.append((self.typing_label, 0.0))
            for widget, level in boxes:
                if widget.winfo_ismapped():
                    x, y = widget.winfo_rootx() - left, widget.winfo_rooty() - top
                    rects.append((x, y, x + widget.winfo_width(), y + widget.winfo_height(),
                                  blend(C_MSG_BG, KEY, level)))
        state = (self.root.winfo_x(), self.root.winfo_y(), self.w, self.h, tuple(rects))
        if state == self._backdrop_state:
            return
        self._backdrop_state = state
        if not rects:
            self.backdrop.withdraw()
            return
        self.back_canvas.delete("all")
        for x0, y0, x1, y1, color in rects:
            self.back_canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="")
        self.backdrop.geometry(f"{self.w}x{self.h}+{state[0]}+{state[1]}")
        if self.backdrop.state() == "withdrawn":
            self.backdrop.deiconify()
        self._stack_backdrop()

    def _set_opacity(self, value) -> None:
        opacity = int(float(value))
        self.opacity_value.configure(text=f"{opacity}%")
        if opacity != self.bg_opacity:
            self.bg_opacity = opacity
            self._apply_opacity()

    def _toggle_picker(self) -> None:
        if self.picker_open:
            self._hide_picker()
            return
        if self.settings_open:
            self._show_settings(False)
        self.root.update_idletasks()
        margin = int(GRIP * self.scale)
        width = min(int(PICKER_WIDTH * self.scale), self.w - margin * 2)
        room = self.input_frame.winfo_y() - self.header.winfo_height() - margin
        height = max(int(80 * self.scale), min(int(PICKER_HEIGHT * self.scale), room))
        self.picker.place(in_=self.input_frame, relx=1.0, x=-margin, y=-margin, anchor="se",
                          width=width, height=height)
        self.picker.lift()
        self.picker_open = True

    def _hide_picker(self) -> None:
        self.picker.place_forget()
        self.picker_open = False

    def _pick_emoji(self, char: str) -> None:
        if len(self.entry_var.get()) + len(char) <= MAX_MESSAGE_LEN:
            self._insert(char)
            self.entry.xview(self.entry.index("insert"))

    def _build_invite_card(self) -> None:
        card = self.invite_card = tk.Frame(self.root, bg=C_PANEL, padx=12, pady=8,
                                           highlightthickness=1, highlightbackground=C_ACCENT)
        card.grid(row=1, column=0, sticky="ew", pady=(0, GROUP_GAP))
        self.invite_text = tk.Label(card, font=(FONT, 10, "bold"), fg=C_TEXT, bg=C_PANEL,
                                    anchor="w", justify="left")
        self.invite_text.pack(fill="x")
        buttons = tk.Frame(card, bg=C_PANEL)
        buttons.pack(fill="x", pady=(6, 0))
        FlatButton(buttons, "Accept", self._accept_invite, style="accent",
                   font=(FONT, 9, "bold"), padx=12, pady=3).pack(side="left")
        FlatButton(buttons, "Decline", self._dismiss_invite, font=(FONT, 9, "bold"),
                   padx=12, pady=3).pack(side="left", padx=(BUTTON_GAP, 0))
        tk.Label(buttons, text=f"Press {self.hotkey} to open chat and respond", font=(FONT, 9),
                 fg=C_MUTED, bg=C_PANEL).pack(side="right")
        card.grid_remove()

    def _build_settings(self) -> None:
        sf = self.settings_frame = tk.Frame(self.content, bg=C_BG, padx=12, pady=10,
                                            highlightthickness=1, highlightbackground=C_EDGE)
        sf.grid(row=0, column=0, sticky="nsew")
        sf.grid_columnconfigure(0, weight=1)
        sf.grid_rowconfigure(3, weight=1, minsize=40)
        self._bind_drag(sf)

        self.code_row = tk.Frame(sf, bg=C_BG)
        self.code_row.grid(row=0, column=0, sticky="ew")
        tk.Label(self.code_row, text="Room", width=7, anchor="w", font=(FONT, 9), fg=C_MUTED,
                 bg=C_BG).pack(side="left")
        tk.Label(self.code_row, text=self.room, font=(MONO, 14, "bold"), fg=C_TEXT, bg=C_PANEL,
                 padx=10).pack(side="left")
        self.copy_btn = FlatButton(self.code_row, "Copy", self._copy_code, padx=10, pady=3)
        self.copy_btn.pack(side="left", padx=(BUTTON_GAP * 2, 0))
        self.code_row.grid_remove()

        invite_row = tk.Frame(sf, bg=C_BG)
        invite_row.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        tk.Label(invite_row, text="Invite", width=7, anchor="w", font=(FONT, 9), fg=C_MUTED,
                 bg=C_BG).pack(side="left")
        self.invite_var = tk.StringVar()
        self.invite_entry = make_entry(invite_row, self.invite_var, font=(FONT, 10))
        self.invite_entry.pack(side="left", fill="x", expand=True, ipady=3)
        self.arrow_btn = FlatButton(invite_row, "\u25bc", self._toggle_dropdown, padx=8, pady=3)
        self.arrow_btn.pack(side="left", padx=(BUTTON_GAP, 0))
        FlatButton(invite_row, "Send", self._send_invite, style="accent", padx=12,
                   pady=3).pack(side="left", padx=(BUTTON_GAP, 0))
        self.dropdown = tk.Listbox(sf, height=DROPDOWN_ROWS, width=1, font=(FONT, 10), bg=C_PANEL,
                                   fg=C_TEXT, selectbackground=C_ACCENT, selectforeground="white",
                                   relief="flat", highlightthickness=1, highlightbackground=C_ACCENT,
                                   activestyle="none", exportselection=False)
        self.invite_var.trace_add("write", self._invite_edited)
        self.invite_entry.bind("<Return>", self._invite_return)
        self.invite_entry.bind("<Down>", lambda _e: self._step_dropdown(1))
        self.invite_entry.bind("<Up>", lambda _e: self._step_dropdown(-1))
        self.invite_entry.bind("<Escape>", self._invite_escape)
        self.invite_entry.bind("<Button-1>", lambda _e: self._show_dropdown())
        self.dropdown.bind("<<ListboxSelect>>", self._pick_dropdown)
        self.root.bind("<Button-1>", self._outside_click, add="+")

        tk.Label(sf, text="Members", font=(FONT, 9), fg=C_MUTED, bg=C_BG).grid(
            row=2, column=0, sticky="w", pady=(8, 2))
        self.listbox = tk.Listbox(sf, height=1, font=(FONT, 10), bg=C_PANEL, fg=C_TEXT,
                                  selectbackground=C_ACCENT, selectforeground="white",
                                  relief="flat", highlightthickness=1, highlightbackground=C_EDGE,
                                  activestyle="none", exportselection=False)
        self.listbox.grid(row=3, column=0, sticky="nsew")
        self.listbox.bind("<<ListboxSelect>>", lambda _e: self.root.after_idle(self.entry.focus_set))

        self.host_row = tk.Frame(sf, bg=C_BG)
        self.host_row.grid(row=4, column=0, sticky="w", pady=(8, 0))
        self.host_row.grid_remove()
        FlatButton(self.host_row, "Kick", self._kick_selected, padx=10, pady=3).pack(side="left")
        self.delete_btn = FlatButton(self.host_row, "Delete room", self._delete_room,
                                     style="danger", padx=10, pady=3)
        self.delete_btn.pack(side="left", padx=(BUTTON_GAP, 0))

        opacity_row = tk.Frame(sf, bg=C_BG)
        opacity_row.grid(row=6, column=0, sticky="ew", pady=(8, 0))
        tk.Label(opacity_row, text="Opacity", width=7, anchor="w", font=(FONT, 9), fg=C_MUTED,
                 bg=C_BG).pack(side="left")
        self.opacity_value = tk.Label(opacity_row, text=f"{self.bg_opacity}%", width=5, anchor="e",
                                      font=(FONT, 9), fg=C_TEXT, bg=C_BG)
        self.opacity_value.pack(side="right")
        self.opacity_scale = tk.Scale(opacity_row, from_=0, to=100, orient="horizontal",
                                      showvalue=False, bg=C_BTN_HI, activebackground=C_ACCENT,
                                      troughcolor=C_PANEL, highlightthickness=0, bd=0,
                                      sliderrelief="flat", cursor="hand2")
        self.opacity_scale.set(self.bg_opacity)
        self.opacity_scale.configure(command=self._set_opacity)
        self.opacity_scale.pack(side="left", fill="x", expand=True)
        self.opacity_scale.bind("<ButtonRelease-1>",
                                lambda _e: update_config(bg_opacity=self.bg_opacity))

        bottom = tk.Frame(sf, bg=C_BG)
        bottom.grid(row=5, column=0, sticky="w", pady=(8, 0))
        FlatButton(bottom, "Reset settings", self._reset_layout, padx=10, pady=3).pack(side="left")
        FlatButton(bottom, "Quit", self.leave, padx=10, pady=3).pack(side="left", padx=(BUTTON_GAP, 0))

        self.note = tk.Label(sf, text="", font=(FONT, 9), fg=C_MUTED, bg=C_BG, anchor="w",
                             justify="left", wraplength=self.w - int(60 * self.scale))
        self.note.grid(row=7, column=0, sticky="ew", pady=(6, 0))
        sf.grid_remove()

    def run(self) -> None:
        self.net.start()
        self.root.after(IDLE_POLL_MS, self._pump)
        self.root.mainloop()

    def leave(self) -> None:
        if self.exit_kind is None:
            self.exit_kind, self.exit_notice = "quit", ""
        self.quit()

    def quit(self) -> None:
        if self._quitting:
            return
        self._quitting = True
        try:
            keyboard.unhook_all()
        except Exception:
            pass
        self.net.stop()
        try:
            self.root.destroy()
        except tk.TclError:
            pass

    def _pump(self) -> None:
        self._drain_events()
        if self._quitting:
            return
        now = time.monotonic()
        self._update_typing(now)
        if self.active:
            self._check_focus(now)
        visible = self._render(now) if (self.active or self._visible_ids) else 0
        self._sync_backdrop()
        if now >= self._next_maintain:
            self._next_maintain = now + MAINTAIN_SECONDS
            self._maintain()
            if self._quitting:
                return
        delay = ACTIVE_POLL_MS if self.active else (FADE_POLL_MS if visible else IDLE_POLL_MS)
        self.root.after(delay, self._pump)

    def _drain_events(self) -> None:
        while True:
            try:
                event = self.events.get_nowait()
            except queue.Empty:
                return
            kind = event[0]
            if kind == "chat":
                self._clear_typing_name(event[1])
                self._add_line(f"[{event[1]}] {event[2]}", event[1])
            elif kind == "system":
                self._add_line(event[1])
                if self.settings_open:
                    self._note(event[1])
            elif kind == "status":
                self._set_status(event[1], event[2])
            elif kind == "invite":
                self._show_invite(event[1], event[2])
            elif kind == "joined":
                self.is_host, self.my_id = event[1], event[2]
                self.typing_ok = len(event) > 3 and event[3]
                self._apply_host_state()
            elif kind == "members":
                self.members = event[1]
                ids = {m["id"] for m in self.members}
                self._typing = {uid: v for uid, v in self._typing.items() if uid in ids}
                self._refresh_members()
            elif kind == "fatal":
                self.dead = True
                self.exit_kind, self.exit_notice = event[1], event[2]
                self.quit()
                return
            elif kind == "key":
                self._handle_key(*event[1:])
            elif kind == "users":
                self.online_users = event[1]
                if self.dropdown.winfo_ismapped():
                    self._fill_dropdown()
            elif kind == "typing":
                self._on_typing(event[1], event[2], event[3])
            elif kind == "hotkey":
                self._on_hotkey(event[1])
            elif kind == "native_open":
                self._on_native_open(event[1])
            elif kind == "native_close":
                self._native_chat_since = 0.0
            elif kind == "quit":
                self.leave()
                return

    def _on_typing(self, uid: int, name: str, typing: bool) -> None:
        if uid == self.my_id:
            return
        if typing:
            self._typing[uid] = (name, time.monotonic() + TYPING_TTL)
        else:
            self._typing.pop(uid, None)
        self._update_typing(time.monotonic())

    def _clear_typing_name(self, name: str) -> None:
        key = name.casefold()
        self._typing = {uid: v for uid, v in self._typing.items() if v[0].casefold() != key}
        self._update_typing(time.monotonic())

    def _update_typing(self, now: float) -> None:
        if not self._typing and not self._typing_shown:
            return
        self._typing = {uid: v for uid, v in self._typing.items() if v[1] > now}
        names = [v[0] for v in self._typing.values()]
        if not names:
            text = ""
        elif len(names) == 1:
            text = f"{names[0]} is typing..."
        elif len(names) == 2:
            text = f"{names[0]} and {names[1]} are typing..."
        elif len(names) == 3:
            text = f"{names[0]}, {names[1]} and {names[2]} are typing..."
        else:
            text = "Several people are typing..."
        if text == self._typing_shown:
            return
        self._typing_shown = text
        if text:
            self.typing_label.configure(text=text)
            self.typing_label.grid()
        else:
            self.typing_label.grid_remove()

    def _note_typing(self) -> None:
        if not self.typing_ok or not self.net.connected.is_set():
            return
        now = time.monotonic()
        if self.entry_var.get().strip():
            if now - self._typing_sent >= TYPING_SEND_INTERVAL:
                self._typing_sent = now
                self._typing_on = True
                self.net.send({"type": "typing"})
        elif self._typing_on:
            self._typing_on = False
            self._typing_sent = 0.0
            self.net.send({"type": "typing", "typing": False})

    def _name_color(self, name: str) -> str:
        key = name.casefold()
        color = self._name_colors.get(key)
        if color is None:
            color = self._palette[len(self._name_colors) % len(self._palette)]
            self._name_colors[key] = color
        return color

    def _update_emoji_metrics(self) -> None:
        self.emoji_px = max(12, self.font.metrics("linespace") - 4)
        self.emoji_w = self.emoji_px + 2

    def _measure(self, text: str) -> int:
        return (self.font.measure(text.replace(EMOJI_PLACEHOLDER, ""))
                + text.count(EMOJI_PLACEHOLDER) * self.emoji_w)

    def _emoji_spans(self, text: str, start: int) -> list:
        if not self.emoji.available:
            return []
        try:
            return [(m["match_start"], m["match_end"]) for m in emoji_lib.emoji_list(text)
                    if m["match_start"] >= start]
        except Exception:
            return []

    def _fill(self, line: ChatLine) -> None:
        text = line.text
        spans = self._emoji_spans(text, len(line.author) + 3 if line.author else 0)
        found: list[str] = []
        if spans:
            parts, last = [], 0
            for begin, stop in spans:
                parts.append(text[last:begin])
                parts.append(EMOJI_PLACEHOLDER)
                found.append(text[begin:stop])
                last = stop
            parts.append(text[last:])
            text = "".join(parts)
        wrapped = wrap_text(text, self._measure if found else self.font.measure, self.text_px)
        view = line.view
        view.configure(state="normal", height=wrapped.count("\n") + 1)
        view.delete("1.0", "end")
        line.emojis = []
        for i, piece in enumerate(wrapped.split(EMOJI_PLACEHOLDER)):
            view.insert("end-1c", piece)
            if i < len(found):
                photo = self.emoji.photo(self.root, found[i], self.emoji_px, bg=self._line_bg())
                if photo is None:
                    view.insert("end-1c", found[i])
                else:
                    line.emojis.append((view.image_create("end-1c", image=photo, padx=1, align="center"),
                                        found[i]))
        if line.name_fg:
            view.tag_add("name", "1.1", f"1.{1 + len(line.author)}")
        view.configure(state="disabled")
        line.level = -1.0

    def _add_line(self, text: str, author: str | None = None) -> None:
        fg = C_SYS_FG if author is None else C_MSG_FG
        view = tk.Text(self.msg_frame, width=1, height=1, font=self.font, fg=fg, bg=self._line_bg(),
                       relief="flat", bd=0, highlightthickness=0, padx=8, pady=1, wrap="none",
                       cursor="arrow", takefocus=0, insertwidth=0)
        view.bindtags((str(view), str(view.winfo_toplevel()), "all"))
        self._bind_drag(view)
        line = ChatLine(view, fg, time.monotonic(), author or "", text,
                        self._name_color(author) if author else None)
        self._fill(line)
        self.lines.append(line)
        if self.active and self._scroll > 0:
            self._scroll += 1
        while len(self.lines) > MAX_HISTORY:
            self.lines.pop(0).view.destroy()
        self._render(time.monotonic())

    def _avail_height(self) -> int:
        height = self.content.winfo_height()
        return height if height > 20 else int(self.h * 0.6)

    def _render(self, now: float) -> int:
        if self.active:
            candidates = self.lines
            self._scroll = max(0, min(self._scroll, len(candidates) - 1))
            end = len(candidates) - self._scroll
        else:
            candidates = [ln for ln in self.lines if now - ln.born < SHOW_SECONDS + FADE_SECONDS]
            end = len(candidates)
        room_left = self._avail_height()
        visible: list[ChatLine] = []
        for ln in reversed(candidates[:end]):
            need = ln.view.winfo_reqheight()
            if visible and need > room_left:
                break
            visible.append(ln)
            room_left -= need
        visible.reverse()

        ids = tuple(id(ln) for ln in visible)
        if ids != self._visible_ids:
            for ln in self.lines:
                ln.view.pack_forget()
            for ln in reversed(visible):
                ln.view.pack(side="bottom", fill="x")
            self._visible_ids = ids
        for ln in visible:
            age = now - ln.born
            level = 0.0 if self.active or age <= SHOW_SECONDS else min(1.0, (age - SHOW_SECONDS) / FADE_SECONDS)
            level = round(level, 2)
            if level != ln.level:
                ln.level = level
                ln.view.configure(fg=blend(ln.fg, KEY, level), bg=self._line_bg(level))
                if ln.name_fg:
                    ln.view.tag_configure("name", foreground=blend(ln.name_fg, KEY, level))
                for image_name, emoji_text in ln.emojis:
                    photo = self.emoji.photo(self.root, emoji_text, self.emoji_px, level,
                                             bg=self._line_bg())
                    if photo is not None:
                        ln.view.image_configure(image_name, image=photo)
        self._sync_backdrop()
        return len(visible)

    def _on_wheel(self, event) -> None:
        if self.picker_open:
            under = self.root.winfo_containing(event.x_root, event.y_root)
            if under is not None and str(under).startswith(str(self.picker)):
                self.picker.scroll(-2 if event.delta > 0 else 2)
                return
        if self.active and not self.settings_open:
            self._scroll_by(1 if event.delta > 0 else -1)

    def _scroll_by(self, amount: int) -> None:
        if self.active and not self.settings_open:
            self._scroll = max(0, min(self._scroll + amount, len(self.lines) - 1))
            self._render(time.monotonic())

    def _set_status(self, text: str, ttl: int = 0) -> None:
        if self._status_job is not None:
            self.root.after_cancel(self._status_job)
            self._status_job = None
        if text:
            self.status_label.configure(text=text)
            self.status_label.grid()
            if ttl:
                self._status_job = self.root.after(int(ttl * 1000), lambda: self._set_status(""))
        else:
            self.status_label.grid_remove()

    def _show_invite(self, sender: str, room: str) -> None:
        self.invite_room = room
        self.invite_text.configure(text=f"{sender} invited you to their room")
        self.invite_card.grid()
        play_invite_sound()
        flash_taskbar(self._get_minecraft_hwnd())
        if self._invite_job is not None:
            self.root.after_cancel(self._invite_job)
        self._invite_job = self.root.after(INVITE_SECONDS * 1000, self._dismiss_invite)

    def _dismiss_invite(self) -> None:
        if self._invite_job is not None:
            self.root.after_cancel(self._invite_job)
            self._invite_job = None
        self.invite_room = None
        self.invite_card.grid_remove()

    def _accept_invite(self) -> None:
        room = self.invite_room
        if not room:
            return
        self.invite_text.configure(text="Joining...")
        self.root.update_idletasks()
        problem = check_server(self.url, self.username, room, False)
        self._dismiss_invite()
        if problem:
            self._add_line(problem)
            return
        self.exit_kind, self.next_room = "invite", room
        self.quit()

    def _on_hotkey(self, pressed_at: float) -> None:
        if self.active:
            return
        if pressed_at < self._last_close + 0.35:
            dlog("hotkey ignored: chat was just closed")
            return
        if self._native_chat_since:
            if time.monotonic() - self._native_chat_since < NATIVE_CHAT_TIMEOUT:
                dlog("hotkey ignored: in-game chat (T or /) was opened; press Enter or Esc first")
                if self.hotkey == "enter":
                    self._native_chat_since = 0.0
                return
            self._native_chat_since = 0.0
        foreground = user32.GetForegroundWindow()
        if self.minecraft_only and not is_minecraft_window(foreground):
            dlog(f"hotkey ignored: foreground is not Minecraft ({process_name(foreground)!r}, "
                 f"{window_title(foreground)!r})")
            return
        dlog("hotkey accepted: opening chat")
        self._return_hwnd = foreground
        self._open_typing()

    def _on_native_open(self, pressed_at: float) -> None:
        if self.active or pressed_at <= self._last_close:
            return
        if is_minecraft_window(user32.GetForegroundWindow()):
            self._native_chat_since = time.monotonic()

    def _open_typing(self) -> None:
        self.active = True
        self.capture = self.no_pause and is_minecraft_window(self._return_hwnd)
        self._got_focus = False
        self._focus_lost_at = None
        self._swallow_until = time.monotonic() + 0.35
        self._reposition()
        set_overlay_mode(self.hwnd, interactive=True, focusable=not self.capture)
        self._set_backdrop_mode(interactive=True)
        self.header.grid()
        self.input_frame.grid()
        self.root.update_idletasks()
        self._render(time.monotonic())
        if self.capture:
            self._opening_codes = self._hotkey_codes_down()
            self._start_capture()
        else:
            force_foreground(self.hwnd)
            self.entry.focus_force()

    def _close_typing(self, refocus: bool) -> None:
        if not self.active:
            return
        self._stop_capture()
        self.active = False
        self.capture = False
        self._last_close = time.monotonic()
        self._drag = None
        self._resize = None
        self._scroll = 0
        self._show_settings(False)
        self._hide_picker()
        self.entry_var.set("")
        self._cursor = ""
        self.root.configure(cursor="")
        self.header.grid_remove()
        self.input_frame.grid_remove()
        set_overlay_mode(self.hwnd, interactive=False)
        self._set_backdrop_mode(interactive=False)
        self._render(time.monotonic())
        if refocus:
            self._restore_game_focus()

    def _restore_game_focus(self) -> None:
        target = self._return_hwnd
        if not target or not user32.IsWindow(target):
            target = self._get_minecraft_hwnd()
        force_foreground(target)

    def _send(self, payload: dict) -> bool:
        if self.dead or not self.net.connected.is_set() or not self.net.send(payload):
            self._add_line("Not connected. Message not sent.")
            return False
        return True

    def _submit(self, _event=None) -> str:
        if not self.active:
            return "break"
        if self.hotkey == "enter" and time.monotonic() < self._swallow_until:
            return "break"
        text = clean_text(emojize(self.entry_var.get()), MAX_MESSAGE_LEN, joiner=True)
        if self.keep_open:
            self.entry_var.set("")
            self._scroll = 0
        else:
            self._close_typing(refocus=not self.capture)
        if text:
            self._send({"type": "chat", "message": text})
        return "break"

    def _cancel(self, _event=None) -> str:
        if self.picker_open:
            self._hide_picker()
            return "break"
        self._close_typing(refocus=not self.capture)
        return "break"

    def _limit_entry(self, *_args) -> None:
        value = self.entry_var.get()
        converted = value if self.emoji.available else emojize(value)
        if converted != value:
            cursor = self.entry.index("insert")
            self.entry_var.set(converted)
            self.entry.icursor(max(0, cursor + len(converted) - len(value)))
            value = converted
        if len(value) > MAX_MESSAGE_LEN:
            self.entry_var.set(value[:MAX_MESSAGE_LEN])
        self._note_typing()

    def _swallow_hotkey_char(self, event) -> str | None:
        if (self._swallow_char and time.monotonic() < self._swallow_until
                and event.char and event.char.lower() == self._swallow_char
                and self._still_pressed(self.hotkey)):
            return "break"
        return None

    def _check_focus(self, now: float) -> None:
        current = user32.GetAncestor(user32.GetForegroundWindow(), GA_ROOT)
        if self.capture:
            if current and current not in (self._capture_root, self.hwnd):
                self._close_typing(refocus=False)
            return
        if current == self.hwnd:
            self._got_focus = True
            self._focus_lost_at = None
            return
        if self._focus_lost_at is None:
            self._focus_lost_at = now
        if not self._got_focus and now - self._focus_lost_at < 0.6:
            force_foreground(self.hwnd)
            self.entry.focus_force()
        elif now - self._focus_lost_at >= 0.6:
            if not self._got_focus:
                self._add_line("Unable to focus the chat box.")
            self._close_typing(refocus=not self._got_focus)

    def _hotkey_codes_down(self) -> set:
        codes: set = set()
        try:
            for step in keyboard.parse_hotkey(self.hotkey):
                for group in step:
                    for code in group:
                        if not keyboard.is_modifier(code) and keyboard.is_pressed(code):
                            codes.add(code)
        except Exception:
            pass
        return codes

    def _start_capture(self) -> None:
        self._held, self._mods, self._pass = set(), set(), set()
        self._caps_down = set()
        self._opening_codes = {c for c in self._opening_codes if self._still_pressed(c)}
        self._caps = bool(user32.GetKeyState(0x14) & 1)
        self._capture_root = user32.GetAncestor(self._return_hwnd, GA_ROOT)
        self.input_frame.configure(highlightbackground=C_ACCENT)
        hook = LowLevelKeyboardHook(self._ll_key)
        hook.start()
        hook.ready.wait(1.0)
        if hook.hook:
            self._hook = hook
            dlog("capture: low-level hook installed")
        else:
            self._hook = keyboard.hook(self._capture, suppress=True)
            dlog("capture: low-level hook failed, using keyboard library hook")

    def _ll_key(self, vk: int, scan: int, down: bool) -> bool:
        name, keypad = vk_name(vk)
        event = KeyEvent(name, scan, keyboard.KEY_DOWN if down else keyboard.KEY_UP, keypad)
        return not self._capture(event)

    @staticmethod
    def _still_pressed(code: int) -> bool:
        try:
            return keyboard.is_pressed(code)
        except Exception:
            return False

    def _stop_capture(self) -> None:
        if self._hook is not None:
            try:
                if isinstance(self._hook, LowLevelKeyboardHook):
                    self._hook.stop()
                else:
                    keyboard.unhook(self._hook)
            except Exception:
                pass
            self._hook = None
        self.input_frame.configure(highlightbackground=C_EDGE)

    def _focus_mode(self) -> None:
        if not self.capture:
            return
        self._stop_capture()
        self.capture = False
        self._got_focus = False
        self._focus_lost_at = None
        set_overlay_mode(self.hwnd, interactive=True)
        self._stack_backdrop()
        force_foreground(self.hwnd)
        self.entry.focus_force()

    def _capture(self, event) -> bool:
        try:
            name = event.name or ""
            code = event.scan_code
            down = event.event_type == keyboard.KEY_DOWN
            if DEBUG:
                dlog(f"hook {event.event_type} name={name!r} code={code}")
            if code == CAPS_SCAN or name == "caps lock":
                if down:
                    if code not in self._caps_down:
                        self._caps_down.add(code)
                        self._caps = not self._caps
                else:
                    self._caps_down.discard(code)
                return True
            if not down:
                self._mods.discard(name)
                if code in self._opening_codes:
                    self._opening_codes.discard(code)
                    return True
                if code in self._held:
                    self._held.discard(code)
                    return False
                self._pass.discard(code)
                return True
            if self._pass and not any(key_down(vk) for vk in (0x12, 0x5B, 0x5C)):
                self._pass.clear()
            if code in self._opening_codes:
                return False
            if name in PASS_KEYS:
                self._pass.add(code)
                return True
            if self._pass:
                return True
            self._held.add(code)
            if name in MODIFIER_KEYS:
                self._mods.add(name)
            else:
                self.events.put(("key", name, code, bool(event.is_keypad), frozenset(self._mods)))
            return False
        except Exception:
            return True

    def _handle_key(self, name: str, code: int, keypad: bool, mods: frozenset) -> None:
        if not (self.active and self.capture):
            return
        ctrl, altgr = bool(mods & CTRL_KEYS), bool(mods & ALTGR_KEYS)
        if name == "esc":
            self._cancel()
        elif name == "enter":
            self._submit()
        elif name == "tab":
            self._toggle_settings()
        elif name == "page up":
            self._scroll_by(5)
        elif name == "page down":
            self._scroll_by(-5)
        elif name in EDIT_KEYS:
            self._edit_key(name)
        elif ctrl and not altgr:
            if name == "v":
                try:
                    self._insert(clean_text(self.root.clipboard_get(), MAX_MESSAGE_LEN, joiner=True))
                except tk.TclError:
                    pass
            elif name == "a":
                self.entry.selection_range(0, "end")
        else:
            shift = bool(mods & SHIFT_KEYS)
            text = name if keypad and len(name) == 1 else translate_key(code, shift, altgr, self._caps)
            if not text and len(name) == 1:
                text = name.upper() if name.isalpha() and (shift != self._caps) else name
                dlog(f"translate_key empty for {name!r}; fell back to {text!r}")
            dlog(f"key {name!r} -> {text!r}")
            self._insert(text)

    def _insert(self, text: str) -> None:
        if not text or not all(ch.isprintable() or ch == ZWJ for ch in text):
            return
        if self.entry.selection_present():
            self.entry.delete("sel.first", "sel.last")
        self.entry.insert("insert", text)

    def _edit_key(self, name: str) -> None:
        entry = self.entry
        position = entry.index("insert")
        if name in ("backspace", "delete") and entry.selection_present():
            entry.delete("sel.first", "sel.last")
        elif name == "backspace":
            if position:
                entry.delete(position - 1)
        elif name == "delete":
            entry.delete(position)
        else:
            entry.selection_clear()
            entry.icursor({"left": max(0, position - 1), "right": position + 1,
                           "home": 0, "end": "end"}[name])

    def _toggle_settings(self) -> None:
        self._focus_mode()
        self._show_settings(not self.settings_open)
        self.entry.focus_set()

    def _show_settings(self, show: bool) -> None:
        self.settings_open = show
        if show:
            self._hide_picker()
            self.msg_frame.grid_remove()
            self.settings_frame.grid()
            self.settings_btn.configure(text="Back")
            self._refresh_members()
        else:
            self.settings_frame.grid_remove()
            self.msg_frame.grid()
            self.settings_btn.configure(text="Settings")
            self._hide_dropdown()
            self._reset_delete()

    def _apply_host_state(self) -> None:
        if self.is_host:
            self.host_row.grid()
            self.code_row.grid()
        else:
            self.host_row.grid_remove()
            self.code_row.grid_remove()
        self._refresh_members()

    def _note(self, text: str) -> None:
        self.note.configure(text=text)

    def _refresh_members(self) -> None:
        selected = None
        current = self.listbox.curselection()
        if current and current[0] < len(self._member_ids):
            selected = self._member_ids[current[0]]
        self.listbox.delete(0, "end")
        self._member_ids = []
        for member in self.members:
            tags = [t for t, on in (("you", member["id"] == self.my_id), ("host", member.get("host")))
                    if on]
            suffix = f"  ({', '.join(tags)})" if tags else ""
            self.listbox.insert("end", member["name"] + suffix)
            self._member_ids.append(member["id"])
            if member["id"] == selected:
                self.listbox.selection_set("end")

    def _request_users(self) -> None:
        now = time.monotonic()
        if now - self._users_at >= USERS_REFRESH_SECONDS:
            self._users_at = now
            self._send({"type": "users"})

    def _fill_dropdown(self) -> None:
        query = self.invite_var.get().strip().casefold()
        self._dropdown_names = [name for name in self.online_users if query in name.casefold()]
        self.dropdown.delete(0, "end")
        if self._dropdown_names:
            self.dropdown.insert("end", *self._dropdown_names)
        else:
            self.dropdown.insert("end", "No online players found")
        self.dropdown.configure(height=min(DROPDOWN_ROWS, max(1, len(self._dropdown_names))))

    def _show_dropdown(self) -> None:
        self._request_users()
        self._fill_dropdown()
        self.dropdown.place(in_=self.invite_entry, x=0, rely=1.0, relwidth=1.0)
        self.dropdown.lift()

    def _hide_dropdown(self) -> None:
        self.dropdown.place_forget()

    def _toggle_dropdown(self) -> None:
        if self.dropdown.winfo_ismapped():
            self._hide_dropdown()
        else:
            self.invite_entry.focus_set()
            self._show_dropdown()

    def _set_invite(self, text: str) -> None:
        self._picking = True
        self.invite_var.set(text)
        self._picking = False

    def _invite_edited(self, *_args) -> None:
        if not self._picking:
            self._show_dropdown()

    def _step_dropdown(self, delta: int) -> str:
        if not self.dropdown.winfo_ismapped():
            self._show_dropdown()
        count = len(self._dropdown_names)
        if count:
            current = self.dropdown.curselection()
            index = current[0] + delta if current else (0 if delta > 0 else count - 1)
            index = max(0, min(count - 1, index))
            self.dropdown.selection_clear(0, "end")
            self.dropdown.selection_set(index)
            self.dropdown.see(index)
        return "break"

    def _pick_dropdown(self, _event=None) -> None:
        selection = self.dropdown.curselection()
        if selection and selection[0] < len(self._dropdown_names):
            self._set_invite(self._dropdown_names[selection[0]])
            self._hide_dropdown()
            self.invite_entry.focus_set()
            self.invite_entry.icursor("end")

    def _invite_return(self, _event=None) -> str:
        selection = self.dropdown.curselection() if self.dropdown.winfo_ismapped() else ()
        if selection and selection[0] < len(self._dropdown_names):
            self._set_invite(self._dropdown_names[selection[0]])
        return self._send_invite()

    def _invite_escape(self, _event=None) -> str | None:
        if self.dropdown.winfo_ismapped():
            self._hide_dropdown()
            return "break"
        return None

    def _outside_click(self, event) -> None:
        if (self.picker_open and event.widget != self.emoji_btn
                and not str(event.widget).startswith(str(self.picker))):
            self._hide_picker()
        if self.dropdown.winfo_ismapped() and event.widget not in (
                self.dropdown, self.invite_entry, self.arrow_btn):
            self._hide_dropdown()

    def _send_invite(self, _event=None) -> str:
        raw = clean_text(self.invite_var.get(), MAX_USERNAME_LEN)
        query = raw.casefold()
        if not query:
            self._note("Choose a player to invite.")
            return "break"
        names = [n for n in self.online_users if n.casefold() == query]
        names = names or [n for n in self.online_users if query in n.casefold()]
        if not names and not self.online_users:
            names = [raw]
        if len(names) != 1:
            self._note("No online player matches that name." if not names
                       else "Several players match. Pick one from the list.")
            return "break"
        if self._send({"type": "invite", "to": names[0]}):
            self._set_invite("")
            self._hide_dropdown()
        return "break"

    def _kick_selected(self) -> None:
        selection = self.listbox.curselection()
        if not selection:
            self._note("Select a member first.")
            return
        uid = self._member_ids[selection[0]]
        if uid == self.my_id:
            self._note("You can't kick yourself.")
            return
        name = self.members[selection[0]]["name"] if selection[0] < len(self.members) else "member"
        if self._send({"type": "kick", "id": uid}):
            self._note(f"Removed {name}.")

    def _delete_room(self) -> None:
        if self._confirm_job is None:
            self.delete_btn.configure(text="Confirm")
            self._confirm_job = self.root.after(3000, self._reset_delete)
        else:
            self._reset_delete()
            self._send({"type": "delete"})

    def _reset_delete(self) -> None:
        if self._confirm_job is not None:
            self.root.after_cancel(self._confirm_job)
            self._confirm_job = None
        self.delete_btn.configure(text="Delete room")

    def _copy_code(self) -> None:
        copy_to_clipboard(self.root, self.room)
        self.copy_btn.configure(text="Copied")
        self.root.after(1500, lambda: self.copy_btn.configure(text="Copy"))

    def _bind_drag(self, widget: tk.Misc) -> None:
        widget.bind("<ButtonPress-1>", self._drag_start, add="+")
        widget.bind("<B1-Motion>", self._drag_move, add="+")
        widget.bind("<ButtonRelease-1>", self._drag_end, add="+")

    def _drag_start(self, event) -> None:
        if self.active:
            self._drag = (event.x_root, event.y_root, self.root.winfo_x(), self.root.winfo_y())

    def _drag_move(self, event) -> None:
        if not self._drag:
            return
        x0, y0, wx, wy = self._drag
        x, y = self._clamp(wx + event.x_root - x0, wy + event.y_root - y0)
        self.root.geometry(f"+{x}+{y}")
        self._pos = (x, y)
        self._sync_backdrop()

    def _drag_end(self, _event) -> None:
        if not self._drag:
            return
        self._drag = None
        if self._pos is None:
            return
        base_x, base_y = self._base_origin()
        self.offset = (self._pos[0] - base_x, self._pos[1] - base_y)
        update_config(offset=list(self.offset))

    def _font_size(self) -> int:
        factor = (self.w / (OVERLAY_WIDTH * self.scale) + self.h / (OVERLAY_HEIGHT * self.scale)) / 2
        return max(FONT_SIZE_MIN, min(FONT_SIZE_MAX, round(FONT_SIZE_BASE * factor)))

    def _fit(self, w: int, h: int) -> tuple[int, int]:
        return max(self.min_w, min(self.max_w, w)), max(self.min_h, min(self.max_h, h))

    def _edge_zone(self, event) -> str:
        if not self.active:
            return ""
        grip = int(GRIP * self.scale)
        x = event.x_root - self.root.winfo_rootx()
        y = event.y_root - self.root.winfo_rooty()
        return ("n" if y < grip else "") + ("e" if x >= self.root.winfo_width() - grip else "")

    def _edge_hover(self, event) -> None:
        if self._resize:
            return
        cursor = {"n": "sb_v_double_arrow", "e": "sb_h_double_arrow",
                  "ne": "size_ne_sw"}.get(self._edge_zone(event), "")
        if cursor != self._cursor:
            self._cursor = cursor
            self.root.configure(cursor=cursor)

    def _edge_press(self, event) -> None:
        mode = self._edge_zone(event)
        if mode:
            self._hide_picker()
            self._drag = None
            self._resize = (event.x_root, event.y_root, self.w, self.h,
                            self.root.winfo_x(), self.root.winfo_y(), mode)

    def _resize_move(self, event) -> None:
        if not self._resize:
            return
        x0, y0, w0, h0, wx, wy, mode = self._resize
        w = max(self.min_w, min(self.max_w, w0 + event.x_root - x0)) if "e" in mode else w0
        if "n" in mode:
            top = user32.GetSystemMetrics(SM_YVIRTUALSCREEN)
            h = max(self.min_h, min(self.max_h, wy + h0 - top, h0 - event.y_root + y0))
        else:
            h = h0
        y = wy + h0 - h
        self.w, self.h = w, h
        self.root.geometry(f"{w}x{h}+{wx}+{y}")
        self._pos = (wx, y)
        if self._font_size() != self.font.cget("size"):
            self._rewrap()

    def _resize_end(self, _event) -> None:
        if not self._resize:
            return
        self._resize = None
        update_config(size=[round(self.w / self.scale), round(self.h / self.scale)])
        self._rewrap()

    def _rewrap(self) -> None:
        size = self._font_size()
        if self.font.cget("size") != size:
            self.font.configure(size=size)
            self.typing_font.configure(size=max(FONT_SIZE_MIN, size - 2))
            self._update_emoji_metrics()
        self.text_px = self.w - int(30 * self.scale)
        for line in self.lines:
            self._fill(line)
        self.note.configure(wraplength=self.w - int(60 * self.scale))
        self.root.update_idletasks()
        self._visible_ids = ()
        self._render(time.monotonic())

    def _reset_layout(self) -> None:
        self.offset = (0, 0)
        self.w, self.h = self._fit(int(OVERLAY_WIDTH * self.scale), int(OVERLAY_HEIGHT * self.scale))
        update_config(offset=[0, 0], size=[OVERLAY_WIDTH, OVERLAY_HEIGHT], bg_opacity=100)
        self.opacity_scale.set(100)
        self._set_opacity(100)
        self._pos = None
        self._reposition()
        self.root.update_idletasks()
        self._rewrap()

    def _clamp(self, x: int, y: int) -> tuple[int, int]:
        vx, vy = user32.GetSystemMetrics(SM_XVIRTUALSCREEN), user32.GetSystemMetrics(SM_YVIRTUALSCREEN)
        vw, vh = user32.GetSystemMetrics(SM_CXVIRTUALSCREEN), user32.GetSystemMetrics(SM_CYVIRTUALSCREEN)
        return (max(vx - self.w + 80, min(x, vx + vw - 80)),
                max(vy, min(y, vy + vh - 40)))

    def _get_minecraft_hwnd(self):
        if self._mc_hwnd and user32.IsWindow(self._mc_hwnd) and is_minecraft_window(self._mc_hwnd):
            return self._mc_hwnd
        self._mc_hwnd = find_minecraft_window()
        return self._mc_hwnd

    def _base_origin(self) -> tuple[int, int]:
        x = int(OFFSET_LEFT * self.scale)
        y = self.root.winfo_screenheight() - self.h - int(OFFSET_BOTTOM * self.scale)
        hwnd = self._get_minecraft_hwnd()
        if hwnd and not user32.IsIconic(hwnd):
            area = client_area(hwnd)
            if area and area[2] > 200 and area[3] > 200:
                left, top, _width, height = area
                x = left + int(OFFSET_LEFT * self.scale)
                y = top + height - self.h - int(OFFSET_BOTTOM * self.scale)
        return x, y

    def _reposition(self) -> None:
        base_x, base_y = self._base_origin()
        x, y = self._clamp(base_x + self.offset[0], base_y + self.offset[1])
        if (x, y) != self._pos:
            self.root.geometry(f"{self.w}x{self.h}+{x}+{y}")
            self._pos = (x, y)

    def _maintain(self) -> None:
        if self.auto_exit:
            if self._get_minecraft_hwnd():
                self._missed_checks = 0
            else:
                self._missed_checks += 1
                if self._missed_checks >= GAME_CLOSED_CHECKS:
                    self.game_closed = True
                    self.quit()
                    return
        if not self.active:
            self._reposition()
            keep_on_top(self.hwnd)
            self._stack_backdrop()


def acquire_single_instance() -> bool:
    kernel32.CreateMutexW.argtypes = [wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR]
    kernel32.CreateMutexW.restype = wintypes.HANDLE
    kernel32.CreateMutexW(None, False, "Local\\SyncOverlay")
    return ctypes.get_last_error() != 183


REQUIRED_SETTINGS = ("username", "room", "hotkey")


def run_setup(saved: dict, notice: str = "", bring_to_front: bool = False) -> dict | None:
    result = Launcher(saved, notice, bring_to_front).run()
    return None if result is None else save_settings(saved, **result)


def forget_room(saved: dict) -> dict:
    return save_settings(saved, room="", create=False, host_key="")


def run_overlay(saved: dict, auto_exit: bool = False) -> tuple[Overlay, dict]:
    while True:
        overlay = Overlay(runtime_config(saved), auto_exit)
        overlay.run()
        if overlay.exit_kind != "invite":
            return overlay, saved
        saved = save_settings(saved, room=overlay.next_room, create=False, host_key="")


def wait_for_game_to_close() -> None:
    while find_minecraft_window():
        time.sleep(WATCH_INTERVAL)


def run_auto(saved: dict) -> None:
    while True:
        while not find_minecraft_window():
            time.sleep(WATCH_INTERVAL)
        if not all(saved.get(k) for k in REQUIRED_SETTINGS):
            updated = run_setup(saved)
            if updated is None:
                wait_for_game_to_close()
                continue
            saved = updated
        overlay, saved = run_overlay(saved, auto_exit=True)
        if overlay.exit_kind:
            if overlay.exit_kind == "closed":
                saved = forget_room(saved)
            updated = run_setup(saved, overlay.exit_notice, bring_to_front=True)
            if updated is not None:
                saved = updated
                continue
        if not overlay.game_closed:
            wait_for_game_to_close()


def main() -> None:
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Sync.Overlay")
    except Exception:
        pass
    if ECO_MODE:
        enable_eco_mode()
    if not acquire_single_instance():
        if not AUTO_MODE:
            root = tk.Tk()
            root.withdraw()
            messagebox.showinfo(APP_NAME, "Sync is already running (it may be waiting "
                                          "in the background for Minecraft to start).")
            root.destroy()
        return
    saved = load_config()
    if UPDATES_ENABLED:
        threading.Thread(target=fetch_update, daemon=True).start()
    try:
        if AUTO_MODE:
            run_auto(saved)
            return
        notice, front = "", False
        while True:
            updated = run_setup(saved, notice, front)
            if updated is None:
                return
            saved = updated
            overlay, saved = run_overlay(saved)
            if not overlay.exit_kind:
                return
            if overlay.exit_kind == "closed":
                saved = forget_room(saved)
            notice, front = overlay.exit_notice, True
    except Exception as exc:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(APP_NAME, f"The overlay stopped unexpectedly:\n\n{exc}")
        root.destroy()


if __name__ == "__main__":
    main()

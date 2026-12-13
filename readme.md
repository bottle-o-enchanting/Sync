# Sync

Private chat for Minecraft Bedrock on Windows.

## Why Sync is useful

Public in-game chat on big servers is usually flooded. On servers like Zeqa, Swim or The Hive there is often no party chat for duos, only global chat, so talking to your partner means fighting through spam.

Sync lets you chat privately with your friends in a small overlay on top of the game. You create a room, share the code, and only the people in that room see your messages. It was originally made for Minecraft Bedrock, However it can be used as an overlay for any game.

## Features

- Private rooms
- Invite friends
- Remove members / Delete room
- Background mode listening for Minecraft
- Automatic updates

## Download and install

1. Go to the [Releases page](https://github.com/bottle-o-enchanting/Sync/releases).
2. Download `Sync-Setup.exe` from the latest release.
3. Run it and follow the steps.

**Seeing a "Windows protected your PC" warning?** This is normal, and it does not mean Sync is dangerous or that you are being hacked.

Windows shows this screen for any app from a small or new developer. To remove it, developers have to buy a paid certificate (a digital signature) every year. Sync is a free project, so it does not have one. Windows simply does not recognize the app yet, so it asks you to confirm.

To continue:

1. Click **More info**.
2. Click **Run anyway**.

To stay safe:

- Only download the installer from the official [Releases page](https://github.com/bottle-o-enchanting/Sync/releases). Do not use copies from other websites, videos or chats.
- All of Sync's code is public in this repository, so anyone can read exactly what it does.
- Some antivirus programs may wrongly flag small apps like this one. If you are unsure, you can scan the installer yourself at [virustotal.com](https://www.virustotal.com/) before running it.
- If you ever see this warning on a file that did not come from the official Releases page, do not run it.

Sync only runs on Windows.

## Getting started

1. Open Sync and enter a username.
2. Choose **Create** to get a room code, or **Join** and enter a friend's code.
3. Click **Launch**, then open Minecraft.
4. Press your hotkey (default `0`) to open the chat box in game.

## Privacy and safety

- Sync does not steal your data, does not sell your data, and is not a virus. The full source code is in this repository for anyone to read.
- Messages go through a relay server that only passes them on to the people in your room. The server does not store messages or keep a database. Messages are encrypted on their way to the server, but they are not end-to-end encrypted, so do not share passwords or private information.
- Sync listens to the keyboard only for your hotkey and for typing into the Sync chat box. Nothing you type is recorded.
- Your settings are saved on your own computer in `%LOCALAPPDATA%\Sync`.
- Sync contacts GitHub to check for new versions.

No program or internet activity can ever be called completely safe. Only download Sync from the official Releases page above. Do not trust copies from other websites, videos, or chats, because they may have been changed.

## Built with

- [Python](https://www.python.org/) and Tkinter for the app
- [websockets](https://pypi.org/project/websockets/) for real-time messaging
- [keyboard](https://pypi.org/project/keyboard/) for hotkeys
- [Pillow](https://pypi.org/project/pillow/) for emoji and images
- [emoji](https://pypi.org/project/emoji/) for the emoji list
- [PyInstaller](https://pyinstaller.org/) and [Inno Setup](https://jrsoftware.org/isinfo.php) to build the app and installer

## Free software

Sync is completely free. There are no plans to make money from its users, and there are no ads or paid features. It is kept running with free services such as [Render](https://render.com/) for the server and GitHub for hosting and releases.

## Support and suggestions

Sync is provided as is. Bug fixes are not promised, and the app will stay the way it is until a future update.

If you want a feature, you can open a suggestion in the [Issues](https://github.com/bottle-o-enchanting/Sync/issues) tab. Suggestions are welcome, but they may not be accepted.

## License

You are free to use Sync, share it, and show it in videos, as long as you use the official links from this repository. Sync may not be sold or used commercially, and the code may not be reused without credit. See the [LICENSE](LICENSE) file for the full terms.

## Disclaimer

Sync is an independent project. It is not affiliated with, endorsed by, or connected to Mojang, Microsoft, or any Minecraft server or network.

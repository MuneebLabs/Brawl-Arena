# Brawl Arena

A custom 2D arena brawler made with **Python** and **Pygame**. Choose a brawler, enter the arena, battle AI opponents, play locally with a friend on one keyboard, or connect two computers directly over a network.

> **Project status:** This repository contains the Python source code. It does not include a hosted game server, public matchmaking service, or prebuilt executable.

## Contents

- [Features](#features)
- [Brawlers](#brawlers)
- [Game modes](#game-modes)
- [Requirements](#requirements)
- [Installation and launch](#installation-and-launch)
- [How to play](#how-to-play)
- [Online multiplayer](#online-multiplayer)
- [Saved data](#saved-data)
- [Troubleshooting](#troubleshooting)
- [Project files](#project-files)
- [Network and security notes](#network-and-security-notes)
- [Credits and disclaimer](#credits-and-disclaimer)
- [License](#license)

## Features

- Custom-drawn arena graphics and brawler characters.
- Four selectable brawlers: Shelly, Colt, Barley, and El Primo.
- Solo matches against AI-controlled opponents.
- Same-keyboard local 2-player mode.
- Direct host-and-join multiplayer between two computers.
- Online 1v1 and 3v3-versus / 3v3-co-op formats.
- Player profiles and a locally saved leaderboard.
- Trophies, coins, wins, kills, and selected-brawler tracking.
- Procedurally generated retro-style sound effects.
- Keyboard, mouse, and auto-aim controls.

## Brawlers

| Brawler | Role | Play style |
|---|---|---|
| Shelly | Damage Dealer | Close-range spread attack |
| Colt | Sharpshooter | Rapid long-range shots |
| Barley | Artillery | Throws bottles that create damaging puddles |
| El Primo | Tank / Brawler | Close-range punches and a leaping Super |

Each brawler has different health, speed, range, attack behavior, and Super ability.

## Game modes

### Solo

Select **PLAY (1P)** to fight AI opponents.

- **Gem Grab:** A 3v3 match with two AI allies on your team and three AI opponents.
- **Bounty:** A 3v3 battle where the team objective is to reach the kill target.
- **Solo Showdown:** A 10-brawler survival match against nine AI opponents. Power boxes and a shrinking danger zone are part of the match.

The solo screen includes a short matchmaking-style transition, but this is **not** an online matchmaking service. Solo matches are run locally against the game's AI.

### Local 2-player

Two people can play on the same computer using one keyboard. Available modes include:

- **Bounty**
- **Gem Grab**
- **Showdown**
- **1v1 Duel**

### Online multiplayer

The host selects the online mode. Available formats include:

| Format | What it means |
|---|---|
| 1v1 Duel | Two human players face each other; the first elimination wins. |
| 1v1 Bounty | Two human players compete for the kill target. |
| 1v1 Gem Grab | Collect 10 gems and hold them through the countdown. |
| 1v1 Showdown | Break power boxes, collect power cubes, and survive the shrinking danger zone. |
| 3v3 Versus – Gem Grab / Bounty | The host and two Blue AI allies face the friend and two Red AI allies. |
| 3v3 Co-op – Gem Grab / Bounty | Both human players join the Blue team with one AI ally against three Red AI opponents. |

Only **one remote friend** can connect to a host in the current implementation.

## Requirements

- Windows, Linux, or macOS with a working Python installation.
- Python 3.10 or newer is recommended.
- Pygame.

The main game uses Python's standard library for networking, JSON, threading, and other utility functions. Pygame is the only external Python package required by the uploaded main game.

## Installation and launch

### 1. Download the repository

On GitHub, select **Code → Download ZIP**, then extract the folder.

Alternatively, clone it:

```bash
git clone https://github.com/YOUR-USERNAME/brawl-arena.git
cd brawl-arena
```

Replace `YOUR-USERNAME` with your GitHub username.

### 2. Open the folder in VS Code

Open the extracted `brawl-arena` folder in Visual Studio Code.

### 3. Create a virtual environment (recommended)

On Windows:

```powershell
py -m venv .venv
```

Activate it in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Or activate it in Command Prompt:

```bat
.venv\Scripts\activate.bat
```

### 4. Install the dependency

```bash
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
```

### 5. Run the game

```bash
py brawl_arena.py
```

On systems where the Python launcher `py` is unavailable, use:

```bash
python brawl_arena.py
```

On Windows, you can also double-click `run_game.bat`.

## How to play

### First launch

1. Start the game.
2. Enter a player name (up to 16 characters).
3. Press **Enter** or click the on-screen button.
4. Choose a brawler and game mode in the lobby.
5. Select a mode and start playing.

The game creates a local player profile automatically. Returning players can use their saved profile from the same computer.

### Main gameplay controls

| Action | Keyboard / mouse |
|---|---|
| Move | `W` `A` `S` `D` |
| Aim | Move the mouse |
| Primary attack | Left mouse button |
| Super ability | Right mouse button, when charged |
| Auto-aim and attack | `O`, `0`, or numpad `0` |
| Super with auto-aim | `Space` or `P` |
| Toggle sound | `M` |
| Leave the current match / return to its menu | `Esc` |

You can use either mouse aiming or keyboard auto-aim in solo and online matches. A Super becomes available when its charge reaches 100%.

### Local 2-player controls

Both players share the same keyboard:

| Action | Player 1 | Player 2 |
|---|---|---|
| Move | `W` `A` `S` `D` | Arrow keys |
| Primary attack | `O` / `0` | `Enter` |
| Super ability | `Space` / `P` | `Left Shift` / `Right Shift` |

Local 2-player mode uses auto-aim. Choose each player's brawler and the mode before starting.

### Lobby and menu shortcuts

| Key | Action |
|---|---|
| `Left` / `Right` or `A` / `D` | Change the selected brawler (menu-dependent) |
| `Tab` | Cycle the game mode |
| `Enter` / `Space` | Confirm or start |
| `L` | Open the leaderboard |
| `N` | Return to player-name entry |
| `2` | Open same-keyboard 2-player setup |
| `H` | Host an online room |
| `J` | Join a friend's online room |
| `Esc` | Return to the previous menu on setup screens |

The on-screen buttons can also be clicked with the mouse.

## Online multiplayer

Brawl Arena uses a **direct TCP connection**. One computer hosts the room and the other computer connects to the host's IP address. The current code uses **TCP port `5555`**.

There is no central game server, account system, public lobby browser, or automatic internet matchmaking.

### Option A: Play on the same Wi-Fi / local network

This is the easiest way to play online.

**On the host computer:**

1. Connect to the same Wi-Fi/router as your friend.
2. Run `brawl_arena.py`.
3. Enter your player name and open the lobby.
4. Press `H` or click **HOST ONLINE**.
5. The host screen displays your local IP address and port `5555`.
6. Choose your brawler and online mode.
7. Keep the host room open while your friend connects.

**On your friend's computer:**

1. Connect to the same Wi-Fi/router.
2. Run the same version of `brawl_arena.py`.
3. Enter a player name and open the lobby.
4. Press `J` or click **JOIN ONLINE**.
5. Enter the host's displayed local IP address.
6. Press `Enter` or click **CONNECT TO HOST**.
7. Once connected, the host can press **START MATCH**.

Both computers should run the same version of the game. The host chooses the online mode and starts the match.

### Option B: Play from different locations

For two computers on different home networks, the host's private Wi-Fi IP address usually cannot be reached directly from the internet.

A practical option is to use a trusted private-network VPN tool such as **Tailscale** or **ZeroTier** so both computers appear on the same virtual network:

1. Set up the same private VPN network on both computers.
2. Connect both computers to that network.
3. On the host computer, find its VPN-assigned IP address using the VPN app or Windows network details.
4. The host starts **HOST ONLINE**.
5. The joining player enters the host's VPN IP address on the **JOIN ONLINE** screen.
6. The host starts the match after the connection is established.

The game may display the computer's ordinary LAN address rather than its VPN address. In that case, the host should share the VPN-assigned address instead.

### Direct public-internet connection

Direct connection from another network may require the host's router to forward **TCP port `5555`** to the host computer. The joining player would then enter the host's public IP address.

This approach is more technical and is **not recommended for public or untrusted connections** with the current networking code. Some internet providers use carrier-grade NAT (CGNAT), which can prevent ordinary port forwarding from working.

### Windows Firewall

The first time Python hosts a room, Windows may show a firewall prompt.

- Allow the game/Python through the firewall on **Private networks** when playing on a trusted home network.
- Do not turn off Windows Firewall to make the game connect.
- Do not allow unknown people to connect to your computer.

### Online connection checklist

- Both computers are running the same game version.
- The host started **HOST ONLINE** before the friend tried to connect.
- The friend entered the correct host IP address.
- Both devices can reach each other on the network.
- TCP port `5555` is not blocked by the host's firewall or router.
- The host keeps the room open until the friend connects.

## Saved data

The game creates `brawl_leaderboard.json` in the working directory when it saves player information.

It stores local game data such as:

- Player names and generated player IDs.
- Trophies, coins, wins, and kills.
- Selected brawlers.
- The last entered host IP address.

This file is created automatically; you do not need to make it yourself. It is excluded by `.gitignore` because it is local player data and may contain a network address. Do not commit your personal leaderboard file to a public repository.

## Troubleshooting

| Problem | What to check |
|---|---|
| `No module named 'pygame'` | Activate your virtual environment and run `py -m pip install -r requirements.txt`. |
| Game window does not open | Confirm that Python and Pygame installed successfully, then run `py brawl_arena.py` from the project folder. |
| Host cannot start | Check whether another application is already using TCP port `5555`. |
| Friend cannot connect | Recheck the host IP, confirm both devices are on the same network, and review the host's Private-network firewall permission. |
| Connection works on Wi-Fi but not across homes | Use a private VPN network, or investigate router NAT/port-forwarding limitations. |
| Leaderboard seems reset | Check that the game is being launched from the same folder where `brawl_leaderboard.json` is stored. |

## Project files

```text
brawl-arena/
├── brawl_arena.py          # Main game; run this file
├── net_link.py             # Standalone networking helper
├── requirements.txt        # Python dependency list
├── run_game.bat            # Windows launch helper
├── .gitignore              # Excludes local/generated files
└── README.md               # Project and gameplay guide
```

**About `net_link.py`:** The current `brawl_arena.py` file already contains its own `NetSession` networking implementation and does not import `net_link.py`. The helper is included as a separate reference file; it is not needed to launch the current game.

## Network and security notes

The current multiplayer implementation is an early direct-connection feature. It sends game messages over TCP, but the uploaded code does not implement transport encryption, player authentication, or a protected public matchmaking service.

- Only connect with people you trust.
- Prefer a private LAN or private VPN network.
- Do not publish your IP address or `brawl_leaderboard.json`.
- Do not expose the game's listening port to the public internet for unrestricted access.
- A public release intended for strangers should add proper authentication, encrypted transport, input validation, and server-side protections first.

## Credits and disclaimer

Created as a personal Python/Pygame game-development project.

Brawl Arena is an unofficial, non-commercial fan-made project and is not affiliated with, endorsed by, or sponsored by Supercell. Any third-party game names or character names belong to their respective owners.

## License

No open-source license has been selected for this repository. Until you add a license, visitors can view the public code on GitHub, but you have not explicitly granted general permission to reuse, modify, or redistribute it.

Choose and add a license only after confirming that you have the rights to license all code and content in the repository.

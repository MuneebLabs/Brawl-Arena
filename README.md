 <div align="center">

# 🎮 BRAWL ARENA

### Enter the Arena. Choose Your Brawler. Fight for Victory.

**A fan-made 2D arena brawler developed with Python and Pygame.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Pygame](https://img.shields.io/badge/Framework-Pygame-00A86B)](https://www.pygame.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)](#requirements)
[![Multiplayer](https://img.shields.io/badge/Multiplayer-LAN%20%2B%20Direct%20IP-0A9396)](#online-multiplayer)
[![Project](https://img.shields.io/badge/Project-Fan--Made-orange)](#fan-made-project-disclaimer)

*Battle against AI, challenge a friend locally, or connect online through direct multiplayer.*

</div>

---

## 📖 About the Project

**Brawl Arena** is a custom 2D arena brawler inspired by the gameplay style of Brawl Stars, built using **Python and Pygame**.

The project brings together different game modes, selectable brawlers, AI opponents, local multiplayer, and direct network-based multiplayer.

Whether you want to fight AI opponents, play with someone on the same keyboard, or challenge a friend over a network, Brawl Arena offers multiple ways to enter the arena.

This is an independent fan-made project created for educational and entertainment purposes.

## ✨ Features

- 🎮 Custom 2D arena gameplay.
- 🥊 Four selectable brawlers.
- 🤖 Solo matches against AI opponents.
- 👥 Local 2-player gameplay using one keyboard.
- 🌐 Direct host-and-join online multiplayer.
- ⚔️ Online 1v1 and 3v3 game formats.
- 🏆 Local player profiles and leaderboard.
- 🪙 Trophies, coins, wins, and kills tracking.
- 🔊 Procedurally generated sound effects.
- 🎯 Mouse aiming and keyboard auto-aim.
- 💾 Automatic local game-data saving.

## 🥊 Available Brawlers

| Brawler | Role | Play Style |
|---|---|---|
| Shelly | Damage Dealer | Close-range spread attack |
| Colt | Sharpshooter | Rapid long-range shots |
| Barley | Artillery | Throws bottles that create damaging puddles |
| El Primo | Tank / Brawler | Close-range punches and a leaping Super |

Each brawler has different health, movement speed, attack behavior, range, and Super ability.

## 🕹️ Game Modes

### 1. Solo Mode

Play independently against AI-controlled opponents.

Available modes:

- **Gem Grab:** A 3v3 match with AI teammates and opponents.
- **Bounty:** A team-based battle where the objective is to reach the kill target.
- **Solo Showdown:** A 10-brawler survival match against nine AI opponents, featuring power boxes and a shrinking danger zone.

The solo screen includes a matchmaking-style transition, but matches are played locally against AI rather than through an online matchmaking service.

### 2. Local Multiplayer

Play with a friend on the same computer using one keyboard.

Available modes:

- Bounty
- Gem Grab
- Showdown
- 1v1 Duel

### 3. Online Multiplayer

Connect two computers directly using a host-and-join TCP/IP connection.

Available formats:

| Format | Description |
|---|---|
| 1v1 Duel | Two human players face each other. |
| 1v1 Bounty | Compete to reach the kill target. |
| 1v1 Gem Grab | Collect 10 gems and hold them through the countdown. |
| 1v1 Showdown | Collect power cubes and survive the shrinking danger zone. |
| 3v3 Versus | Two human players lead separate teams with AI teammates. |
| 3v3 Co-op | Both human players join the same team alongside AI teammates. |

**Note:** The current implementation supports one remote friend connecting to the host. It does not include public matchmaking or a central multiplayer server.

## ⚙️ Requirements

Before running the game, make sure you have:

- Windows, Linux, or macOS.
- Python 3.10 or newer recommended.
- Pygame installed.
- Visual Studio Code or another Python-compatible editor (optional).

Pygame is the only external Python package required by the main game.

## 🚀 Installation & Setup

### Step 1: Download the Project

Download the repository using GitHub's **Code → Download ZIP** option and extract it.

Alternatively, clone the repository:

```bash
git clone https://github.com/MuneebLabs/Brawl-Arena.git
cd Brawl-Arena
```

### Step 2: Open in VS Code

Open the extracted project folder in Visual Studio Code.

### Step 3: Create a Virtual Environment

On Windows:

```bash
py -m venv .venv
```

Activate it using PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Or Command Prompt:

```bat
.venv\Scripts\activate.bat
```

### Step 4: Install Dependencies

```bash
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
```

### Step 5: Launch the Game

```bash
py brawl_arena.py
```

Alternatively, use:

```bash
python brawl_arena.py
```

On Windows, you can also double-click:

`run_game.bat`

## 🎯 Controls & Gameplay

### Main Gameplay Controls

| Action | Controls |
|---|---|
| Move | `W` `A` `S` `D` |
| Aim | Mouse movement |
| Primary Attack | Left Mouse Button |
| Super Ability | Right Mouse Button |
| Auto-Aim & Attack | `O`, `0`, or Numpad `0` |
| Super with Auto-Aim | `Space` or `P` |
| Toggle Sound | `M` |
| Leave Match / Return | `Esc` |

A Super ability becomes available when its charge reaches 100%.

### Local 2-Player Controls

| Action | Player 1 | Player 2 |
|---|---|---|
| Move | `W` `A` `S` `D` | Arrow Keys |
| Primary Attack | `O` / `0` | `Enter` |
| Super Ability | `Space` / `P` | `Left Shift` / `Right Shift` |

Local multiplayer uses auto-aim.

### Lobby & Menu Controls

| Key | Action |
|---|---|
| `Left` / `Right` or `A` / `D` | Change selected brawler |
| `Tab` | Cycle game mode |
| `Enter` / `Space` | Confirm or start |
| `L` | Open leaderboard |
| `N` | Return to player-name entry |
| `2` | Open local multiplayer |
| `H` | Host online game |
| `J` | Join online game |
| `Esc` | Return to previous menu |

Mouse clicks can also be used for on-screen buttons.

## 🌐 Online Multiplayer Setup

Brawl Arena uses a direct TCP connection. One computer hosts the room, while another computer joins using the host's IP address.

The game currently uses **TCP port 5555**.

### Option 1: Same Wi-Fi Network

This is the easiest way to play with a friend.

**Host:**

1. Connect to your Wi-Fi network.
2. Launch the game.
3. Enter your player name.
4. Press `H` or select **HOST ONLINE**.
5. Share the displayed local IP address with your friend.
6. Select your brawler and game mode.
7. Wait for your friend to connect.

**Joining Player:**

1. Connect to the same Wi-Fi network.
2. Launch the game.
3. Enter your player name.
4. Press `J` or select **JOIN ONLINE**.
5. Enter the host's IP address.
6. Press `Enter` or select **CONNECT TO HOST**.

Once connected, the host can start the match.

### Option 2: Different Networks

For playing from different locations, a private VPN network such as **Tailscale** or **ZeroTier** can help connect both computers.

General steps:

1. Set up a private VPN network on both computers.
2. Connect both computers to the same virtual network.
3. Find the host's VPN-assigned IP address.
4. Start **HOST ONLINE** on the host computer.
5. Enter the VPN IP address on the joining computer.
6. Connect and start the match.

The game may display the host's ordinary LAN address rather than its VPN address. Use the VPN-assigned address when connecting across different networks.

### Connection Information

- Connection type: TCP/IP
- Default port: `5555`
- Connection method: Direct host and join
- Remote players: One friend per host
- Public matchmaking: Not available
- Dedicated server: Not included

**Firewall note:** Allow Python through Windows Firewall on trusted private networks when necessary. Do not disable your firewall or expose the game to unrestricted public connections.

## 💾 Player Profiles & Saved Data

Brawl Arena automatically saves local player information in:

`brawl_leaderboard.json`

The file stores information such as:

- Player names and IDs.
- Trophies and coins.
- Wins and kills.
- Selected brawlers.
- Last entered host IP address.

The file is generated automatically when needed.

It is excluded from Git using `.gitignore` because it contains local player data.

## 🛠️ Troubleshooting

| Problem | Solution |
|---|---|
| `No module named pygame` | Run `py -m pip install -r requirements.txt`. |
| Game does not launch | Check Python installation and run the game from its project folder. |
| Host cannot start | Check whether TCP port `5555` is already in use. |
| Friend cannot connect | Verify the IP address, network connection, and firewall permissions. |
| Multiplayer works only on Wi-Fi | Consider a private VPN network for different locations. |
| Leaderboard does not show previous data | Make sure the game is launched from the same directory containing `brawl_leaderboard.json`. |

## 📁 Project Structure

```text
Brawl-Arena/
│
├── brawl_arena.py          # Main game
├── net_link.py             # Standalone networking helper
├── requirements.txt        # Python dependencies
├── run_game.bat            # Windows launch script
├── .gitignore              # Git ignored files
└── README.md               # Project documentation
```

**Important:** The main `brawl_arena.py` file contains its own networking implementation and does not import `net_link.py`. The helper is included as a separate reference file and is not required to launch the current game.

## 🔒 Network & Security Notes

The current multiplayer implementation is an early direct-connection feature.

It does not include:

- A dedicated multiplayer server.
- Public matchmaking.
- Player authentication.
- Encrypted network communication.
- A public lobby browser.

For safer testing:

- Play with people you trust.
- Prefer private LAN or VPN connections.
- Avoid sharing your public IP address.
- Do not expose port `5555` to unrestricted public connections.
- Keep your local player data out of public commits.

A public release intended for unrestricted internet play would require additional security and networking improvements.

## 🙏 Fan-Made Project Disclaimer

Brawl Arena is an independent, non-commercial fan-made game inspired by **Brawl Stars**.

This project is created for educational and entertainment purposes. It is not affiliated with, endorsed by, or sponsored by Supercell.

Brawl Stars, its characters, names, logos, and related trademarks belong to Supercell and their respective owners.

This project does not claim ownership of any third-party intellectual property. Any original code and independently created assets remain the property of their respective creators.

## 🛡️ Copyright & Permissions

The original source code and independently created project files in this repository belong to their respective creators.

You are welcome to:

- Explore the repository.
- Download and play the game.
- Share the repository link with others.
- Report bugs and suggest improvements.

However, you must obtain **prior written permission** from the respective creator before copying, reusing, modifying, redistributing, publishing, or incorporating their original code or files into another project.

Viewing and playing the project does not grant permission to reuse its source code or original materials.

Third-party names, trademarks, and materials remain the property of their respective owners.

## ©️ License

This repository currently does not include an open-source license.

The project is publicly available for viewing and personal gameplay, but no general permission is granted to reuse, modify, or redistribute its original source code or files.

If you wish to use any part of the original project in another work, please contact the respective creator for permission first.

---

<div align="center">

**Made with Python, Pygame, and a passion for game development.** 🖤

*Thanks for checking out Brawl Arena!*

</div>

## 👨‍💻 Author/Creator

**Muneeb**

🎓 BS Avionics Engineering Student  
💻 Programming & Aviation Technology Enthusiast

🔗 [GitHub Profile](https://github.com/MuneebLabs)

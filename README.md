<h1 align="center">Metal Gear Solid Recompiled</h1>

<p align="center">
  <b>The PlayStation version of Metal Gear Solid, running as a native program on your computer.</b><br>
  The console's own speed, no BIOS to find. Built from <i>your own</i> disc.
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/metal-gear-solid/"><img src="docs/readme/site.svg" width="460" alt="Visit the game page: videos, features and install guide"></a>
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/metal-gear-solid/install/macos/"><img src="docs/readme/macos.svg" height="44" alt="Install on macOS"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/metal-gear-solid/install/windows/"><img src="docs/readme/windows.svg" height="44" alt="Install on Windows"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/metal-gear-solid/install/linux/"><img src="docs/readme/linux.svg" height="44" alt="Install on Linux"></a>
  <a href="https://discord.gg/Ad9BwSzctP"><img src="docs/readme/discord.svg" height="44" alt="Join the Discord"></a>
</p>

<p align="center">
  <a href="https://github.com/BenGlut/MetalGearSolidRecomp/releases/latest"><img src="https://img.shields.io/github/v/release/BenGlut/MetalGearSolidRecomp?label=version&color=6ee696" alt="Latest version"></a>
  <a href="https://github.com/BenGlut/MetalGearSolidRecomp/releases"><img src="https://img.shields.io/github/downloads/BenGlut/MetalGearSolidRecomp/total?color=555" alt="Downloads"></a>
</p>

<p align="center">
  <img src="docs/readme/hero.webp" alt="Snake on the dock, recorded from this port" width="640">
</p>

<p align="center"><sub>Recorded from this port at internal resolution 4x, played by a script.</sub></p>

<div align="center">

| <img src="docs/readme/start.svg" width="36" height="36" alt=""> | <img src="docs/readme/speed.svg" width="36" height="36" alt=""> | <img src="docs/readme/played.svg" width="36" height="36" alt=""> | <img src="docs/readme/region.svg" width="36" height="36" alt=""> |
|:---:|:---:|:---:|:---:|
| **No BIOS to find** | **Original speed** | **First version: disc 1** | **English (USA)** |

**Languages in the game:** 🇬🇧 English

**The disc you need:** `Metal Gear Solid (USA) (Disc 1)`, reference SLUS-00594, first pressing (not "Rev 1").

</div>

> [!IMPORTANT]
> **You need your own copy of the game.** This project contains no game code or data
> from the disc. The game is built on your computer from your disc image.

> [!WARNING]
> **This first version stops at the end of disc 1**: changing to disc 2 is not supported yet. The later "Rev 1" pressing, the
> European and the Japanese discs are not supported yet either.

## Contents

- [What it looks like](#what-it-looks-like)
- [What works](#what-works)
- [Play in four steps](#play-in-four-steps)
- [HD textures](#hd-textures)
- [Controls](#controls)
- [Troubleshooting](#troubleshooting)
- For developers: [build from source](#build-from-source), [framework](#framework), [repository layout](#repository-layout)
- [Other ports of the same game](#other-ports-of-the-same-game), [credits](#credits), [license](#license) and [legal](#legal)

## What it looks like

| | | |
|:---:|:---:|:---:|
| <img src="docs/screenshots/title.jpg" alt="Choosing the level of difficulty"> | <img src="docs/screenshots/dock.jpg" alt="Snake on the dock"> | <img src="docs/screenshots/codec.jpg" alt="A Codec call with Mei Ling"> |
| <img src="docs/screenshots/sneak.jpg" alt="A guard at the heliport, his field of vision on the radar"> | <img src="docs/screenshots/heliport.jpg" alt="Looking over the heliport through the scope"> | <img src="docs/screenshots/save.jpg" alt="Mei Ling asks whether to save"> |

<p align="center"><sub>Pictures from this port; the dock, the Codec and the heliport with the HD textures on.</sub></p>

## What works

| | | |
|---|---|---|
| <img src="docs/readme/i-played.svg" width="24" height="24" alt=""> | **Played** | By a script, not by a person: the menus, the whole dock from New Game to the heliport (on Easy, with the pad alone), the Codec, a 20-minute run without a stop, and a save at the heliport loaded after a restart. The rest of the game is not tested |
| <img src="docs/readme/i-speed.svg" width="24" height="24" alt=""> | **Speed** | The game runs at the console's speed, about 30 new pictures a second on the dock and 20 in its flooded part (Mac mini M4 and M6, 4x resolution; not compared with a console) |
| <img src="docs/readme/i-start.svg" width="24" height="24" alt=""> | **Sound** | Sound plays, the title music too; nobody has listened to it yet. No gap in a 20-minute run, nor in the opening at normal speed (Mac mini M4, doing nothing else) |
| <img src="docs/readme/i-adds.svg" width="24" height="24" alt=""> | **Memory card** | A game saved with Mei Ling at the heliport, then loaded after a restart |
| <img src="docs/readme/i-region.svg" width="24" height="24" alt=""> | **Language** | English only, like the American disc |
| <img src="docs/readme/i-disc.svg" width="24" height="24" alt=""> | **BIOS** | None to find: the free OpenBIOS is built in |

On Linux: installed from the kit on a fresh Ubuntu 24.04 (x86-64) with the packages below; the game starts. Speed, sound and a
graphics card were not tested there.

This is an **early version**. A script played it on macOS (Apple Silicon); no person has played it yet, and a real controller
is not tested. [NOTES.md](NOTES.md) says what was checked and how.
Tell us how far you get: [open an issue](https://github.com/BenGlut/MetalGearSolidRecomp/issues) with your system and the
place in the game.

On a Windows 11 PC (Core i5-6500, Intel HD Graphics 530) a script built the 0.1.0 kit in 28 minutes and played from New Game to the first
steps of the dock: Codec, pause, Snake runs, crouches and crawls (speed and sound were not measured there).

## Play in four steps

### 1. Download the game for your system

| macOS | Windows | Linux |
|:---:|:---:|:---:|
| Apple Silicon (M1 or newer) | Windows 10 / 11, 64-bit | x64 |
| `…-macos-arm64.zip` | `…-windows-x64.zip` | `…-linux-x64.zip` |
| Set up and played by a script (Apple Silicon) | First minutes played by a script (Windows 11, 0.1.0) | Starts on Ubuntu 24.04, not played yet |

All three are on the **[latest release page](https://github.com/BenGlut/MetalGearSolidRecomp/releases/latest)**. Unzip yours
into a folder of its own, for example `Documents/Metal Gear Solid`.

### 2. Have your disc image ready

You need the **American (NTSC) disc 1, SLUS-00594**, as a `.cue` file with its `.bin` file. The data track of the supported
pressing has the MD5 `f1ff786c5ff2fc4c0701a1fee068ea95`. To make an image from your own disc, use
[redumper](https://github.com/superg/redumper) with a CD drive.

### 3. Install the build tools (once)

The game is compiled on your computer, so it needs a C compiler and a few tools.

| System | What to do |
|---|---|
| **macOS** | Open **Terminal** and run the two lines below. The first one opens an Apple installer: click *Install*. The second needs [Homebrew](https://brew.sh). |
| **Windows** | Nothing: the kit fetches its own tools. |
| **Linux** | A compiler, CMake, Ninja, Python 3.11 or newer and some libraries: the Ubuntu 24.04 command below installs them. On another system, install the same packages under the names they have there. |

```bash
xcode-select --install
```

```bash
brew install cmake ninja python
```

**Ubuntu 24.04:**

```bash
sudo apt install build-essential cmake ninja-build pkg-config python3 zlib1g-dev \
  libgl1-mesa-dev libopengl0 libx11-dev libxext-dev libxrandr-dev libxcursor-dev \
  libxfixes-dev libxi-dev libxss-dev libxtst-dev libxkbcommon-dev libwayland-dev \
  wayland-protocols libdecor-0-dev libasound2-dev libpulse-dev libudev-dev
```

### 4. Start the game and let it build itself

1. In the folder you unzipped, open **`Metal_Gear_Solid`** (`Metal_Gear_Solid.exe` on Windows).
2. In the setup window, click **Browse Disc** and choose your `.cue` file. Leave the BIOS as it is.
3. Click **Generate & rebuild…** and wait: about 5 minutes on a Mac mini M6. The folder then takes about 2.8 GB.
4. The launcher opens by itself. Click **Confirm BIOS and Disc**, then **▶ PLAY**.

Your saves are the memory card files in the folder you unzipped: in **`saves`**, or in **`build-release/saves`** if you changed
settings in the setup window. Keep a copy of them before you change version. Nothing else is recorded unless you turn it on in the
launcher's **Mods** page.

**To update:** close the game, unzip the new kit over the same folder and replace the files, then open **`Metal_Gear_Solid`**: the
window names the version it found. Click **Generate & rebuild** again; it compiles the whole game again (some minutes). Your memory
cards, save states, settings and HD textures stay. If you moved or renamed the folder after installing it, unzip into a new one.
On a Mac, do not drag the new folder onto the old one and choose **Replace**: that deletes your saves. In Terminal instead (adjust
both paths):

```bash
unzip -o "$HOME/Downloads/MetalGearSolidRecomp-0.2.0-macos-arm64.zip" -d "$HOME/Documents/Metal Gear Solid"
```

> [!TIP]
> **macOS says the app "cannot be opened" or "is damaged"?** The download is not signed by Apple. In Terminal, run this once
> on the folder you unzipped (adjust the path), then open the game again:
> ```bash
> xattr -dr com.apple.quarantine "$HOME/Documents/Metal Gear Solid"
> ```

## HD textures

In the launcher open **Mods** and turn on **HD Textures (from your disc)**. Choose OpenGL and an internal resolution of 4x
or more. At the next start the pictures are made from your own disc, once: about ten minutes and 1.2 GB on a Mac with a recent
chip. Off, the game shows the disc's own textures.
A save state made with them off (or with 0.1.0) keeps the disc's pictures until the game loads its next area.

- **In HD:** the sets, the people, the objects, the menus, the Briefing mode and the portraits of the Codec.
- **As on the disc:** the text the game writes on the screen (subtitles, credits) and the films.

## Controls

The buttons of the original pad, on the keyboard:

| Pad | Key | In the game |
|:---:|:---:|---|
| D-pad | Arrow keys | Walk, run |
| Cross | `X` | Crouch, crawl |
| Circle | `S` | Punch; choose in the menus |
| Square | `Z` | Use the weapon, grab a guard |
| Triangle | `A` | Look in first person |
| L2, R2 | `E`, `R` | Items, weapons |
| L1, R1 | `Q`, `W` | Quick item, quick weapon |
| Select | Right `Shift` | Open the Codec |
| Start | `Enter` | Pause |

Every key can be changed in the launcher's **Controller** page. The game is set to the pad without sticks (digital).

## Troubleshooting

<details>
<summary><b>The build does not accept my disc</b></summary>

Only disc 1 of the American version, SLUS-00594, first pressing, is supported. A disc marked "Rev 1", a European or a
Japanese disc is refused. Choose the `.cue` file, not the `.bin`, and keep the two in the same folder.
</details>

<details>
<summary><b>"No module named 'tomllib'", or the setup stops at once</b></summary>

Python is too old: it must be 3.11 or newer, and the one that comes with macOS is not. Install a newer one with
`brew install python`, then open the game from a new Terminal window. `python3 --version` shows which one is used.
</details>

<details>
<summary><b>The game asks for disc 2</b></summary>

That is the end of what this version can play. Disc change is planned; keep your memory card.
</details>

<details>
<summary><b>Still stuck?</b></summary>

[Open an issue](https://github.com/BenGlut/MetalGearSolidRecomp/issues) with your system, the step where it stops and the
last lines shown in the terminal.
</details>

## Build from source

The kit is the simple way to play. To work on the project, with the tools of step 3:

```bash
git clone --recursive https://github.com/BenGlut/MetalGearSolidRecomp
```

```bash
cd MetalGearSolidRecomp
```

```bash
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
```

```bash
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Metal_Gear_Solid
```

## Framework

The game's MIPS code is translated to C ahead of time by [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp), then
compiled for your computer. The launcher is [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui).
[NOTES.md](NOTES.md) explains how the disc and the game are laid out.

## Repository layout

| Path | Contents |
|---|---|
| `game.toml`, `seeds/`, `aot/` | Configuration of the game, its functions, and the recipe for its code loaded from the disc |
| `tools/` | Checks, the scripts that play the game, measures |
| `packaging/`, `scripts/` | How the kits are made |
| `docs/` | The pictures of this page |
| `psxrecomp/`, `recomp-ui/` | Framework submodules |
| [`NOTES.md`](NOTES.md) | How the game works, what was found on the disc |

## Other ports of the same game

Two other projects recompile Metal Gear Solid with psxrecomp, and were public before this one:
[metal-gear-solid-recomp](https://github.com/alexbeavs-ps1-ports/metal-gear-solid-recomp) by Alexbeav (the American "Rev 1"
discs, with the console's own BIOS) and [metal-gear-solid-recomp](https://github.com/aitorcachero/metal-gear-solid-recomp) by
aitorcachero (the Spanish discs, Windows). Nothing was copied from them. This one supports the first American pressing and
starts with the free OpenBIOS.

## Credits

- **[psxrecomp and recomp-ui](https://github.com/RetroPortingToolKit)**: the recompiler, the runtime and the launcher.
- **[OpenBIOS](https://github.com/grumpycoders/pcsx-redux/tree/main/src/mips/openbios)** of the PCSX-Redux project (MIT): the free PlayStation BIOS.
- **[PSX-SPX](https://psx-spx.consoledev.net/)**: how the console behaves.
- The game was studied before by [mgs_reversing](https://github.com/FoxdieTeam/mgs_reversing), a decompilation. Nothing of it
  is used here: what this project knows comes from the disc and the running game.

## License

[PolyForm Noncommercial 1.0.0](LICENSE) for this project's own work. The submodules keep their own licenses.

## Legal

This is an unofficial fan project, not affiliated with or endorsed by Konami or Sony. Names and pictures belong to their
owners. No game data is distributed here: use a disc you own, and keep the built game for yourself.

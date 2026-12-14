# Project Zomboid 3DS

An unofficial native reimplementation of Project Zomboid Build 41 for Nintendo 3DS, maintained by **Nookitlicious**. Designed around Old 3DS hardware, dual-screen controls and single-player survival.

## Expansion 5.0 — Alpha 1

> Private release candidate. Testing is in progress. The game has passed maintainer hardware testing; the Windows installer has completed a clean installation and an upgrade. Linux and macOS builds are not yet verified or available. Do not redistribute test downloads. No public release has been approved.

- [Releases](https://github.com/Nookitlicious/Project-Zomboid-3DS/releases)
- [What's new since Expansion 4.1b](docs/ALPHA1-CHANGELOG.md)
- [Private tester instructions](docs/ALPHA1-TESTING.md)
- [Issues](https://github.com/Nookitlicious/Project-Zomboid-3DS/issues)
- [Discord](https://discord.gg/GjMYQ8hm4j)

## Features

- Full Kentucky world export, exploration, buildings and floor-aware interactions.
- Real-time skeletal player rendering using original-model geometry prepared locally, with clothing and equipment support and expanded character creation.
- Zombies, combat, shoving, stomping, vehicles and vehicle mechanics.
- Dual-screen HUD, contextual actions, inventory, health, crafting and map.
- Survival systems including hunger, thirst, exercise, muscle strain, nutrition, illness, medical treatment and a subset of crafting, construction and advanced survival interactions.
- Guided 175-mission tutorial, persistent saves and a 90-minute default in-game day.
- English and Spanish language options, including translated item names and tutorial instructions.
- Automatic loading screen with survival hints and a bug-report link; improved scenery streaming and inventory graphics.
- Reduced storage footprint through asset compression and consolidation.

This is an Alpha, not a complete implementation of the PC game. Some original art, animation combinations, loot rules, specialized interactions and translated dynamic text remain incomplete or unverified. Animals, basements, multiplayer and full PC mod compatibility are not included.

## Universal Installer Beta 1.0

| Platform | Status |
| --- | --- |
| Windows | Maintainer clean installation and upgrade completed; further tester launch checks pending |
| Linux | Build preparation; no verified installer yet |
| macOS | Build preparation; no verified installer yet |

The installer is intended to support arbitrary game paths and SD drive letters, verify matching Build 41 files, install directly to the destination, preserve recognized saves and settings, reuse unchanged files and retire known obsolete installation folders. It does not install the CIA automatically on the console.

Requirements: a legally obtained matching PC Build 41 installation, a homebrew-enabled Nintendo 3DS/2DS with FBI, and an initialized SD card. Allow at least 8 GB free for a fresh installation; upgrades may need additional destination space until verified files replace old assets. Keep a separate copy of important saves before testing. Build 42 is not supported. Non-Steam copies are not independently verified.

### Installation

Once a test installer is available for your platform:

1. Download the authorized installer using the link provided to the testing group.
2. Insert the SD card into your computer.
3. Open the installer, select your original Build 41 folder and the root of your SD card. Choose a backup location outside that destination.
4. Start installation or updating and confirm the destination and any old folders selected for cleanup. Do not disconnect the SD card during the operation.
5. After successful verification, safely eject the card and insert it into the 3DS.
6. Open FBI and install `Project-Zomboid-Expansion5.0-Alpha1.cia` from the `cias` folder.
7. Launch the game from the HOME Menu.

The same CIA is used on every PC platform. The CIA alone is not a complete installation. The target layout is `3ds/zomboid3ds/` plus the CIA under `cias/`.

### Testing and performance

Maintainer-reported Windows test times: clean installation **2:42**; major upgrade **18:58** following an installer settings-conflict fix. These are individual observations, not guaranteed times. Save migration and legacy removal should be checked by testers; a conflicting actual save can stop an update for safety. No full backup of replaced game assets is promised. Back up any custom files separately.

Old 3DS is the primary performance target. The current candidate passed maintainer gameplay and rolling scenery feedback; no exhaustive all-map or independent hardware regression is claimed. Report console type and game/installer version with issues.

## Controls

Open the in-game Controls guide for the current bindings and context-specific actions. Circle Pad moves; A interacts; B runs or cancels; L aims; R stomps; Y opens nearby actions; SELECT operates the camera; the touch screen provides inventory, map and dedicated survival menus. Other actions depend on the active screen and equipment.

## Development and previous releases

See [Building and local setup](docs/BUILDING.md) for historical native development instructions and [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidance. These older build instructions do not yet reproduce the final Alpha CIA. Previous releases remain in the repository history.

## Credits and AI-assisted development

- The Indie Stone — original Project Zomboid game, art, audio and design.
- Nookitlicious — project maintainer, design direction, development decisions, compilation, asset preparation, hardware testing and release management.
- devkitPro, libctru, citro2d, citro3d and tool contributors — Nintendo 3DS development ecosystem.

This project uses maintainer-directed development and AI-assisted programming using OpenAI language models for implementation, debugging, tooling, optimization and documentation. This is a separate native reimplementation, not a fork of the original engine or Fallout 2 Community Edition. It is not endorsed by The Indie Stone or Nintendo.

## License and original game assets

See [LICENSE.md](LICENSE.md). Original commercial game assets and locally generated asset data are not authorized for public redistribution merely because a user owns the original game. Distribution and source provenance review remain outstanding. No unauthorized asset package or public installer link is provided here. Do not upload personal saves, commercial game files or identifying paths to Issues.

# Project Zomboid 3DS

**Expansion 5.0 — Alpha 1**

An unofficial native reimplementation of Project Zomboid Build 41 for the Nintendo 3DS family, developed by **Nookitlicious**. Explore Kentucky, scavenge for supplies, fight zombies, build a shelter and survive — with dual-screen controls and a focus on Old Nintendo 3DS hardware.

[Downloads & releases](https://github.com/Nookitlicious/Project-Zomboid-3DS/releases) · [Full changelog](docs/ALPHA1-CHANGELOG.md) · [Discord community](https://discord.gg/GjMYQ8hm4j) · [Report a bug](https://github.com/Nookitlicious/Project-Zomboid-3DS/issues)

> **Alpha software:** This is an independent fan project, not an official port or a complete implementation of the PC game. A legally obtained copy of Project Zomboid Build 41 is required.

## What's new in Expansion 5.0?

Expansion 5.0 is the next major milestone following Expansion 4.1b Pre-Alpha, bringing substantial changes to graphics, survival, interfaces, performance and installation.

### Characters and graphics

- Real-time skeletal player animation with original-model geometry and layered clothing and equipment.
- Improved character movement, facing, proportions and weapon poses.
- Sharper character creation previews, faster appearance changes, more hair colors and selectable shoes.
- Expanded wardrobe and equipment rendering, shared skeleton animation, clothing-layer handling and distance-aware movement.
- Improved vehicle graphics, while retaining the vehicle mechanics interface.
- Improved terrain, furniture and building streaming to reduce missing or late-appearing scenery.
- Expanded inventory graphics, representative fallbacks for missing original icons, improved item dragging and corrected texture allocation.

### Interface and survival

- Redesigned touch-screen action menus and context-sensitive nearby interactions.
- Dedicated survival interfaces, improved inventory scrolling and multi-item selection.
- Squats, push-ups, Fitness progression, muscle strain and recovery through rest or sleep.
- Separate nutrition tracking, persistent stomach sickness from unsafe food/water and clean-water wound rinsing.
- Expanded crafting and survival interactions.
- Improved tutorial readability across the 175-mission guided tutorial.
- Major loot distribution overhaul based on Build 41 room and container data: 151,276 of 156,319 identified container records have candidate bindings (96.8%); unsupported rules retain fallback behavior.
- Improved container interaction and accessibility.

### Language, loading and performance

- English and Spanish language options, including 2,282 item names and all 175 tutorial lessons. Some dynamic text remains unverified.
- Automatic loading screen before the original introduction, with rotating survival hints and a GitHub bug-report link.
- Initial scenery and player clothing are prepared before entering gameplay; visible scenery is managed in a rolling texture cache, without reducing sprite resolution or forcing a different zoom.
- Lossless asset compression, reduced duplicate data and a consolidated installation folder.
- Extensive memory management and streaming improvements targeting Old 3DS.

See the [complete Expansion 5.0 changelog](docs/ALPHA1-CHANGELOG.md) for additional details and limitations.

## Game features

| Feature | Description |
| --- | --- |
| World | Full Kentucky map export with streamed terrain and buildings |
| Gameplay | Single-player survival, scavenging, combat and persistent saves |
| Characters | Customizable survivors, clothing, equipment and weapons |
| Vehicles | Driving, storage and vehicle mechanics |
| Survival | Food, water, medical treatment, nutrition, exercise and environmental interactions |
| Crafting | A selection of crafting, construction, farming, fishing and other survival systems |
| Tutorial | Guided 175-mission tutorial |
| Controls | Dual-screen gameplay with physical controls and touch menus |
| Languages | English and Spanish |
| Default day length | 90 minutes of active real time per in-game day |

## Download and installation

### Universal Installer Beta 1.0

Visit the [Releases page](https://github.com/Nookitlicious/Project-Zomboid-3DS/releases) for available installers and their supported platforms. The game version and installer version are separate. Windows installation and upgrading have been tested by the maintainer. Linux and macOS support depends on the availability of verified builds.

The installer is designed to simplify installation, updating and repair:

- Select Project Zomboid from any supported drive or folder.
- Select your SD card or local export destination.
- Verify matching original Build 41 files.
- Install directly to the selected destination.
- Reuse compatible files on updates and repair missing or damaged assets.
- Preserve recognized saves and settings, and retire known obsolete Zomboid folders after verification.
- Use the graphical installer without manual conversion commands.

### Requirements

- A homebrew-enabled Nintendo 3DS or 2DS with FBI installed.
- A legally obtained PC installation of Project Zomboid **Build 41**. Build 42 is not supported.
- An initialized SD card with at least **8 GB of free space** for a fresh installation. Upgrading may require additional temporary space on the destination.
- A computer running an operating system supported by the selected installer.

Steam is the tested original game source. Other legitimate installations may work if they pass file verification.

### First installation

1. Download the installer for your platform from the available release links.
2. Insert the 3DS SD card into your computer.
3. Open the installer and select your original Build 41 game folder.
4. Select the root of your SD card and a separate backup location.
5. Choose **Install** and follow the prompts. Do not remove the SD card while the installer is working.
6. Once installation is verified, safely eject the card and return it to the console.
7. Open FBI and install the Expansion 5.0 Alpha 1 CIA located in the `cias` folder.
8. Launch Project Zomboid from your HOME Menu.

The CIA alone is not a complete installation. Required game data must also be prepared on the SD card.

### Updating or repairing

Back up important saves and custom files before updating. Close the game and insert the existing SD card into your computer. Open the appropriate installer, select **Update** or **Repair**, and follow its instructions. The installer preserves recognized personal data and checks replacement files before retiring known legacy folders. Conflicting actual saves may require manual resolution. After completion, install the new CIA through FBI if instructed.

The canonical game folder is `3ds/zomboid3ds/`. Do not manually delete its required base or world data.

### Installation performance

Maintainer-reported Windows results:

| Operation | Time |
| --- | --- |
| Fresh installation | 2 minutes, 42 seconds |
| Major version upgrade | 18 minutes, 58 seconds |

These measurements are individual test results, not guaranteed installation times. Performance varies with the computer, SD card, existing files and amount of data requiring verification.

## Controls

The in-game Controls guide is the reference for current bindings. Controls can vary with the active menu, equipment and camera mode.

| Control | Action |
| --- | --- |
| Circle Pad | Move |
| A | Interact |
| B | Run / cancel |
| X | Attack |
| L | Aim |
| R | Stomp |
| Y | Nearby contextual actions |
| SELECT | Camera |
| START | Pause / options |
| Touchscreen | Inventory, map, hotbar and survival menus |

Use the tutorial to learn the controls and survival systems.

## Hardware and performance

Old Nintendo 3DS is the primary development and performance target. The project also targets other models in the Nintendo 3DS family. The goal is stable, playable performance on original hardware; frame rates and loading times vary by location, equipment, population and console model.

Alpha 1 has been tested on the maintainer's hardware. Not every region, item, animation combination or console configuration has been exhaustively tested.

## Known limitations

- Alpha software: bugs, graphical issues and incomplete mechanics may occur.
- Single-player only; multiplayer, animals and basements are not included.
- Not every original Build 41 item, recipe, animation, interaction or sprite is fully implemented.
- Some loot rules and container locations remain approximate or unverified.
- Some dynamic Spanish text may still require translation.
- Full PC mod compatibility is not supported.
- Back up saves before installing a major update.

## Community and support

Join the [Project Zomboid 3DS Discord](https://discord.gg/GjMYQ8hm4j) for announcements, help, feedback and discussion.

For reproducible bugs, use [GitHub Issues](https://github.com/Nookitlicious/Project-Zomboid-3DS/issues). Include your console model, game and installer version, steps to reproduce, and relevant error messages or screenshots. Do not upload personal saves, commercial game files, credentials or identifying file paths.

## Development

See [Building and local setup](docs/BUILDING.md) and [Contributing](CONTRIBUTING.md). Historical build instructions do not necessarily reproduce the latest Alpha CIA. Native development uses devkitPro, devkitARM, libctru, citro2d and citro3d.

## Credits

- **The Indie Stone** — original Project Zomboid game, art, audio and design.
- **Nookitlicious** — project maintainer, design direction, development, asset preparation, compilation, debugging, physical hardware testing and release management.
- **devkitPro, libctru, citro2d, citro3d and tool contributors** — Nintendo 3DS development ecosystem.

### AI-assisted development

This project combines maintainer-directed development with AI-assisted programming using OpenAI language models. AI tools assist with code implementation, debugging, conversion workflows, performance optimization and documentation. Development decisions, compilation and hardware testing are directed by the project maintainer.

## License and original game assets

See [LICENSE.md](LICENSE.md). Project Zomboid and its original assets belong to their respective rights holders. Ownership of the PC game does not independently authorize redistribution of commercial assets. Only appropriately authorized downloads should be distributed. This project is not affiliated with or endorsed by The Indie Stone or Nintendo.

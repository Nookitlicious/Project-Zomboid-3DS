# Project Zomboid — Nintendo 3DS

An unofficial native engine reimplementation of Project Zomboid Build 41 for Nintendo 3DS, maintained by **Nookitlicious**. Focused on Old Nintendo 3DS performance, dual-screen controls, original game assets and single-player survival.

**Current development candidate:** Expansion 3.0b (pre-alpha). **Windows installer:** portable Windows x64 release candidate (not yet published). [Releases](https://github.com/Nookitlicious/Project-Zomboid-3DS/releases) · [Issues](https://github.com/Nookitlicious/Project-Zomboid-3DS/issues) · [Build from source](docs/BUILDING.md).

> A legally obtained PC copy of Project Zomboid Build 41 is required. This is not an official port or a complete Build 41 implementation. The clean SD installation has passed hardware testing; the public portable package is awaiting clean-Windows validation and distribution review. The CIA alone cannot run without converted game data.

## Features

- Full Kentucky world export, chunk streaming and floor-aware exploration; original graphics and audio converted from the player's PC copy.
- Top-screen gameplay and bottom-screen touch dashboard, inventory, health, crafting, map and options.
- Original character and zombie animations; classic and optional custom appearance presets, weapons and equipment graphics. The maintainer's local conversion verified 70,272 frames (4,832 texture pages), including both custom styles.
- Directional combat, shoving, stomping, zombie sight/hearing and configurable population; doors, windows, stairs and fences.
- Randomized persistent container loot, backpacks, item equipment, food, water, medical treatment and a subset of original crafting recipes.
- Simplified farming, fishing, foraging, generators, rain collectors and base construction; 90-minute active real-time default in-game day.
- Original music and effects conversion, guided tutorial and persistent world saves. Vehicles and multiplayer are not included.

## What's new in Expansion 3.0b

- Tall-fence traversal using original climbable fence metadata; ordinary walls remain blocked.
- Cloth scraps and ripped sheets can be used as dressings; cloth remains a crafting material.
- Retains the 3.0a visual-order fix, PC-inspired title menu and optional guided tutorial.
- Retains integrated 3.0 sandbox, perception, loot inference and crafting changes plus 2.8 survival and audio updates.

### Testing status

Expansion 3.0b passed an automatic clean SD installation and all 12 maintainer-reported hardware smoke tests on a second Nintendo 3DS: launch, title menu, audio, character creation, new game, actor graphics, inventory icons, health/moodles, exploration, save/load, tutorial and stability. FPS and free memory were not recorded for that test; this is not exhaustive regression coverage. The target is a stable 30 FPS, not a guaranteed benchmark. Original room types are inferred, not exact commercial-building distributions. Tall fence coverage depends on the local export. Some audio events use fallbacks, many specialized item interactions and recipes remain unsupported, and custom appearance options are presets rather than independent garment editing. No complete PC mod compatibility is claimed.

## Controls guide

Open **Controls** on the main menu or in Options for the in-game guide. Controls depend on the active screen, aim and camera mode.

### Normal gameplay

| Button | Function |
| --- | --- |
| Circle Pad | Move survivor in eight directions |
| B (hold) | Jog |
| D-pad Up | Toggle sneak (when not aiming) |
| D-pad Down | Toggle sprint (when not aiming) |
| D-pad Left / Right | Select hotbar slot (when not aiming) |
| A | Interact with nearby objects, doors, windows and climbable obstacles |
| X | Attack with equipped weapon; shove when unarmed |
| R (hold) | Stomp grounded zombie within reach; repeats when ready |
| L (hold) | Aim; D-pad changes aim direction |
| Y | Toggle context actions; touch Aim for alternate aiming |
| SELECT | Toggle camera pan; Circle Pad/D-pad pan while active |
| START | Open Options/pause; press again to return |
| Touchscreen | Dashboard actions, item selection, hotbar and menus |
| SELECT + Y | Dismiss active guided tutorial |

### World interactions and combat

| Action | Control |
| --- | --- |
| Door or accessible container | A nearby; select loot on touch screen |
| Window | A nearby; use context alternate action for smash/climb as available |
| Fence | A near a valid fence; tall fences require the prepared sidecar and enough stamina |
| Stairs | Walk into the stairs in the appropriate direction |
| Rest, sleep, shout, light | Context/dashboard buttons; movement cancels rest |
| Reload or unload | Inventory/context buttons when a compatible firearm is equipped |
| Zoom, layout and visibility | More / View / Performance touch controls |
| Time speed | Touch clock: pause, 1x, 2x, 4x, 8x; danger can cancel fast-forward |
| Walk To | More > Walk To, choose a nearby visible destination; manual movement cancels |

### Inventory, health and map

| Action | Control |
| --- | --- |
| Inspect or use item | Tap an item, then select the available action |
| Move items | Drag between inventory/container/backpack panels or use transfer controls |
| Equip | Select item, Equip, then choose slot or hotbar |
| Use hotbar item | Tap hotbar slot |
| Treat wound | Health > Treatment, select body part and apply a dressing |
| Remove dressing / disinfect / splint | Relevant Health treatment button with supplies |
| Craft or build | Crafting / More / Project / Garden / Survival panels; choose available action |
| Explore map | Map panel; drag with stylus; use on-screen controls |
| Save, load or exit | START > Options; choose Save, Load, return to title or Quit |

### Menus and character creation

| Button | Function |
| --- | --- |
| D-pad | Navigate menu entries, character choices and trait tabs |
| A | Confirm/continue; start when character is valid |
| B | Back/cancel |
| X | Change selected character option / toggle trait; continue shortcut on title; delete selected world only in Load with confirmation |
| Y | Randomize appearance; clear selected traits on traits screen |
| L / R | Rotate character preview |
| Touchscreen | Select menu options, name edit, appearance and trait controls |

Select **Tutorial** on the title screen to learn movement, interactions, looting, combat, health and crafting while playing a new survivor. Requires an empty world slot. The guide is optional and is not the original PC tutorial scenario.

## Installation on Nintendo 3DS

Requirements: a homebrew-enabled Nintendo 3DS, SD card, and your own Build 41 PC copy. Use FBI for CIA or Homebrew Launcher for 3DSX. **The automatic fresh-install workflow has passed testing with the private installer. The public Windows package is not yet available.** Do not download a CIA expecting it to include original game data.

### Windows installer instructions (for the upcoming public pre-alpha)

1. Obtain a legitimate matching Project Zomboid Build 41 installation (Build 42 is unsupported).
2. On Windows x64, extract the complete installer ZIP from Releases when it becomes available.
3. Insert an initialized, homebrew-enabled 3DS SD card and open `Install Project Zomboid 3DS.cmd`.
4. Select the PC game folder and SD drive, then click Install. Do not disconnect the SD card during conversion or copying.
5. Safely eject the SD card, insert it in the console and install the CIA from `cias` using FBI.
6. Launch from the HOME Menu.

**Installation time:** allow approximately 25 minutes or longer for the initial conversion and copy, depending on hardware. This is an estimate, not a measured fresh portable installation. The private installer took 7 minutes 9 seconds with cached assets and copied approximately 5.02 GiB. Allow at least 20 GiB free PC workspace and 8 GiB free SD storage as practical minimums. Keep the PC conversion cache for compatible future updates. The current installer refuses to overwrite existing Zomboid folders; back up saves before upgrades.

**Pre-alpha limitations:** single-player only; no vehicles; 51 unresolved map sprite names and 14 missing audio roles in the tested conversion; many PC mechanics and recipes remain incomplete. A portable ZIP with a double-click launcher has been built, but has not yet passed a full clean-Windows test. Do not treat the private CIA as a standalone player download.

For current developer builds, see [Building and local setup](docs/BUILDING.md).

```text
sd:/
├── 3ds/
│   ├── zomboid3ds261/           # locally prepared original art/audio and World261
│   └── zomboid3ds-dev10-gameplay/ # World12, actor atlases, icons, saves and 3DSX
└── cias/
    └── Project-Zomboid-Dev12.0-Expansion3.0b.cia
```

## Build from source (CIA and 3DSX)

The native target uses `Makefile.dev10`, devkitARM/libctru, citro2d/citro3d, zlib and the 3DS packaging tools. The current source requires locally generated Build 41 metadata and locally supplied packaging art. These are intentionally excluded. See [the developer guide](docs/BUILDING.md) for commands and outstanding converter dependencies. Host regression tests use synthetic fixtures; never use those in a playable release.

## Reporting bugs and contributing

Use the issue tracker and pull requests. Include console model, version, CIA/3DSX, exact steps, FPS/free memory if relevant, and logs or screenshots you have reviewed. Do not upload commercial game files, generated game assets, personal saves or identifying paths. Keep gameplay changes scoped, preserve stable item IDs and save compatibility, and test on physical hardware when possible. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Credits and AI-assisted development

- The Indie Stone — original Project Zomboid game, art, audio and design.
- Nookitlicious — project maintainer, design direction, development decisions, build compilation, asset conversion, physical hardware testing, bug reproduction and release management.
- devkitPro, libctru, citro2d, citro3d and tool contributors — Nintendo 3DS development ecosystem.

### AI-Assisted Development

This project was developed through a combination of maintainer-directed development and AI-assisted programming using OpenAI language models. The project maintainer actively contributed to feature design, interface adjustments, gameplay direction, debugging, compilation, local asset conversion and extensive testing on physical Old Nintendo 3DS hardware. AI tools were used to assist with source code implementation, troubleshooting, asset conversion workflows, performance optimization and development documentation.

This is a separate native reimplementation, not a fork of Fallout 2 Community Edition or the original Project Zomboid engine. It is not endorsed by The Indie Stone or Nintendo.

## License and original game assets

The source repository is public while source provenance and license terms are reviewed; the playable release remains unpublished. See [LICENSE.md](LICENSE.md). Original Project Zomboid assets, branding owned by third parties, and locally generated game data are not included. An explicit source license and redistribution audit are required before the public release.

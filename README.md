# Project Zomboid — Nintendo 3DS

An unofficial native engine reimplementation of Project Zomboid Build 41 for Nintendo 3DS, maintained by **Nookitlicious**. Focused on Old Nintendo 3DS performance, dual-screen controls, original game assets and single-player survival.

**Current public game:** [Expansion 3.0c (pre-alpha)](https://github.com/Nookitlicious/Project-Zomboid-3DS/releases/tag/v3.0c-prealpha), maintainer hardware-tested. **Windows installer:** [Universal Installer & Updater v1.0 Beta](https://github.com/Nookitlicious/Project-Zomboid-3DS/releases/tag/installer-v1.0-beta), independently versioned and experimental. [Releases](https://github.com/Nookitlicious/Project-Zomboid-3DS/releases) · [Issues](https://github.com/Nookitlicious/Project-Zomboid-3DS/issues) · [Build from source](docs/BUILDING.md).

> A legally obtained PC copy of Project Zomboid Build 41 is required. This is not an official port or a complete Build 41 implementation. A private clean SD installation has passed hardware testing. The published portable installer beta still awaits independent Windows validation and completion of distribution review. The CIA alone cannot run without converted game data.

## Community & Support

**[Join the Project Zomboid 3DS Discord](https://discord.gg/GjMYQ8hm4j)** — our community for development announcements, installation and gameplay help, bug reports, feature suggestions, hardware testing, screenshots and gameplay discussions.

You can also report reproducible bugs through [GitHub Issues](https://github.com/Nookitlicious/Project-Zomboid-3DS/issues).

## Features

- Full Kentucky world export, chunk streaming and floor-aware exploration; original graphics and audio converted from the player's PC copy.
- Top-screen gameplay and bottom-screen touch dashboard, inventory, health, crafting, map and options.
- Original character and zombie animations; classic and optional custom appearance presets, weapons and equipment graphics. The maintainer's local conversion verified 70,272 frames (4,832 texture pages), including both custom styles.
- Directional combat, shoving, stomping, zombie sight/hearing and configurable population; doors, windows, stairs and fences.
- Randomized persistent container loot, backpacks, item equipment, food, water, medical treatment and a subset of original crafting recipes.
- Simplified farming, fishing, foraging, generators, rain collectors and base construction; 90-minute active real-time default in-game day.
- Original music and effects conversion, guided tutorial and persistent world saves. Vehicles and multiplayer are not included.

## What's new in Expansion 3.0c

- Improved world streaming and frame pacing, with reused read-only cell handles and fewer redundant simulation lookups.
- Restored original synchronous actor rendering and weapon-holding poses; improved stair links and upper-floor visibility.
- Expanded contextual actions, item sorting, favorites, bulk transfers, food freshness, clothing condition, wound treatment, watches, alarms and survival interactions.
- Retains the existing full Kentucky export, asset registry and compatible saves. No vehicles or multiplayer.

See the [3.0c release notes](https://github.com/Nookitlicious/Project-Zomboid-3DS/releases/tag/v3.0c-prealpha) for feature details and limitations.

## Previous release: Expansion 3.0b

- Tall-fence traversal using original climbable fence metadata; ordinary walls remain blocked.
- Cloth scraps and ripped sheets can be used as dressings; cloth remains a crafting material.
- Retains the 3.0a visual-order fix, PC-inspired title menu and optional guided tutorial.
- Retains integrated 3.0 sandbox, perception, loot inference and crafting changes plus 2.8 survival and audio updates.

### Testing status

The final Expansion 3.0c candidate passed all 8 maintainer-reported Old 3DS checks: existing saves, zombie graphics, weapon poses, exploration, combat, chunk crossing, stairs/fences and stability. Observed gameplay FPS was 30–47, with 6.1 MiB free linear memory. These are session observations, not guaranteed minimums; opening the map may briefly reduce FPS. All-map stair and visibility coverage has not been exhaustively tested. Do not downgrade migrated saves to 3.0b.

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

## Universal Installer & Updater

**Windows x64 — v1.0 Beta (published experimental pre-release).**

[Download Installer & Updater ZIP](https://github.com/Nookitlicious/Project-Zomboid-3DS/releases/download/installer-v1.0-beta/Project-Zomboid-3DS-Installer-Updater-v1.0-beta.zip) · [Installer release notes, checksums and dependency inventory](https://github.com/Nookitlicious/Project-Zomboid-3DS/releases/tag/installer-v1.0-beta) · [Game release](https://github.com/Nookitlicious/Project-Zomboid-3DS/releases/tag/v3.0c-prealpha)

A single reusable PC application for installing, updating and repairing Project Zomboid 3DS. It is versioned separately from the game: keep the installer and reuse it for future compatible releases instead of downloading a new installer each time. It checks published game compatibility manifests and verifies CIA downloads. This generation requires a published compatible 3.0c or later release; it does not install 3.0b. Incompatible data formats may require a new installer or migration.

| Action | What it does |
| --- | --- |
| Install Game | Converts assets from your own matching Build 41 PC copy and prepares a fresh 3DS SD card. |
| Update Game | Checks GitHub for a compatible release, backs up saves off-card and stages a verified CIA. Existing compatible assets are reused; the first update may need original Build 41 files to prepare stair data. |
| Repair Game | Restores known game assets from a complete matching local PC conversion cache, backing up replaced assets and saves. |
| Check for Updates / Refresh Game Notice | Checks the public release and refreshes the in-game update notice on the SD card. No live updater runs on the console. |

**Requirements:** Windows x64, a homebrew-enabled Nintendo 3DS with FBI, an initialized SD card, your own legally obtained Project Zomboid Build 41 PC installation (Steam is the tested development asset source; GOG is unverified), and internet access to download releases. Build 42 is unsupported. Allow at least 20 GiB free PC workspace and 8 GiB free SD space. Keep the local conversion cache for future updates and repairs.

### First installation

1. Download the [Installer & Updater ZIP](https://github.com/Nookitlicious/Project-Zomboid-3DS/releases/download/installer-v1.0-beta/Project-Zomboid-3DS-Installer-Updater-v1.0-beta.zip). Extract the complete ZIP to your PC.
2. Insert your 3DS SD card in your PC and double-click `Install Project Zomboid 3DS.cmd`.
3. Select your Build 41 game folder and the root of your 3DS SD card.
4. Select **Install Game**, click **Start Selected Action** and confirm the SD card. Do not remove it while conversion or copying is running.
5. After successful completion, safely eject the card, return it to the 3DS and install the staged CIA from `cias` using FBI.
6. Launch Project Zomboid 3DS from the HOME Menu.

Allow approximately 25 minutes or longer for initial conversion and copying; actual time depends on the PC and SD card. The estimate is not a measured clean-Windows benchmark. The CIA alone is not a complete installation and does not replace the original PC game.

### Updating an existing installation

1. Back up your saves off-card before using this beta. Insert the existing 3DS SD card in your PC.
2. Open the same installer, select your SD card and the matching Build 41 folder if requested.
3. Choose **Update Game** and click **Start Selected Action**. Compatible assets are reused; the tool checks the published manifest and backs up saves before staging.
4. When complete, safely eject the SD card and install the newly staged CIA using FBI. The updater does not automatically install it on the console.

### Repairing or checking for updates

Use **Repair Game** only with a complete matching PC conversion cache. Use **Check for Updates / Refresh Game Notice** to check for a compatible release and refresh the title-screen notice without installing it. Never remove the SD card while an operation is in progress.

**Beta status:** the portable Windows install, update and repair workflows have not yet been independently end-to-end tested. The game and installer have separate testing status. Report problems through [Issues](https://github.com/Nookitlicious/Project-Zomboid-3DS/issues); do not upload commercial game files or personal saves.

For manual developer builds, see [Building and local setup](docs/BUILDING.md).

```text
sd:/
├── 3ds/
│   ├── zomboid3ds261/            # locally prepared original art/audio and World261
│   └── zomboid3ds-dev10-gameplay/ # World12, actor atlases, icons and saves
└── cias/
    └── Project-Zomboid-Dev12.0-Expansion3.0c.cia
```

## Build from source (CIA and 3DSX)

The native target uses `Makefile.dev10`, devkitARM/libctru, citro2d/citro3d, zlib and the 3DS packaging tools. The developer source requires locally generated Build 41 metadata and locally supplied packaging art. The public source snapshot and auto-generated tag archives should not be assumed to reproduce the frozen 3.0c CIA; curated 3.0c source publication and provenance review remain outstanding. These are intentionally excluded. See [the developer guide](docs/BUILDING.md) for commands and outstanding converter dependencies. Host regression tests use synthetic fixtures; never use those in a playable release.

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

The source repository is public while source provenance and license terms are reviewed. See Releases for available downloads. See [LICENSE.md](LICENSE.md). Original Project Zomboid assets, branding owned by third parties, and locally generated game data are not included. Source licensing and redistribution review remain outstanding.

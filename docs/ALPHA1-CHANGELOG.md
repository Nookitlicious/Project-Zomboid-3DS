# Expansion 5.0 — Alpha 1

Expansion 5.0 is the first Alpha milestone after Expansion 4.1b Pre-Alpha. It retains the full Kentucky map, vehicles, guided tutorial and core survival systems while substantially improving the player renderer, survival systems, interface, loading and installation.

## Character and graphics

- New real-time skeletal player rendering based on locally prepared original-model geometry, with layered equipment and improved movement, facing and body proportions.
- Shared animated skeleton for clothing and equipment, male/female character support, clothing-layer visibility and material handling, and more movement, weapon-holding and combat animation routes.
- Distance-aware movement animation and improved direction changes reduce sliding and interrupted poses; full animation coverage is not guaranteed.
- Expanded wardrobe and weapon pose routes; faster equipment changes, appearance randomization and sharper character creator previews.
- Additional hair color choices and selectable shoes.
- Improved character visibility when opening the map, plus animation and equipment continuity fixes.
- Higher-detail vehicle rendering while preserving the mechanics menu.
- Improved furniture and terrain streaming, with a rolling texture cache designed for Old 3DS memory limits. Original sprite pixels are retained in that cache.
- Fixed missing inventory texture allocation and improved drag feedback (including the white square behind dragged items); more item icon mappings and representative fallback artwork. The latest prepared atlas has 2,079 mapped entries and 34 representative dressing fallbacks; kindling and camping tent have custom fallback art when originals are unavailable. Original artwork for every possible item or equipment state is not claimed.

## Interfaces and accessibility

- Redesigned survival action interfaces, larger scrollable panels and inventory selection improvements, including multiple-item selection and clearer item pictures.
- Dedicated menu routes for survival activities rather than crowded general-purpose actions. The presence of a menu does not imply full PC mechanic parity.
- Nearby actions are context-sensitive rather than showing unrelated action categories.
- Improved tutorial text wrapping and readability.
- English/Spanish language option, with 2,282 item names and all 175 tutorial lessons covered by the translation work. The prepared dictionary contains 2,685 entries, including health, moodles, timed actions, fishing, medical, combat, clothing and radio/TV interface strings. Dynamic text and every visual path have not been exhaustively verified.
- Automatic initial loading screen before the original introduction, with survival hints and GitHub bug-report information. Gameplay waits for required starting scenery and the player outfit; no bypass prompt. Background loading is prioritized, and visible scenery uses a rolling packed-texture cache that reuses existing GPU allocations without reducing original sprite resolution or forcing a different zoom.

## Survival and world

- Squats and push-ups, Fitness progression, bounded muscle strain and recovery through rest or sleep.
- Nutrition tracked separately from hunger, with recovery consequences.
- Persistent stomach sickness from unsafe food/water, with hydration-related recovery and severe illness consequences.
- Clean-water wound rinsing reduces contamination, consumes a water use and retains the empty container; it does not cure Knox infection.
- Expanded survival interfaces and contextual interactions. Exact parity with all PC construction, crafting, occupations, recipes and advanced systems is not claimed.
- Major loot planning overhaul using Build 41 distribution metadata. Offline candidate covers 151,276 of 156,319 identified container records (96.8%); 5,043 unresolved records and 7,649 known omitted shared-tile fixtures (outside that denominator) remain limitations. This is not a percentage of full PC gameplay parity. Runtime fallback behavior remains for unsupported bindings.
- Container reachability correction; some locations remain unverified. Internal injury/body overlay items are excluded from new random loot where appropriate.

## Storage and performance

- Lossless asset compression, duplicate removal and consolidation into one canonical game directory.
- Prioritized player clothing and visible scenery, and improved streaming and cache reuse; the rolling scene cache retains visible sprites and reclaims off-screen rectangles as the player moves.
- Existing saves retained through the update; new installation export excludes personal saves, settings, logs and obsolete executables.
- Maintainer's clean export: 17,729 game asset files, 5,659,279,113 bytes, plus CIA. Actual space varies with filesystem allocation and saves.
- No new minimum FPS or startup-time guarantee. Old 3DS is the primary target.

## Universal Installer Beta 1.0

- Any drive and custom folder selection; matching original Build 41 file verification.
- Direct-to-destination installation, no full temporary asset extraction on the PC.
- Incremental update and repair using verified unchanged files.
- Retires known legacy folders (including zomboid3ds261 and zomboid3ds-dev10-gameplay) after verification, preserves recognized saves/settings and backs up personal files. Conflicting settings are resolved with backups; conflicting actual saves stop safely. Required world261 data remains inside the canonical installation.
- English/Spanish interface and simple progress reporting.
- Maintainer Windows clean installation: 2:42; major upgrade: 18:58. Individual timings, not guarantees.
- Linux/macOS build preparation is underway; native packages and independent tests are not yet verified. Direct FTP is pending. Public distribution permission remains unresolved.

## Known limits

Single-player only. No animals or basements. Original sprites for every item, all equipment combinations, every container, exact loot parity, complete dynamic Spanish text and all-world hardware coverage are not guaranteed. Keep backups before upgrading. No public release until the relevant testing and distribution gates pass.

## Release and verification

Game: **Expansion 5.0 Alpha 1**. Installer: **Universal Installer Beta 1.0**. The same game CIA is used on every desktop platform. Install the CIA through FBI after preparing the required SD data; the CIA is not a complete standalone game.

Final CIA: `Project-Zomboid-Expansion5.0-Alpha1.cia` (2,350,016 bytes).

SHA-256: `19641653ed85267841a9847fea087a3cfb41dc481b2714f1d7b18b556bbe7e92`.

The maintainer reported successful gameplay after the rolling scenery fix and successful Windows installation and upgrade. Independent platform tests, exhaustive hardware coverage and release asset authorization remain outstanding. See the [README](../README.md) for installation, controls, credits and support.

# Expansion 5.0 — Alpha 1

Private release notes draft. Comparison baseline: Expansion 4.1b Pre-Alpha, not internal test builds. Features already available in 4.1b (vehicles, full map, tutorial, core survival) are retained rather than advertised as new.

## Character and graphics

- New real-time skeletal player rendering based on locally prepared original-model geometry, with layered equipment and improved movement, facing and body proportions.
- Expanded wardrobe and weapon pose routes; faster equipment changes and sharper character creator previews.
- Additional hair color choices and selectable shoes.
- Improved character visibility when opening the map, plus animation and equipment continuity fixes.
- Higher-detail vehicle rendering while preserving the mechanics menu.
- Improved furniture and terrain streaming, with a rolling texture cache designed for Old 3DS memory limits. Original sprite pixels are retained in that cache.
- Fixed missing inventory texture allocation and improved drag feedback; more item icon mappings and representative fallback artwork.

## Interfaces and accessibility

- Redesigned survival action interfaces, scrollable panels and inventory selection improvements.
- Nearby actions are context-sensitive rather than showing unrelated action categories.
- Improved tutorial text wrapping and readability.
- English/Spanish language option, with 2,282 item names and all 175 tutorial lessons covered by the translation work. Dynamic text and every visual path have not been exhaustively verified.
- Automatic initial loading screen before the original introduction, with survival hints and GitHub bug-report information. Gameplay waits for required starting scenery and the player outfit; no bypass prompt.

## Survival and world

- Exercise actions and Fitness progression, muscle strain and recovery through rest.
- Nutrition tracked separately from hunger, with recovery consequences.
- Persistent stomach sickness from unsafe food/water and clean-water wound rinsing.
- Expanded survival interfaces and contextual interactions. Exact parity with all PC construction, crafting, occupations, recipes and advanced systems is not claimed.
- Major loot planning overhaul using Build 41 distribution metadata. Offline candidate covers 151,276 of 156,319 identified container records (96.8%); 5,043 unresolved records and shared-tile fixtures remain limitations. This is not a percentage of full PC gameplay parity. Runtime fallback behavior remains for unsupported bindings.
- Container reachability correction; some locations remain unverified.

## Storage and performance

- Lossless asset compression, duplicate removal and consolidation into one canonical game directory.
- Prioritized player clothing and visible scenery, and improved streaming and cache reuse.
- Maintainer's clean export: 17,729 game asset files, 5,659,279,113 bytes, plus CIA. Actual space varies with filesystem allocation and saves.
- No new minimum FPS or startup-time guarantee. Old 3DS is the primary target.

## Universal Installer Beta 1.0

- Any drive and custom folder selection; matching original Build 41 file verification.
- Direct-to-destination installation, no full temporary asset extraction on the PC.
- Incremental update and repair using verified unchanged files.
- Retires known legacy folders after verification, preserves recognized saves/settings and backs up personal files. Conflicting actual saves stop safely.
- English/Spanish interface and simple progress reporting.
- Maintainer Windows clean installation: 2:42; major upgrade: 18:58. Individual timings, not guarantees.
- Linux/macOS builds and direct FTP are pending. Public distribution permission remains unresolved.

## Known limits

Single-player only. No animals or basements. Original sprites for every item, all equipment combinations, every container, exact loot parity, complete dynamic Spanish text and all-world hardware coverage are not guaranteed. Keep backups before upgrading. No public release until the relevant testing and distribution gates pass.

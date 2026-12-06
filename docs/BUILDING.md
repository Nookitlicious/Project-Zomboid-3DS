# Building and local setup

## Requirements

Use devkitPro MSYS2 on Windows, devkitARM, libctru, citro2d, citro3d, 3DS zlib, GNU Make, 3dsxtool, makerom, Python 3.11+ and the local prepared game data. Pillow, Blender and vgmstream are used by relevant asset tools. Install missing 3DS packages in devkitPro (`pacman -S --needed 3ds-dev 3ds-zlib`).

## Existing developer setup

The clean repository contains engine source but not proprietary or generated game data. A working exact 3.0b developer checkout is needed for the original installer; its protected source manifest is separate from this curated repository. Use the existing developer checkout for the CIA used in testing, not the host fixture.

For building a modified clean checkout, supply local `source/game_data.h` from the original local conversion, the current locally generated `source/catalog*_generated.h` and registry fingerprint from the matching Build 41 metadata preparation, and the local `branding/icon.smdh` and `branding/banner.bnr` after ensuring rights to use the artwork. Never commit these files. Use the same locally prepared SD asset files as the development checkout. Existing developers can use `py -3 tools/prepare_local_build.py --dev <verified-3.0b-folder> --original <local-0.26.1-source-folder>` from a clean checkout to copy these private inputs without committing them. The helper verifies the developer manifest identity and copied bytes, not the provenance or completeness of the original asset conversion. The binary currently embeds generated item tables; audit before public distribution.

```bash
export PATH="$DEVKITARM/bin:$DEVKITPRO/tools/bin:$PATH"
make -f Makefile.dev10 -B -j4
bash build_cia.sh
```

Outputs: `zomboid3ds-dev10-gameplay.3dsx`, matching `.elf` and `Project-Zomboid-Dev12.0-Expansion3.0b.cia`. `build_cia.sh` checks packaging and launch priority, not copyright or actual hardware behavior. Do not distribute the ELF or proprietary data. The legacy `install11.sh` is retained for reference to the exact original developer pipeline; it expects its full original manifest and prepared local inputs and is not a fresh-install utility.

## Host tests

```bash
bash tests/run30b.sh
```

Host tests build synthetic data in a temporary directory. They do not compile against the native SDK or establish hardware compatibility.

## Asset preparation

Use the exact matching local Build 41 installation. `prepare10.py` converts an already exported World261 to World12; it does not export a clean Steam install. `tools/` contains animation, map, icon, sound and fence converters, `catalog-tool/` contains item, action, crafting and loot converters. The recovered original converter subset is in `tools/original-converter/`. Missing modules: `pzmap.py`, `collision.py`, `import_gameplay.py`, `modern_characters.py`. Do not generate fake map markers or replace real data with synthetic tests.

The Windows GUI preview source is in `installer/`; the full prior preview ZIP is needed for its guarded patches. A standalone installer, license decision, release binary audit, and blank-SD installation test are still required.

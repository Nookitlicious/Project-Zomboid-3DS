"""Reuse prior generated assets; no original full-world export is run."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parent
OLD=ROOT.parent/'zomboid3ds-prealpha026'
if not (OLD/'source/game_data.h').is_file() or not (OLD/'assets/map.txt').is_file():raise SystemExit('Prepared 0.26 assets missing. Keep the original folder beside this one.')
shutil.copytree(OLD/'assets',ROOT/'assets',dirs_exist_ok=True)
for name in ('source/game_data.h','region-origin.txt'):shutil.copy2(OLD/name,ROOT/name)
print('PASS: reused original 0.26 assets. world26 was not copied or changed.')

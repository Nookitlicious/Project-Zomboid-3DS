#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cp -r source tests tools catalog-tool "$tmp/"; cd "$tmp"
cp tests/synthetic_game_data.h source/game_data.h
rm -f source/catalog{109,11,111,112,12}_generated.h source/catalog109_generated.sha256
python tests/fixture12.py
python - <<'PY'
import sys
from pathlib import Path
sys.path.insert(0,'catalog-tool')
from loot11 import extract
p=Path('fixture-game/media/lua/server/Items/ProceduralDistributions.lua');p.write_text(p.read_text()+ '\nProceduralDistributions.list["CrateFishing"] = {items={"Base.MaterialB",4,},}\n')
pools,lists,unmatched=extract(Path('fixture-game'),{'Base.MaterialB':(51,1)}, {'Base.MaterialB':{'properties':{}}})
assert 'CrateFishing' in lists and pools[4]==[(51,4000)]
print('PASS: additional original named distribution list recognized; no arbitrary Lua execution')
PY
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/loot26.c -pthread -lz -lm -o loot26
./loot26

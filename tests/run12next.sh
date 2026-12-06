#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cp -r source tests tools catalog-tool "$tmp/"; cd "$tmp"
cp tests/synthetic_game_data.h source/game_data.h
rm -f source/catalog{109,11,111,112,12}_generated.h source/catalog109_generated.sha256
python tests/fixture12.py
python tests/test_actor_stream12.py
python tests/test_equipment23a.py
python tests/test_render_original12.py
python tests/recipe12next.py
# Update the synthetic fixture with a recipe exercising the new metadata.
python - <<'PY'
from pathlib import Path
p=Path('fixture-game/media/scripts/items.txt');s=p.read_text();i=s.rfind('}');p.write_text(s[:i]+'recipe Alternative { MaterialA/MaterialB=2, keep Tool, Result:ResultA, SkillRequired:Cooking=2, OnGiveXP:Recipe.OnGiveXP.None, }\n'+s[i:])
PY
python catalog-tool/prepare_dev12.py --game fixture-game --sd fixture-sd
for t in stream12 recipe12next; do
 ${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/$t.c -pthread -lz -lm -o "$t"
 ./"$t"
done

#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cp -r source tests tools catalog-tool "$tmp/"; cd "$tmp"
cp tests/synthetic_game_data.h source/game_data.h
rm -f source/catalog109_generated.h source/catalog11_generated.h source/catalog109_generated.sha256
python tests/dev11_fixture.py
python - <<'PY'
import sys,json
from pathlib import Path
from PIL import Image
sys.path.insert(0,'tools')
from prepare_actors1010 import build
Image.new('RGBA',(64,64),(255,0,0,255)).save('frame.png')
Path('frames.json').write_text(json.dumps([dict(actor=0,look=0,state=35,dir=0,frame=i,file='frame.png') for i in range(2)]))
build(Path('frames.json'),Path('actor11d.pzh'),True)
PY
for t in gameplay11e gameplay11d dev11_items menu11c gameplay1015 gameplay1012 gameplay1010b; do
 gcc -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/$t.c -pthread -lz -lm -o "$t"; mkdir -p "run-$t"; cp actor11d.pzh "run-$t/"; (cd "run-$t"; ../"$t"); done

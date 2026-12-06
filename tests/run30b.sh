#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cp -r source tests tools catalog-tool "$tmp/"; cd "$tmp"
cp tests/synthetic_game_data.h source/game_data.h
rm -f source/catalog{109,11,111,112,12,27,28}_generated.h source/catalog109_generated.sha256
python tests/fixture12.py
python tests/item27.py
python tests/survival28.py
python tests/expansion30.py
python tests/diagnostic30a.py
python tests/fences30b.py
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/expansion30a.c -pthread -lz -lm -o expansion30a
./expansion30a
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/expansion30b.c -pthread -lz -lm -o expansion30b
./expansion30b

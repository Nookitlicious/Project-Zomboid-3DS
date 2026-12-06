#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cp -r source tests tools catalog-tool "$tmp/"; cd "$tmp"
cp tests/synthetic_game_data.h source/game_data.h
rm -f source/catalog{109,11,111,112}_generated.h source/catalog109_generated.sha256
python tests/fixture111.py
python catalog-tool/prepare_dev111.py
python catalog-tool/prepare_dev112.py
python catalog-tool/verify_dev111.py
python catalog-tool/prepare_dev112.py --verify
for t in gameplay111 gameplay112 room111r gameplay109b gameplay1010 menu11c; do
 ${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/$t.c -pthread -lz -lm -o "$t"
 mkdir -p "run-$t"; (cd "run-$t"; if [[ $t == gameplay112 ]]; then python ../tests/spawn112_fixture.py; fi; ../"$t")
done
python tests/test_spawns_fix2.py

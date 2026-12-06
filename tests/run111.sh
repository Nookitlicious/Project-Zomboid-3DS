#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cp -r source tests tools catalog-tool "$tmp/"; cd "$tmp"
cp tests/synthetic_game_data.h source/game_data.h
rm -f source/catalog109_generated.h source/catalog11_generated.h source/catalog109_generated.sha256
python tests/dev11_fixture.py
for t in room111 interior11g gameplay11f gameplay11e gameplay1015 gameplay1012 visibility14 walls17 interior1015a menu11c dev11_items; do
 ${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/$t.c -pthread -lz -lm -o "$t"; mkdir -p "run-$t"; (cd "run-$t"; ../"$t"); done
python tests/fixture111.py
python catalog-tool/prepare_dev111.py
python catalog-tool/verify_dev111.py
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/gameplay111.c -pthread -lz -lm -o gameplay111
mkdir run-gameplay111; (cd run-gameplay111; ../gameplay111)

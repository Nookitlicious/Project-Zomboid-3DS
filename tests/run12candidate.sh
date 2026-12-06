#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cp -r source tests tools catalog-tool "$tmp/"; cd "$tmp"
cp tests/synthetic_game_data.h source/game_data.h
rm -f source/catalog{109,11,111,112,12}_generated.h source/catalog109_generated.sha256
python tests/fixture12.py
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/candidate12.c -pthread -lz -lm -o candidate12
mkdir run-candidate; (cd run-candidate; ../candidate12)

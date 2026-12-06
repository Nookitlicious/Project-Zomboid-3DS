#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp -r source tests catalog-tool tools prepare10.py prepare265.py "$tmp/"
rm -f "$tmp/source/catalog109_generated.h" "$tmp/source/catalog109_generated.sha256"
cp "$tmp/tests/synthetic_game_data.h" "$tmp/source/game_data.h"
cd "$tmp"
python tests/test_world10.py
${HOST_CC:-gcc} -std=gnu11 -O0 -Itests/mock tests/gameplay12.c -pthread -lz -lm -o gameplay12
./gameplay12
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/ui13.c -pthread -lz -lm -o ui13
./ui13
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/visibility14.c -pthread -lz -lm -o visibility14
./visibility14
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/legacy15.c -pthread -lz -lm -o legacy15
./legacy15
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/compat16.c -pthread -lz -lm -o compat16
./compat16
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/walls17.c -pthread -lz -lm -o walls17
./walls17
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/wide18.c -pthread -lz -lm -o wide18
./wide18
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/gameplay19.c -pthread -lz -lm -o gameplay19
./gameplay19
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/gameplay109.c -pthread -lz -lm -o gameplay109
./gameplay109
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/gameplay109b.c -pthread -lz -lm -o gameplay109b
./gameplay109b
python tests/test_visuals1010.py
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/gameplay1010b.c -pthread -lz -lm -o gameplay1010b
mkdir -p utility-base-run
cp map1010.pzm actors1010.pzh utility-base-run/
(cd utility-base-run && ../gameplay1010b)
python tests/test_spawns_fix2.py
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/gameplay1011.c -pthread -lz -lm -o gameplay1011
mkdir -p expanded-base-run
(cd expanded-base-run && ../gameplay1011)
python tests/registry_fixture.py
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/gameplay109.c -pthread -lz -lm -o gameplay109_catalog
./gameplay109_catalog

${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/gameplay109b.c -pthread -lz -lm -o gameplay109b_catalog
mkdir -p catalog-test-run
(cd catalog-test-run && ../gameplay109b_catalog)
python tests/test_spawns1010.py
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/gameplay1010.c -pthread -lz -lm -o gameplay1010
./gameplay1010

${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/gameplay1010b.c -pthread -lz -lm -o gameplay1010b_catalog
mkdir -p utility-catalog-run
cp map1010.pzm actors1010.pzh utility-catalog-run/
(cd utility-catalog-run && ../gameplay1010b_catalog)

${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/gameplay1011.c -pthread -lz -lm -o gameplay1011_catalog
mkdir -p expanded-catalog-run
(cd expanded-catalog-run && ../gameplay1011_catalog)

${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/gameplay1012.c -pthread -lz -lm -o gameplay1012_catalog
./gameplay1012_catalog
rm -f source/catalog109_generated.h source/catalog109_generated.sha256
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/gameplay1012.c -pthread -lz -lm -o gameplay1012
./gameplay1012
python tests/test_icons1012.py
python tests/registry_fixture.py
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/gameplay1012_remaining.c -pthread -lz -lm -o gameplay1012_remaining
./gameplay1012_remaining

${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/dashboard1013.c -pthread -lz -lm -o dashboard1013
./dashboard1013
rm -f source/catalog109_generated.h source/catalog109_generated.sha256
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/dashboard1013.c -pthread -lz -lm -o dashboard1013_builtin
./dashboard1013_builtin
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/recovery1014b.c -pthread -lz -lm -o recovery1014b
./recovery1014b
python tests/test_fences1015.py
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/gameplay1015.c -pthread -lz -lm -o gameplay1015
./gameplay1015
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/interior1015a.c -pthread -lz -lm -o interior1015a
./interior1015a
python tests/dev11_fixture.py
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/dev11_items.c -pthread -lz -lm -o dev11_items
./dev11_items
python tests/test_map11b.py
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/visual11b.c -pthread -lz -lm -o visual11b
./visual11b
${HOST_CC:-gcc} -std=gnu11 -O0 -Werror=implicit-function-declaration -Itests/mock tests/menu11c.c -pthread -lz -lm -o menu11c
./menu11c

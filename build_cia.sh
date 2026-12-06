#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export PATH="${DEVKITPRO:-/opt/devkitpro}/tools/bin:${DEVKITARM:-/opt/devkitpro/devkitARM}/bin:$PATH"
for tool in makerom python; do command -v "$tool" >/dev/null || { echo "Missing $tool"; exit 1; }; done
if [[ "${1:-}" == --check-tools ]]; then exit 0; fi
elf=zomboid3ds-dev10-gameplay.elf
name=Project-Zomboid-Dev12.0-Expansion3.0b.cia
work=$(mktemp -d "$PWD/.cia-build.XXXXXX")
trap 'rm -rf -- "$work"' EXIT
makerom -f cia -o "$work/$name" -rsf branding/project-zomboid.rsf -target t -exefslogo -elf "$elf" -icon branding/icon.smdh -banner branding/banner.bnr
python verify_cia_repair.py "$work/$name" --elf "$elf" --icon branding/icon.smdh --banner branding/banner.bnr --strict
python - "$work/$name" <<'PYV'
from pathlib import Path
from verify_cia_repair import align,require
import struct,sys
b=Path(sys.argv[1]).read_bytes();h,_,_,cert,ticket,tmd,_,_=struct.unpack_from('<IHHIIIIQ',b)
co=align(align(align(align(h)+cert)+ticket)+tmd)
require(b[co+0x40f]==0x30 and b[co+0x80f]==0x18,'Incorrect launch priority')
print('PASS: encoded priority 0x30 and access descriptor 0x18')
PYV
mv -f -- "$work/$name" "$name"

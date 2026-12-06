#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
root=${1:-/g}
oldsource=${2:-$HOME/Downloads/zomboid3ds-prealpha0261}
dst="$root/3ds/zomboid3ds-dev10-gameplay"
old="$root/3ds/zomboid3ds261"
[[ -s "$old/world261/complete.json" && -s "$old/player.txt" && -s "$dst/world12/complete.txt" && -s "$dst/world12/full.txt" ]] || { echo 'Missing existing full-world assets; no changes made.'; exit 1; }
read -r tag kind count total < "$dst/world12/full.txt"
[[ "$tag" == PZ12 && "$kind" == FULL && "$count" == "$total" && "$count" =~ ^[1-9][0-9]*$ ]] || { echo 'Invalid FULL marker'; exit 1; }
read -r tag version _ < "$dst/world12/complete.txt"
[[ "$tag" == PZ12 && "$version" == 2 ]] || { echo 'Wrong World12 version'; exit 1; }
sha256sum -c source.sha256
[[ -n ${DEVKITARM:-} && -n ${DEVKITPRO:-} ]] || { echo 'Use devkitPro MSYS2'; exit 1; }
export PATH="$DEVKITARM/bin:$DEVKITPRO/tools/bin:$PATH"
marker=source/catalog109_generated.sha256
sdmarker="$dst/catalog109.sha256"
# Metadata preparation is required; no fallback to an incomplete registry.
python catalog-tool/verify_dev11.py "$dst"
python catalog-tool/verify_dev111.py
python catalog-tool/prepare_dev112.py --verify
python catalog-tool/prepare_items27.py --verify
python catalog-tool/prepare_survival28.py --verify
python catalog-tool/prepare_rooms29.py --verify
python tools/prepare_audio28.py --sd "$root" --verify
python -c 'import json; assert json.load(open("Dev12-metadata-report.json"))["base"].get("loot_parser")==26, "Refresh original loot metadata with prepare_dev12.py"'
[[ -s actors12.pzh ]] || { echo "Missing expanded original actor atlas; convert and pack first."; exit 1; }
python tools/prepare_equipment23a.py --check
[[ -s "$dst/spawns1010.txt" || -s spawns1010.txt ]] || { echo "Missing indoor spawn table; run prepare_spawns_fix2.py"; exit 1; }
[[ -s "$dst/map11b/overview.pzm" ]] || echo "WARNING: Original map not prepared; Map page will report missing artwork."
if [[ -s icons1012.pzi ]]; then
 python -c 'from pathlib import Path; import sys; b=Path("icons1012.pzi").read_bytes(); assert b[:8]==b"PZIC12\0\0" and b[8:40].hex()==Path(sys.argv[1]).read_text().strip()' "$marker"
fi
[[ -s "$oldsource/source/game_data.h" ]] || { echo "Missing original game_data.h: $oldsource/source/game_data.h"; exit 1; }
cp -- "$oldsource/source/game_data.h" source/game_data.h
cmp -- "$oldsource/source/game_data.h" source/game_data.h
bash build_cia.sh --check-tools
local_backup="backup-native-before-dev12.0-expansion3.0b-$(date +%Y%m%d-%H%M%S)-$$"
mkdir -- "$local_backup"
for f in zomboid3ds-dev10-gameplay.elf zomboid3ds-dev10-gameplay.3dsx Project-Zomboid-*.cia build-*.log build-*.sha256; do [[ ! -f "$f" ]] || cp -- "$f" "$local_backup/"; done
if [[ -s actors25.pzh ]]; then
 python tools/prepare_appearance25.py --verify
 elif [[ -e "$dst/actors25.pzh" ]]; then
 echo "Existing SD custom appearance atlas; recover its matching local atlas/report before installation."; exit 1
 else
 echo "Classic appearances retained; custom atlas optional and not yet prepared."
fi
make -f Makefile.dev10 -B -j4 2>&1 | tee build-dev12.0-expansion3.0b.log
bash build_cia.sh 2>&1 | tee build-dev12.0-expansion3.0b-cia.log
exe=zomboid3ds-dev10-gameplay.3dsx
[[ -s "$exe" && $(head -c 4 "$exe") == 3DSX && -s zomboid3ds-dev10-gameplay.elf ]] || { echo 'Native build invalid'; exit 1; }
backup="$dst/backup-before-dev12.0-expansion3.0b-$(date +%Y%m%d-%H%M%S)-$$"
mkdir -- "$backup"
for f in "$dst/$exe" "$dst/view14.txt" "$sdmarker" "$dst/icons1012.pzi" "$dst/actors1010.pzh" "$dst/actors12.pzh" "$dst/actors25.pzh" "$dst/appearance25.preset" "$dst/appearance25.preset.bak" "$root/cias/Project-Zomboid-Dev12.0-Expansion2.8.cia" "$root/cias/Project-Zomboid-Dev12.0-Expansion2.7.cia" "$root/cias/Project-Zomboid-Dev12.0-Expansion2.6.cia" "$root/cias/Project-Zomboid-Dev12.0-Expansion2.5.cia" "$root/cias/Project-Zomboid-Dev12.0-Expansion2.3a.cia" "$root/cias/Project-Zomboid-Dev12.0-Expansion2.3.cia" "$root/cias/Project-Zomboid-Dev12.0-Expansion2.2.cia" "$root/cias/Project-Zomboid-Dev12.0-Expansion2.1b.cia" "$root/cias/Project-Zomboid-Dev12.0-Integrated.cia" "$dst/spawns1010.txt" "$root/cias/Project-Zomboid-Dev12.0-Candidate.cia" "$root/cias/Project-Zomboid-Dev11.2-Items.cia" "$root/cias/Project-Zomboid-Dev11.1a-RoomFix.cia" "$dst/zombie_outfit.t3x" "$root/cias/Project-Zomboid-Dev11.1-Survival.cia" "$root/cias/Project-Zomboid-Dev11.0f-WallFix.cia" "$root/cias/Project-Zomboid-Dev11.0g-Interior.cia" "$root/cias/Project-Zomboid-Dev11.0e-Stability.cia" "$root/cias/Project-Zomboid-Dev11.0d-Gameplay.cia" "$root/cias/Project-Zomboid-Dev11.0c-MenuMap.cia" "$root/cias/Project-Zomboid-Dev11.0b-VisualMap.cia" "$root/cias/Project-Zomboid-Dev11.0a-Integrated.cia" "$root/cias/Project-Zomboid-Dev10.15a-Interior.cia" "$root/cias/Project-Zomboid-Dev10.15-Authentic.cia" "$root/cias/Project-Zomboid-Dev10.14b-UI.cia" "$root/cias/Project-Zomboid-Dev10.14a-UI.cia" "$root/cias/Project-Zomboid-Dev10.14-UI.cia" "$root/cias/Project-Zomboid-Dev10.13-EnhancedUI.cia" "$root/cias/Project-Zomboid-Dev10.12-PriorityFix.cia" "$dst"/survivor12-*.sav "$dst"/survivor12-*.sav.bak; do [[ ! -f "$f" ]] || cp -- "$f" "$backup/"; done
sha256sum "$exe" zomboid3ds-dev10-gameplay.elf > build-dev12.0-expansion3.0b.sha256
cia=Project-Zomboid-Dev12.0-Expansion3.0b.cia
[[ -s "$cia" ]] || { echo 'CIA missing'; exit 1; }
mkdir -p "$root/cias"
[[ ! -f "$root/cias/$cia" ]] || cp -- "$root/cias/$cia" "$backup/"
stage=$(mktemp "$dst/.dev1014.XXXXXX")
ciastage=$(mktemp "$root/cias/.dev1014.XXXXXX")
trap 'rm -f -- "$stage" "$ciastage"' EXIT
cp -- "$exe" "$stage"; cmp -- "$exe" "$stage"
cp -- "$cia" "$ciastage"; cmp -- "$cia" "$ciastage"
sha256sum "$exe" zomboid3ds-dev10-gameplay.elf "$cia" > build-dev12.0-expansion3.0b.sha256
# Write the stable registry marker only after successful native packaging.
# If upgrading from a built-in-only save, the next checkpoint writes v7.
if [[ ! -f "$sdmarker" ]]; then
 cp -- "$marker" "$sdmarker.tmp"; cmp -- "$marker" "$sdmarker.tmp"; mv -f -- "$sdmarker.tmp" "$sdmarker"
fi
if [[ -s icons1012.pzi ]]; then
 cp -- icons1012.pzi "$dst/icons1012.pzi.tmp"; cmp -- icons1012.pzi "$dst/icons1012.pzi.tmp"; mv -f -- "$dst/icons1012.pzi.tmp" "$dst/icons1012.pzi"
fi
if [[ -s spawns1010.txt ]]; then cp -- spawns1010.txt "$dst/spawns1010.txt.tmp"; cmp -- spawns1010.txt "$dst/spawns1010.txt.tmp"; mv -f -- "$dst/spawns1010.txt.tmp" "$dst/spawns1010.txt"; fi
if [[ -s actors12.pzh ]]; then
 cp -- actors12.pzh "$dst/actors12.pzh.tmp"; cmp -- actors12.pzh "$dst/actors12.pzh.tmp"; mv -f -- "$dst/actors12.pzh.tmp" "$dst/actors12.pzh"
fi
if [[ -s actors25.pzh ]]; then cp -- actors25.pzh "$dst/actors25.pzh.tmp"; cmp -- actors25.pzh "$dst/actors25.pzh.tmp"; mv -f -- "$dst/actors25.pzh.tmp" "$dst/actors25.pzh"; fi
mv -f -- "$ciastage" "$root/cias/$cia"
mv -f -- "$stage" "$dst/$exe"
sync
printf 'PASS: Dev12.0 Expansion 3.0b files copied.\nCIA: %s/cias/%s\nBackup: %s\n' "$root" "$cia" "$backup"
echo 'Install CIA via FBI; 3DSX via Homebrew Launcher. Hardware verification pending.'

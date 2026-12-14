#!/usr/bin/env bash
# Maintainer/CI only. No commercial game archive needed or uploaded.
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .native-venv
PY=.native-venv/bin/python
"$PY" -m pip install --no-cache-dir 'pyinstaller>=6.12,<7'
"$PY" -c 'import tkinter, PyInstaller; print(PyInstaller.__version__)'
"$PY" -m unittest -v test_installer test_download test_embedded test_native
case "$(uname -s)" in
 Linux) xvfb-run -a "$PY" -m unittest -v test_ui
  printf 'streamed-v1\n' > embedded-required.txt
  "$PY" -m PyInstaller --noconfirm --clean --onefile --name Alpha1-LinuxLauncher --add-data 'installer-files.jsonl:.' --add-data 'release-report.json:.' --add-data 'game-probes.json:.' --add-data 'embedded-required.txt:.' installer.py
  ;;
 Darwin) printf 'mac-resource-v1\n' > embedded-required.txt
  "$PY" -m PyInstaller --noconfirm --clean --onedir --windowed --name 'Project Zomboid 3DS' --osx-bundle-identifier org.nookitlicious.zomboid3ds.installer --add-data 'installer-files.jsonl:.' --add-data 'release-report.json:.' --add-data 'game-probes.json:.' --add-data 'embedded-required.txt:.' installer.py
  ;;
 *) echo 'Run on the native Linux or macOS build host.' >&2; exit 2;;
esac
rm embedded-required.txt
"$PY" -m pip freeze > dist/Native-Build-Dependencies.txt

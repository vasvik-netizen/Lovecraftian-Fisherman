#!/bin/bash
# Bygger spillet for alle plattformer til build/. Krever Godot 4.6.3 med eksportmaler.
set -e
cd "$(dirname "$0")/.."
rm -rf build; mkdir -p build/linux build/pi build/windows; touch build/.gdignore
python3 tools/teksturer/merk.py   # nye modeller får teksturkoordinater og materiale
godot --headless --import >/dev/null 2>&1
godot --headless --path . res://tools/bake_terrain.tscn 2>&1 | grep terreng
for p in "PC Linux" "Raspberry Pi" "Windows"; do godot --headless --export-release "$p" 2>&1 | grep -E 'ERROR|WARNING' || true; done
python3 tools/grafikkfiks.py build/pi/marbakken.arm64 2; python3 tools/grafikkfiks.py build/linux/marbakken.x86_64 1
cp tools/start_pi.sh build/pi/start.sh; chmod +x build/pi/start.sh build/pi/marbakken.arm64 build/linux/marbakken.x86_64
cp tools/LESMEG.txt build/pi/; cp tools/LESMEG.txt build/linux/; cp tools/LESMEG.txt build/windows/
cp assets/fonts/OFL.txt build/pi/FONTLISENS.txt; cp assets/fonts/OFL.txt build/linux/FONTLISENS.txt; cp assets/fonts/OFL.txt build/windows/FONTLISENS.txt
cd build
tar czf marbakken-pi500.tar.gz pi & tar czf marbakken-linux.tar.gz linux & (cd windows && zip -qr ../marbakken-windows.zip .) & wait
ls -la *.gz *.zip
cd ..; tools/deb.sh; ls -la build/*.deb

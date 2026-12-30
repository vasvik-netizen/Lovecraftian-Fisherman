#!/bin/bash
# Lager tegningene i fangstboka (assets/bok) og bildene av mat (assets/icons/mat_* og råvarer). Krever bpy, numpy og Pillow.
set -e
cd "$(dirname "$0")/.."
D=${1:-/tmp/bok}; mkdir -p "$D/retter"
python3 -c "import sys; sys.path.insert(0, 'tools/blender'); import kit_props, random, zlib; kit_props.OUT = '$D/retter'; import pr_mat
for n, f in pr_mat.JOBS.items(): random.seed(zlib.crc32(n.encode())); pr_mat.sys_name[0] = n; f()"
xvfb-run -a godot --path . --rendering-driver opengl3 --audio-driver Dummy res://tools/bake_book.tscn -- "$D"
python3 tools/bok.py "$D"

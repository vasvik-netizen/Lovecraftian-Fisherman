#!/bin/sh
# Regenerates every sound (deterministic).
cd "$(dirname "$0")" && python3 sfx.py && python3 music.py

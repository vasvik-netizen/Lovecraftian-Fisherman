#!/usr/bin/env python3
"""Retter Godot 4.6.3 for nyere Mesa, blant annet på Raspberry Pi OS.

EGLManager::_gldisplay_create_context() ber om en grafikkonfigurasjon uten å si hvilken type den
gjelder. EGL tolker det som OpenGL ES 1, som nyere Mesa ikke lenger tilbyr, og da får Godot null treff:
«Unable to initialize OpenGL ES video driver». Godot 4.8 er rettet (godotengine/godot#125651).
Her byttes ønsket «minst 1 bit rødt» ut med «må støtte OpenGL ES 3» i den ferdige programfila.
Fjern dette steget når spillet bygges med en Godot-versjon som har rettelsen.
"""
import struct
import sys

RED, GREEN, BLUE, RENDERABLE, ES3 = 0x3024, 0x3023, 0x3022, 0x3040, 0x40
FOR = struct.pack("<4i", RED, 1, BLUE, 1)
ETTER = struct.pack("<4i", RENDERABLE, ES3, BLUE, 1)

fil, ventet = sys.argv[1], int(sys.argv[2])
d = open(fil, "rb").read()
if d.count(FOR) != ventet:
    sys.exit(f"{fil}: fant {d.count(FOR)} steder, ventet {ventet}. Er Godot-versjonen byttet?")
open(fil, "r+b").write(d.replace(FOR, ETTER))
print(f"{fil}: rettet {ventet} steder")

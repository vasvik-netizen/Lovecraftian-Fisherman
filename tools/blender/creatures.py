"""Regenerates every creature/nature GLB. usage: python creatures.py [name ...]"""
import sys, os, random, zlib, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_creatures as kit
JOBS = {}
for m in ('cr_characters', 'cr_monsters', 'cr_nature', 'cr_dypet'):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), m+'.py')): JOBS.update(importlib.import_module(m).JOBS)
for n in sys.argv[1:] or JOBS:
    random.seed(zlib.crc32(n.encode())); JOBS[n]()
kit.report()

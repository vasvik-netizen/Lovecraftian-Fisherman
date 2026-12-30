"""Regenerates the boat, building and prop GLBs. usage: python props.py [name ...]"""
import sys, os, random, zlib, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
JOBS = {}
for m in ('pr_boats', 'pr_buildings', 'pr_small', 'pr_sjo', 'pr_harbors', 'pr_sites', 'pr_stil', 'pr_liv', 'pr_pynt', 'pr_mat', 'pr_rom', 'pr_rikt', 'pr_land'):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), m+'.py')): JOBS.update(importlib.import_module(m).JOBS)
for n in sys.argv[1:] or JOBS:
    random.seed(zlib.crc32(n.encode())); JOBS[n]()

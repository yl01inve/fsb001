#!/usr/bin/env python3
"""Recon of the source 封神榜_伏魔三太子 ROM via Mesen libretro."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from emu import Emu
from PIL import Image

CORE = '/mnt/disk3/work/21434/temp/w/_fcwork/mesen_libretro.so'
ROM = '/mnt/disk3/work/21434/temp/w/fsb001/art/src.nes'
out = '/mnt/disk3/work/21434/temp/w/fsb001/art/recon'
os.makedirs(out, exist_ok=True)

e = Emu(CORE, ROM)
shots = []
marks = [1, 60, 120, 180, 240, 300, 360, 420, 480, 540, 600, 660, 720]
saved = 0
prev = None
for f in range(1, 1300):
    e.run(1)
    if f in marks or (f > 300 and f % 30 == 0 and saved < 40):
        img = e.shot()
        img.save(f'{out}/f{f:04d}.png')
        # fingerprint of non-black pixel count
        import numpy as np
        a = np.asarray(img)
        nz = int(((a[..., 0].astype(int) + a[..., 1] + a[..., 2]) > 30).sum())
        if f in marks:
            print(f'f{f:4d} nonzero={nz}')
        saved += 1
print('done, saved', saved)

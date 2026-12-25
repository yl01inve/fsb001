#!/usr/bin/env python3
"""Walk through the intro and into gameplay, capturing frames."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from emu import Emu
import numpy as np

CORE = '/mnt/disk3/work/21434/temp/w/_fcwork/mesen_libretro.so'
ROM = '/mnt/disk3/work/21434/temp/w/fsb001/art/src.nes'
out = '/mnt/disk3/work/21434/temp/w/fsb001/art/recon'
os.makedirs(out, exist_ok=True)
e = Emu(CORE, ROM)
e.run(300)                       # let the title/intro come up
n = 0
def shot(tag):
    global n
    e.shot().save(f'{out}/{tag}.png'); n += 1
    a = np.asarray(e.shot())
    print(tag, int(((a[...,0].astype(int)+a[...,1]+a[...,2])>30).sum()))

shot('g_title')
# advance the intro: tap A/START many times, capturing periodically
for i in range(14):
    e.tap('START', hold=3, after=20)
    e.tap('A', hold=3, after=20)
    e.run(60)
    shot(f'g{i:02d}')
print('done')

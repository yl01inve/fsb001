#!/usr/bin/env python3
"""Render chr.bin + maps to a preview PNG for eyeballing (not shipped)."""
import sys, os, pathlib
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
chr_ = (ROOT / 'build' / 'chr.bin').read_bytes()
def tile(tid, bank=1):
    base = bank * 4096 + tid * 16
    o = np.zeros((8, 8), np.uint8)
    for p in range(2):
        for y in range(8):
            b = chr_[base + p * 8 + y]
            for x in range(8):
                o[y, x] |= ((b >> (7 - x)) & 1) << p
    return o
# sprite bank 0, bg bank 1
SP = np.array([tile(i,0) for i in range(256)]).reshape(16,16,8,8).transpose(0,2,1,3).reshape(128,128)
BG = np.array([tile(i,1) for i in range(256)]).reshape(16,16,8,8).transpose(0,2,1,3).reshape(128,128)
out = np.vstack([SP, np.full((4, 128), 8, np.uint8), BG]) * 85
Image.fromarray(out.astype(np.uint8)).resize((256 * 2, out.shape[0] * 2), Image.NEAREST).save(ROOT / 'art' / 'chr_preview.png')
print('chr_preview.png written', out.shape)

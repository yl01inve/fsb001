#!/usr/bin/env python3
# Copyright (C) 2026 fsb001 team (deepseek + glm + muse). GPL-3.0-only.
"""Generate CHR-ROM (8KB) + data tables for fsb001
《封神榜 伏魔三太子》NROM demake. All art is original/procedural; the Hanzi
glyphs are rasterised from WenQuanYi Zen Hei (GPL + font exception)."""
import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUILD = ROOT / 'build'; BUILD.mkdir(exist_ok=True)
CJK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'

# ---------------------------------------------------------------- tile banks
class Bank:
    def __init__(s):
        s.tiles = [tuple([0] * 64)]
        s.map = {s.tiles[0]: 0}
    def add(s, t):
        t = tuple(t)
        if t in s.map: return s.map[t]
        i = len(s.tiles); s.tiles.append(t); s.map[t] = i
        return i
    def chr(s):
        assert len(s.tiles) <= 256, 'CHR bank overflow: %d tiles' % len(s.tiles)
        out = bytearray()
        for t in s.tiles + [tuple([0] * 64)] * (256 - len(s.tiles)):
            for plane in (1, 2):
                for y in range(8):
                    out.append(sum((1 if t[y * 8 + x] & plane else 0) << (7 - x) for x in range(8)))
        return bytes(out)

spr = Bank()
bg = Bank()
assert spr.add(tuple([0]*64)) == 0 and bg.add(tuple([0]*64)) == 0
BLANK = 0

def t8(rows):
    m = {'.': 0, '0': 0, '1': 1, '2': 2, '3': 3, ' ': 0}
    return [m[c] for row in rows for c in row]

def add_bg(rows): return bg.add(t8(rows))
def add_sp(rows): return spr.add(t8(rows))
def add_bg_raw(t): return bg.add(t)

# ---------------------------------------------------------------- ascii font (8x8)
GLY = {
 '0':"01110 10011 10101 10101 11001 10001 01110",'1':"00100 01100 00100 00100 00100 00100 01110",
 '2':"01110 10001 00001 00110 01000 10000 11111",'3':"11110 00001 00001 01110 00001 00001 11110",
 '4':"00010 00110 01010 10010 11111 00010 00010",'5':"11111 10000 11110 00001 00001 10001 01110",
 '6':"01110 10000 11110 10001 10001 10001 01110",'7':"11111 00001 00010 00100 01000 01000 01000",
 '8':"01110 10001 10001 01110 10001 10001 01110",'9':"01110 10001 10001 01111 00001 00010 01100",
 ' ': "00000 00000 00000 00000 00000 00000 00000",':':"00000 01100 01100 00000 01100 01100 00000",
 '-':"00000 00000 00000 11111 00000 00000 00000",'!':"00100 00100 00100 00100 00100 00000 00100",
 '?':"01110 10001 00010 00100 00100 00000 00100",'.':"00000 00000 00000 00000 00000 01100 01100",
 '/':"00001 00010 00010 00100 01000 01000 10000",'>':"01000 00100 00010 00001 00010 00100 01000",
 '+':"00000 00100 00100 11111 00100 00100 00000",'%':"10001 00010 00100 00100 01000 10001 00000",
}
ASCII_ORDER = '0123456789 :/>!-'
ASCII_ID = {}
for ch in ASCII_ORDER:
    t = [0] * 64
    for y, row in enumerate(GLY[ch].split()):
        for x, b in enumerate(row):
            if b == '1': t[y * 8 + x + 1] = 3
    ASCII_ID[ch] = add_bg_raw(t)

# ---------------------------------------------------------------- field tiles
# each: name -> (art, palette index, solid)
FT = {
 'grass': (["11111111","12211111","12211111","11122111","11122111","11111122","11111122","11111111"], 0, 0),
 'grass2':(["11111111","11112111","11112111","11111111","11211111","11211111","11111111","11111111"], 0, 0),
 'tree' : (["..1111..",".111111.","11111111","1111111 1","11111111","11111111",".111111.",".1..1..1"], 0, 1),
 'path' : (["22222222","23222222","22222322","22222222","23222232","22222222","22223222","22222222"], 1, 0),
 'sand' : (["22222222","22322222","22222232","23222222","22222322","22222222","32222222","22222222"], 1, 0),
 'rock' : (["11333311","13322331","33222233","32111123","32111123","32222223","13.22.31","11133111"], 2, 1),
 'mountain':(["11111111","11221111","12222111","12222211","11111111","12221111","12222111","11111111"], 2, 1),
 'water': (["22222222","23223223","32222222","22233222","23222232","22222222","22322223","32222222"], 2, 1),
 'shallow':(["23222222","22223222","22222322","23222222","22222322","22232222","22222232","22222222"], 2, 1),
 'wall' : (["33333333","32222223","32222223","33333333","22222222","33223322","33223322","33223322"], 1, 1),
 'roof' : (["33333333","13313131","31313131","13131313","31313131","13131313","31313131","13131313"], 1, 1),
 'door' : (["33333333","30000003","30000003","30011003","30011003","30011003","30000003","33333333"], 1, 1),
 'floor': (["22222222","21111112","21212112","21111112","22222222","21111112","21212112","22222222"], 1, 0),
 'brick': (["11111111","13333331","13131313","13333331","11111111","13131313","13333331","11111111"], 1, 1),
 'well' : (["..1111..",".1.33.1.","13333331","13133131","13333331","1.1111.1",".111111.","11111111"], 2, 1),
 'tree2': (["...11...","..1111..",".111111.","11111111","11121111","11111111",".111111.","..1..1.."], 0, 1),
 'sign' : (["11111111","10000000","10000001","10111001","10000001","10000001","..1.....","..1....."], 1, 1),
 'statue':(["..1111..",".131131.","13111131","13111131","13111131","13111131","13111131","11111111"], 1, 1),
 'pwall': (["33333333","32222223","32222223","33333333","22222222","23322332","23322332","22222222"], 2, 1),
 'pfloor':(["11221122","11221122","22112211","22112211","11221122","11221122","22112211","22112211"], 2, 0),
 'pillar':(["33333333","32222223","32111123","32111123","32111123","32111123","32222223","33333333"], 2, 1),
 'gold': (["11111111","11333311","13322331","13322331","13322331","11333311","11111111","11111111"], 3, 0),
 'spear':(["...11...","...11...","...11...","...11...","...11...","..1111..","..1111..","...11..."], 3, 0),
 'wT'  :(["33333333","........","........","........","........","........","........","........"], 3, 0),
 'wB'  :(["........","........","........","........","........","........","........","33333333"], 3, 0),
 'wL'  :(["3.......","3.......","3.......","3.......","3.......","3.......","3.......","3......."], 3, 0),
 'wR'  :([".......3",".......3",".......3",".......3",".......3",".......3",".......3",".......3"], 3, 0),
 'cloud':(["....22..","..222222","22222222",".222222.","...22...","........","........","........"], 2, 0),
 'star' :(["........","...3....","...3....",".33333..","...3....","...3....","........","........"], 3, 0),
}
T_ORDER = ['grass','grass2','tree','path','sand','rock','mountain','water','shallow',
           'wall','roof','door','floor','brick','well','tree2','sign','statue',
           'pwall','pfloor','pillar','gold','spear','wT','wB','wL','wR','cloud','star']
T_ID = {}
T_SOLID = []
T_PAL = []
for i, nm in enumerate(T_ORDER):
    art, pal, sol = FT[nm]
    T_ID[nm] = add_bg(art)
    T_SOLID.append(sol); T_PAL.append(pal)
# map char -> tile id
MC = {'G':T_ID['grass'],'g':T_ID['grass2'],'T':T_ID['tree'],'P':T_ID['path'],'S':T_ID['sand'],
      'R':T_ID['rock'],'M':T_ID['mountain'],'W':T_ID['water'],'w':T_ID['shallow'],
      '#':T_ID['wall'],'O':T_ID['roof'],'D':T_ID['door'],'F':T_ID['floor'],'B':T_ID['brick'],
      'V':T_ID['well'],'t':T_ID['tree2'],'i':T_ID['sign'],'I':T_ID['statue'],
      'b':T_ID['pwall'],'p':T_ID['pfloor'],'L':T_ID['pillar'],'A':T_ID['gold'],'X':T_ID['spear'],
      '=':T_ID['brick']}

# ---------------------------------------------------------------- sprites
def _pad(rows, w):
    return [r[:w].ljust(w, '.') for r in rows]

def s16(rows):
    rows = _pad(rows, 16)
    assert len(rows) == 16, len(rows)
    out = []
    for ty in range(2):
        for tx in range(2):
            out.append(add_sp([rows[ty*8+y][tx*8:tx*8+8] for y in range(8)]))
    return out

def s24(rows):
    rows = _pad(rows, 24)
    assert len(rows) == 24, len(rows)
    out = []
    for ty in range(3):
        for tx in range(3):
            out.append(add_sp([rows[ty*8+y][tx*8:tx*8+8] for y in range(8)]))
    return out

# Nezha: 1=black hair, 2=skin, 3=red robe
NZ_D0 = ["................",".....111.11.....","....1111111.....","....11222211....",
         "....12222221....","....12122221....","....12222221....",".....122221.....",
         "......1111......","....33333333....","...3333333333...","..23333333333...",
         "..23333333333...","....333..333....","....333..333....","....11....11...."]
NZ_D1 = ["................",".....111.11.....","....1111111.....","....11222211....",
         "....12222221....","....12122221....","....12222221....",".....122221.....",
         "......1111......","....33333333....","...33333333333..","...333333333 2..",
         "....33333333.2..","...3333..333....","..3333....333...","..11.......11..."]
NZ_U0 = ["................",".....111.11.....","....1111111.....","....11111111....",
         "....11111111....","....11111111....","....11111111....",".....111111.....",
         "......1111......","....33333333....","...3333333333...","...3333333333...",
         "..2333333333.2..","....333..333....","....333..333....","....11....11...."]
NZ_U1 = ["................",".....111.11.....","....1111111.....","....11111111....",
         "....11111111....","....11111111....","....11111111....",".....111111.....",
         "......1111......","....33333333....","...3333333333...","..23333333333...",
         "..2333333333 2..","...3333..333....","..3333....333...","..11.......11..."]
NZ_S0 = ["................",".....11.11......","....111111......","....112221......",
         "....1222211.....","....1212211.....","....122221......",".....12221......",
         "......111.......","....3333333.....","...33333333.....","...3333333332...",
         "....333333333...","....3333.333....","....333...33....","....11....11...."]
NZ_S1 = ["................",".....11.11......","....111111......","....112221......",
         "....1222211.....","....1212211.....","....122221......",".....12221......",
         "......111.......","....3333333.....","...33333333.....","..23333333333...",
         "..2333333333....","...33333.333....","..33333...333...","..11.......11..."]
NEZHA = [s16(NZ_D0), s16(NZ_D1), s16(NZ_U0), s16(NZ_U1), s16(NZ_S0), s16(NZ_S1)]
# frames: 0 down0 1 down1 2 up0 3 up1 4 side0 5 side1

# NPC official 李靖 (1=black/dark, 2=skin, 3=robe) ; sage 太乙真人 (3=robe)
OF_D0 = ["................","....11111111....","...1111111111...","...1122222211...",
         "...1222222221...","...1212222121...","...1222222221...","....12222221....",
         "......1111......","....33333333....","...3333333333...","..23333333333...",
         "..23333333332...","....333..333....","....333..333....","....11....11...."]
SG_D0 = ["................",".....11111111...","....1111111111..","....1222222211..",
         "....1222222221..","....1212222121..","....1222222221..",".....12222221...",
         "......13331.....","....333333333...","...33333333333..","...33333333333..",
         "..2333333333332.","....333333333...","....333..3332...","....11....11...."]
NPC = [s16(OF_D0), s16(SG_D0)]     # 0 = official(李靖) 1 = sage(太乙真人)
NPC_FR = 2                          # frames per npc (use 0 and a 1-px bob)

# enemies 16x16 (1=dark,2=body,3=light) recoloured by sprite palette
SH_0 = ["................","..1..........1..","...1........1...","....1......1....",
        "....11111111....","...1222222221...","...1212222211...","...1222222211...",
        "....12222221....","...1122222111...","..1.12222221.1..","..1.12333321.1..",
        ".....133331.....","....1.1331.1....","....1..11..1....","................"]
SH_1 = ["................","..1..........1..","...1........1...","....1......1....",
        "....11111111....","...1222222221...","...1212222211...","...1222222211...",
        "....12222221....","...1122222111...","..1.12222221....","..1.12333321....",
        ".....133331.....","....1.1331......","....1..11.1.....","................"]
CR_0 = ["................","..1..........1..",".111........111.","..111......111..",
        "....11111111....","...1222222221...","...1212222211...","..112222222211..",
        "..1.12222221.1..","..1.12333321.1..","..1.12333321.1..","..1.12222221.1..",
        ".....122221.....","....11.11.11....","....1...11..1...","................"]
CR_1 = ["................","..1..........1..",".111........111.","..111......111..",
        "....11111111....","...1222222221...","...1212222211...","..112222222211..",
        "..1.12222221.1..","..1.12333321.1..","..1.12333321.1..","...1122222211...",
        ".....122221.....","....11.11.......","...1...11..1....","................"]
YK_0 = ["..1........1....",".111......111...","..1..1111..1....","....112211......",
        "....122221......","...12222221.....","...12222221.....","...12333321.....",
        "...12333321.....","....122221......","...11222211.....","..1122222211....",
        "..1.122221.1....","....1.11.1......","...11....11.....","................"]
YK_1 = ["..1........1....",".111......111...","..1..1111..1....","....112211......",
        "....122221......","...12222221.....","...12222221.....","...12333321.....",
        "...12333321.....","....122221......","...11222211.....","..1122222211....",
        "...1.1222.1.....","....1.11.1.1....","...11....11.....","................"]
ENEMY = {'shrimp':[s16(SH_0),s16(SH_1)], 'crab':[s16(CR_0),s16(CR_1)], 'yaksha':[s16(YK_0),s16(YK_1)]}

# boss 敖丙 24x24 (1=dark,2=body,3=light)  dragon-prince
B0 = ["........1111111111.....","......111222222211111..",".....1222333333222221..",
      "....122233333332222221.","....1223333333332222221","....122333333333222221.",
      "....12223333333222221..",".....1222333333222211..","......11222222221111...",
      ".......1122222211......","......112222222211.....",".....11222222222211....",
      "....1122222222222211...","...112222222222222211..","...112222222222222211..",
      "...112333222222333211..","...112333222222333211..","...112333222222333211..",
      "....1122222222222211...","....1122222222222211...","...1122222222222222 1..",
      "...1122..112222..2211..","...11.1...1111...1.11..","........................"]
B1 = ["........1111111111.....","......111222222211111..",".....1222333333222221..",
      "....122233333332222221.","....1223333333332222221","....122333333333222221.",
      "....12223333333222221..",".....1222333333222211..","......11222222221111...",
      ".......1122222211......","......112222222211.....",".....11222222222211....",
      "....1122222222222211...","...112222222222222211..","...112222222222222211..",
      "...112333222222333211..","...112333222222333211..","...112333222222333211..",
      "....1122222222222211...","....1122222222222211...","...112222222222222211..",
      "..1122....1122....2211.","..11.1.....11.....1.11.","........................"]
BOSS = [s24(B0), s24(B1)]
# fx spark 8x8
FX = add_sp(["...3....","..333...",".3.3.3..","33333333",".3.3.3..","..333...","...3....","........"])

# ---------------------------------------------------------------- Hanzi
def hanzi_rows(ch):
    f = ImageFont.truetype(CJK, 16, index=2)
    im = Image.new('L', (16, 16), 0); d = ImageDraw.Draw(im)
    bb = d.textbbox((0, 0), ch, font=f); w = bb[2]-bb[0]; h = bb[3]-bb[1]
    d.text((int((16-w)/2-bb[0]), int((16-h)/2-bb[1])), ch, font=f, fill=255)
    import numpy as np
    a = (np.asarray(im) > 128).astype(int)
    return a

HANZI = {}
def add_hanzi(ch):
    if ch in HANZI: return HANZI[ch]
    a = hanzi_rows(ch)
    ids = []
    for ty in range(2):
        for tx in range(2):
            t = [3 if a[ty*8+y][tx*8+x] else 0 for y in range(8) for x in range(8)]
            ids.append(bg.add(t))
    HANZI[ch] = ids
    return ids

# ---------------------------------------------------------------- maps
def rows_to_ids(rows, W=32, H=24):
    assert len(rows) == H, (len(rows), H)
    out = []
    for r in rows:
        assert len(r) == W, (len(r), r)
        out += [MC[c] for c in r]
    return out

def build_area(fill, edge='='):
    return [[edge] + [fill]*30 + [edge] for _ in range(24)]

def put(row, x, s):
    for i, c in enumerate(s): row[x+i] = c

# ---- Area 0 : 陳塘關 town (brick border, gate at south centre) ----
A0 = build_area('G')
for i in range(24): A0[i][0] = '='; A0[i][31] = '='
A0[0] = list('='*32); A0[23] = list('='*32)
A0[23][14] = 'X'; A0[23][15] = 'X'          # south gate (warp)
for y in (2, 3):                            # two houses
    put(A0[y], 3, 'OOO'); put(A0[y+1], 3, '#D#'); put(A0[y], 21, 'OOO'); put(A0[y+1], 21, '#D#')
path_cols = list(range(11, 21))
for y in range(4, 24):
    for x in path_cols: A0[y][x] = 'P'
put(A0[9], 5, 'V')                           # well (off the path)
for y in range(12, 24):
    for x in range(1, 11): A0[y][x] = 'G'
for y in range(12, 24):
    for x in range(21, 31): A0[y][x] = 'G'
for (x, y) in [(2,6),(6,9),(25,9),(28,6),(4,18),(27,18),(8,14),(24,14)]:
    A0[y][x] = 't'                           # trees
A0 = [''.join(r) for r in A0]

# ---- Area 1 : 東海之濱 coast (grass -> sand -> shallow -> deep water), east warp ----
A1 = build_area('G')
for i in range(24): A1[i][0] = '='; A1[i][31] = '='
A1[0] = list('='*32)
A1[0][14] = 'G'; A1[0][15] = 'G'             # entrance from town
for y in range(6, 9):
    for x in range(1, 31): A1[y][x] = 'S'
for y in range(9, 13):
    for x in range(1, 31): A1[y][x] = 'w'
for y in range(13, 24):
    for x in range(1, 31): A1[y][x] = 'W'
for (x, y) in [(2,16),(3,17),(4,18),(28,16),(27,17),(26,18),(29,10),(2,10)]:
    A1[y][x] = 'R'
for (x, y) in [(3,2),(27,2),(6,4),(24,4),(2,5),(29,5)]:
    A1[y][x] = 't'
A1[7][29] = 'X'; A1[8][29] = 'X'             # east whirlpool (warp, on sand)
A1 = [''.join(r) for r in A1]

# ---- Area 2 : 東海龍宮 dragon palace (stone floor, pillars) ----
A2 = build_area('p', edge='b')
for i in range(24): A2[i][0] = 'b'; A2[i][31] = 'b'
A2[0] = list('b'*32); A2[23] = list('b'*32)
A2[23][1] = 'p'; A2[23][0] = 'p'             # entrance lower-left
for y in (3, 6, 10, 14, 18):
    for x in (5, 11, 20, 26): A2[y][x] = 'L'
put(A2[21], 2, 'AA')                         # ornament
A2 = [''.join(r) for r in A2]

for nm, arr in (('A0', A0), ('A1', A1), ('A2', A2)):
    assert len(arr) == 24, (nm, len(arr))
    for i, r in enumerate(arr):
        assert len(r) == 32, (nm, i, len(r), r)

MAPS = [rows_to_ids(A0), rows_to_ids(A1), rows_to_ids(A2)]

# ---------------------------------------------------------------- objects
# player spawn per area (pixel x,y) ; entering a new area places player here
SPAWN = [(15*8, 12*8), (14*8, 2*8), (2*8, 21*8)]
# warps: (area, cellX, cellY, targetArea, spawnX, spawnY)
WARPS = [(0, 14, 23, 1, 112, 16), (0, 15, 23, 1, 112, 16),
         (1, 29, 7, 2, 16, 168), (1, 29, 8, 2, 16, 168)]
# npc: (area, x, y, kind)  kind 0=李靖 1=太乙真人 ; npc0 at (10,10) npc1 at (17,7)
NPCS = [(0, 9*8, 9*8, 0), (0, 16*8, 6*8, 1)]
# enemies: (area, x, y, typeidx)  0=shrimp 1=crab 2=yaksha
ENEMIES = [(1, 8*8, 4*8, 0), (1, 20*8, 5*8, 0), (1, 14*8, 8*8, 0),
           (2, 16*8, 14*8, 1), (2, 16*8, 5*8, 9)]   # 9 = boss marker

# ---------------------------------------------------------------- text
# tokens: ascii chars as-is; hanzi -> 0x80+idx (assigned on the fly). 0xFF=end, 0x0A=newline
HORDER = []
def enc(s):
    out = []
    for ch in s:
        if ch == '\n': out.append(0x0A); continue
        if ch in ASCII_ID: out.append(ASCII_ID[ch]); continue
        add_hanzi(ch)
        if ch not in HORDER: HORDER.append(ch)
        out.append(0x80 + HORDER.index(ch))
    out.append(0xFF)
    return out

STRINGS = {
 'title1': enc('封神榜'),
 'title2': enc('伏魔三太子'),
 'menu0':  enc('對話'), 'menu1': enc('法術'), 'menu2': enc('調查'), 'menu3': enc('狀態'),
 'npc_lijing': enc('哪吒除妖!'),
 'npc_sage':   enc('乾坤圈'),
 'found':      enc('仙丹'),
 'area0': enc('陳塘關'), 'area1': enc('東海'), 'area2': enc('龍宮'),
 'bat_atk': enc('攻擊'), 'bat_mag': enc('法術'), 'bat_itm': enc('仙丹'), 'bat_run': enc('逃走'),
 'bs_hit':  enc('攻擊'),
 'bs_mag':  enc('乾坤圈'),
 'bs_itm':  enc('仙丹'),
 'bs_win':  enc('勝'),
 'bs_hurt': enc('傷'),
 'bs_lvl':  enc('升'),
 'bs_dead': enc('敗'),
 'bs_run':  enc('逃'),
 'boss_line': enc('吃我一戟'),
 'cleared1': enc('過關'),
 'cleared2': enc('東海'),
 'clear_sub': enc('哪吒除妖'),
 'gameover': enc('敗'),
 'auto':  enc('自動'),
 'lbl_hp': enc('命'), 'lbl_mp': enc('氣'), 'lbl_lv': enc('級'), 'lbl_g': enc('金'),
}
HANZI_NAMES = list(HORDER)

# ---------------------------------------------------------------- CPU waypoints
# per area list of (kind, x, y); kind 0=walk 1=talk 2=warp
CPU = {
 0: [(1, 9*8, 10*8), (1, 16*8, 7*8), (0, 14*8, 23*8)],
 1: [(0, 8*8, 4*8), (0, 20*8, 5*8), (0, 14*8, 8*8), (0, 28*8, 7*8)],
 2: [(0, 16*8, 14*8), (0, 16*8, 5*8)],
}

# ---------------------------------------------------------------- output
(BUILD / 'chr.bin').write_bytes(spr.chr() + bg.chr())
print('sprite tiles %d  bg tiles %d  hanzi %d' % (len(spr.tiles), len(bg.tiles), len(HORDER)))
assert len(bg.tiles) <= 256, 'BG bank %d > 256' % len(bg.tiles)
assert len(spr.tiles) <= 256, 'SPR bank %d > 256' % len(spr.tiles)

asm = ['; generated by tools/art.py -- do not edit', '.segment "RODATA"']
def bytes_(label, data):
    asm.append(label + ':')
    if not data: asm.append('  .byte 0'); return
    for i in range(0, len(data), 16):
        asm.append('  .byte ' + ','.join('$%02X' % (v & 255) for v in data[i:i+16]))

# hanzi -> glyph id mapping strings (for encoder/reference)
bytes_('map0', MAPS[0]); bytes_('map1', MAPS[1]); bytes_('map2', MAPS[2])
# per tile-id tables (256 entries): solid flag and palette (default 3 = text/black)
solid_id = [0] * 256
pal_id = [3] * 256
for i, nm in enumerate(T_ORDER):
    solid_id[T_ID[nm]] = T_SOLID[i]
    pal_id[T_ID[nm]] = T_PAL[i]
bytes_('tile_solid_id', solid_id)
bytes_('tile_pal_id', pal_id)
# spawn
bytes_('spawn_x', [s[0] for s in SPAWN]); bytes_('spawn_y', [s[1] for s in SPAWN])
# warps (10 bytes each): area,cx,cy,tgt,sx,sy, pad
wdata = []
for (a, cx, cy, t, sx, sy) in WARPS: wdata += [a, cx, cy, t, sx, sy]
bytes_('warp_data', wdata)
asm.append('warp_n = %d' % len(WARPS))
# npcs
npcdata = []
for (a, x, y, k) in NPCS: npcdata += [a, x, y, k]
bytes_('npc_data', npcdata); asm.append('npc_n = %d' % len(NPCS))
# enemies
edata = []
for (a, x, y, t) in ENEMIES: edata += [a, x, y, t]
bytes_('enemy_data', edata); asm.append('enemy_n = %d' % len(ENEMIES))
# strings
for k, v in STRINGS.items():
    bytes_('str_' + k, v)
# cpu waypoints: per area: count, then (kind,x,y)
cpu_off = {}
cflat = []
for a in (0, 1, 2):
    cpu_off[a] = len(cflat)
    cflat.append(len(CPU[a]))
    for (k, x, y) in CPU[a]: cflat += [k, x, y]
bytes_('cpu_data', cflat)
asm.append('cpu0 = %d' % cpu_off[0]); asm.append('cpu1 = %d' % cpu_off[1]); asm.append('cpu2 = %d' % cpu_off[2])
# sprite tile id tables
asm.append('nezha_tiles:')
for fr in NEZHA: asm.append('  .byte ' + ','.join(str(t) for t in fr))
asm.append('npc_tiles:')
for fr in NPC: asm.append('  .byte ' + ','.join(str(t) for t in fr))
for nm in ('shrimp', 'crab', 'yaksha'):
    asm.append('en_%s:' % nm)
    for fr in ENEMY[nm]: asm.append('  .byte ' + ','.join(str(t) for t in fr))
asm.append('boss_tiles:')
for fr in BOSS: asm.append('  .byte ' + ','.join(str(t) for t in fr))
asm.append('fx_tile = %d' % FX)
asm.append('BLANK = %d' % BLANK)
for nm, eq in (('grass','T_GRASS'), ('wT','T_WT'), ('wB','T_WB'), ('wL','T_WL'),
               ('wR','T_WR'), ('cloud','T_CLOUD'), ('star','T_STAR'), ('water','T_WATER'),
               ('pfloor','T_PFLOOR'), ('mountain','T_MOUNTAIN')):
    asm.append('%s = %d' % (eq, T_ID[nm]))
# explicit hanzi tile table (4 per glyph: TL,TR,BL,BR), indexed by token-0x80
asm.append('hanzi_tiles:')
for ch in HORDER:
    asm.append('  .byte ' + ','.join(str(t) for t in HANZI[ch]))
asm.append('hanzi_n = %d' % len(HORDER))
# ascii tile ids (index by char for reference)
asm.append('ascii_tiles:')
asm.append('  .byte ' + ','.join(str(ASCII_ID[c]) for c in ASCII_ORDER))
# charmap for ascii inline use
cm = ['.charmap %d, %d' % (ord(c), v) for c, v in ASCII_ID.items()]
(BUILD / 'data.inc').write_text('\n'.join(asm) + '\n')
(BUILD / 'charmap.inc').write_text('\n'.join(cm) + '\n')
print('hanzi set (%d):' % len(HORDER), ''.join(HORDER))

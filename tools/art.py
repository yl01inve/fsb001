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
    def add_new(s, t):
        # append without de-duplication: keeps a run of tiles contiguous (used
        # for 2x2 glyphs so base..base+3 are always the four quadrants).
        t = tuple(t)
        i = len(s.tiles); s.tiles.append(t)
        s.map.setdefault(t, i)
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
 'shallow':(["23222222","22223222","22222322","23222222","22222322","22232222","22222232","22222222"], 2, 0),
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

# Glyphs are stored as monochrome 16x16 bitmaps (32 bytes: 16 rows x 2 bytes)
# and streamed into CHR-RAM at runtime, so the vocabulary is NOT limited to the
# 256 background tiles. GLYPHS is the ordered set of every glyph used.
GLYPHS = []
GLYPH_MONO = {}
def add_hanzi(ch):
    if ch in GLYPH_MONO:
        return GLYPHS.index(ch)
    a = hanzi_rows(ch)
    rows = []
    for y in range(16):
        hi = lo = 0
        for x in range(8):
            if a[y][x]: hi |= 0x80 >> x
            if a[y][x + 8]: lo |= 0x80 >> x
        rows += [hi, lo]
    GLYPH_MONO[ch] = rows
    GLYPHS.append(ch)
    return GLYPHS.index(ch)

# Resident CJK glyphs (always-visible UI text: HUD/menu/battle words) are baked
# as fixed background tiles, so they are never clobbered by the streamed window.
RES_TILE_BASE = len(bg.tiles)
RCJK = []
def res_glyph(ch):
    if ch in RCJK: return RCJK.index(ch)
    a = hanzi_rows(ch)
    for ty in range(2):
        for tx in range(2):
            t = [3 if a[ty*8+y][tx*8+x] else 0 for y in range(8) for x in range(8)]
            bg.add_new(t)
    RCJK.append(ch)
    return len(RCJK) - 1

# ---------------------------------------------------------------- maps
def rows_to_ids(rows, W=32, H=24):
    assert len(rows) == H, (len(rows), H)
    out = []
    for r in rows:
        assert len(r) == W, (len(r), r)
        out += [MC[c] for c in r]
    return out

def grid(fill='G'):
    return [[fill]*32 for _ in range(24)]
def bord(m, c='M'):
    for x in range(32): m[0][x] = c; m[23][x] = c
    for y in range(24): m[y][0] = c; m[y][31] = c
def put(m, y, x, s):
    for i, c in enumerate(s): m[y][x+i] = c
def box(m, x0, y0, x1, y1, c):
    for y in range(y0, y1+1):
        for x in range(x0, x1+1): m[y][x] = c
def house(m, x, y):
    put(m, y, x, 'OOO'); put(m, y+1, x, '#D#')
def gate(m, row, col):                 # open a 2-wide warp gate
    m[row][col] = 'X'; m[row][col+1] = 'X'
def to_ids(m): return [MC[c] for row in m for c in row]
def fin(m, nm):
    for i, r in enumerate(m):
        assert len(r) == 32, (nm, i, len(r))
    return [''.join(r) for r in m]

def mk_town(col=14):
    m = grid('G'); bord(m, '#')
    house(m, 3, 2); house(m, 22, 2); house(m, 3, 16); house(m, 22, 16)
    box(m, col-3, 4, col+6, 22, 'P')
    m[9][6] = 'V'
    for (x, y) in [(2,7),(7,11),(26,11),(29,7),(8,13),(25,13),(4,20),(28,20),(1,1),(30,1)]:
        m[y][x] = 't'
    gate(m, 23, col)
    return m

def mk_field(exit_col=30, exit_row=11):
    m = grid('G'); bord(m, 'M')
    for y in range(8, 16):
        for x in range(1, 31): m[y][x] = 'P'      # road
    for (x, y) in [(3,3),(6,4),(24,4),(28,3),(4,20),(10,20),(22,20),(28,18),(8,6),(22,6)]:
        m[y][x] = 't'
    for (x, y) in [(7,5),(23,5),(9,18),(21,18)]:
        m[y][x] = 'R'
    m[0][14] = 'P'; m[0][15] = 'P'                # north entrance
    m[exit_row][exit_col] = 'X'; m[exit_row+1][exit_col] = 'X'
    return m

def mk_coast():
    m = grid('G'); bord(m, 'M')
    m[0][14] = 'G'; m[0][15] = 'G'
    box(m, 1, 6, 30, 8, 'S')
    box(m, 1, 9, 30, 12, 'w')
    box(m, 1, 13, 30, 22, 'W')
    for (x, y) in [(5,16),(7,18),(26,17),(25,18)]:
        m[y][x] = 'R'
    for (x, y) in [(3,2),(27,2),(6,4),(24,4),(2,4),(29,4)]:
        m[y][x] = 't'
    m[7][29] = 'X'; m[8][29] = 'X'                # east whirlpool
    return m

def mk_river():
    m = grid('G'); bord(m, 'M')
    m[0][14] = 'G'; m[0][15] = 'G'
    box(m, 1, 5, 30, 19, 'W')                     # wide river
    for y in range(10, 14):
        for x in range(1, 31): m[y][x] = 'w'      # wide horizontal ford
    for y in range(5, 20): m[y][14] = 'w'; m[y][15] = 'w'   # vertical crossing
    for (x, y) in [(6,5),(22,5),(6,19),(22,19),(13,2),(17,2),(13,21),(17,21)]:
        if m[y][x] == 'W' or m[y][x] == 'G': m[y][x] = 'R'
    m[11][29] = 'X'; m[12][29] = 'X'              # east across the ford
    return m

def mk_palace():
    m = grid('p'); bord(m, 'b')
    box(m, 1, 20, 3, 22, 'p')                     # entrance (lower-left)
    for (x, y) in [(6,4),(25,4),(6,18),(25,18),(15,4),(16,4)]:
        m[y][x] = 'L'
    put(m, 21, 3, 'AA')
    m[21][1] = 'X'; m[22][1] = 'X'                # west exit
    return m

def mk_mountain():
    m = grid('M'); bord(m, 'M')
    box(m, 13, 1, 18, 22, 'G')                    # a valley path up
    box(m, 6, 4, 12, 7, 'G'); box(m, 19, 10, 25, 13, 'G')
    for (x, y) in [(5,3),(26,3),(5,20),(26,20),(10,15),(21,6)]:
        m[y][x] = 'R'
    m[23][14] = 'G'; m[23][15] = 'G'              # south entrance
    m[0][15] = 'X'; m[0][16] = 'X'                # north exit
    return m

def mk_cave():
    m = grid('R'); bord(m, 'M')                   # rock interior
    box(m, 2, 3, 29, 22, 'R')
    box(m, 4, 6, 27, 20, 'G')                      # open chamber (floor)
    for (x, y) in [(8,9),(9,9),(20,9),(21,9),(8,15),(21,15)]:
        m[y][x] = 'R'
    m[21][14] = 'G'; m[21][15] = 'G'; m[22][14] = 'G'; m[22][15] = 'G'   # south entrance
    m[6][14] = 'X'; m[6][15] = 'X'                # north exit (top of the chamber)
    return m

def mk_city():
    m = grid('P'); bord(m, '#')
    box(m, 1, 1, 30, 22, 'P')
    house(m, 2, 2); house(m, 26, 2); house(m, 2, 17); house(m, 26, 17)
    for y in (5, 11, 17):
        for x in (10, 21): m[y][x] = 'L'
    m[21][14] = 'P'; m[21][15] = 'P'
    m[22][14] = 'X'; m[22][15] = 'X'              # south gate
    return m

A0 = fin(mk_town(14), 'town')
A1 = fin(mk_field(30, 11), 'field')
A2 = fin(mk_coast(), 'coast')
A3 = fin(mk_river(), 'river')
A4 = fin(mk_palace(), 'palace')
A5 = fin(mk_mountain(), 'mountain')
A6 = fin(mk_cave(), 'cave')
A7 = fin(mk_mountain(), 'mountain2')
A8 = fin(mk_cave(), 'cave2')
A9 = fin(mk_field(30, 11), 'field2')
A10 = fin(mk_city(), 'city')

AREAS = [A0, A1, A2, A3, A4, A5, A6, A7, A8, A9, A10]
MAPS = [rows_to_ids(m) for m in AREAS]

def rle(ids):
    # (tile,count) run pairs, terminated by a count-0 pair. Decoded into the
    # nametable shadow at runtime by build_map_nt.
    out = []; i = 0; n = len(ids)
    while i < n:
        v = ids[i]; j = i + 1
        while j < n and ids[j] == v and j - i < 255: j += 1
        out += [v, j - i]; i = j
    out += [0, 0]
    return out

# ---------------------------------------------------------------- objects
# player spawn per area (pixel x,y) ; entering a new area places player here
SPAWN = [(112,152),(112,32),(16,88),(112,32),(232,168),(112,160),(112,144),
         (112,160),(112,144),(112,32),(112,152)]
# warps: (area, cellX, cellY, targetArea, spawnX, spawnY)
WARPS = [
 (0,14,23,1,112,32),(0,15,23,1,112,32),
 (1,14,0,0,112,152),(1,15,0,0,112,152),(1,30,11,2,16,88),(1,30,12,2,16,88),
 (2,29,7,3,112,32),(2,29,8,3,112,32),
 (3,14,0,2,16,88),(3,15,0,2,16,88),(3,29,11,4,232,168),(3,29,12,4,232,168),
 (4,1,21,5,112,160),(4,1,22,5,112,160),
 (5,14,23,4,232,168),(5,15,23,4,232,168),(5,15,0,6,112,144),(5,16,0,6,112,144),
 (6,14,21,5,112,160),(6,15,21,5,112,160),(6,14,6,7,112,160),(6,15,6,7,112,160),
 (7,14,23,6,112,144),(7,15,23,6,112,144),(7,15,0,8,112,144),(7,16,0,8,112,144),
 (8,14,21,7,112,160),(8,15,21,7,112,160),(8,14,6,9,112,32),(8,15,6,9,112,32),
 (9,14,0,8,112,144),(9,15,0,8,112,144),(9,30,11,10,112,152),(9,30,12,10,112,152),
]
# npc: (area, x, y, kind)  0=李靖 1=太乙真人 2=村民
NPCS = [(0,72,72,0),(0,128,48,1),(0,192,80,2),
        (8,128,80,1),
        (10,48,128,2),(10,208,128,2)]
# enemies: (area, x, y, type)  see ENEMYTYPE below
ENEMIES = [
 (1,64,96,0),(1,160,96,0),(1,112,104,0),
 (2,48,32,1),(2,192,32,1),
 (3,64,88,1),(3,176,88,2),(3,112,56,2),
 (4,128,112,3),(4,128,48,7),
 (5,112,96,2),(5,128,144,3),
 (6,112,112,4),(6,128,80,8),
 (7,112,96,4),(7,128,144,5),
 (8,160,40,5),
 (9,64,96,5),(9,176,96,6),(9,112,104,6),
 (10,128,112,6),(10,128,40,9),
]
# enemy types: (sprite key, hp, atk, def, exp, gold) ; sprite 3 = 24x24 boss
ENEMYTYPE = [
 ('shrimp',10,6,2,6,3),      # 0 蝦兵
 ('crab',16,8,3,10,6),       # 1 蟹將
 ('yaksha',24,9,4,16,10),    # 2 夜叉
 ('crab',32,11,5,22,14),     # 3 龜丞相
 ('yaksha',44,12,6,30,20),   # 4 龍兵
 ('crab',58,14,7,40,26),     # 5 石怪
 ('yaksha',74,16,8,55,34),   # 6 狐妖
 ('boss',50,12,5,0,0),       # 7 敖丙
 ('boss',74,14,7,0,0),       # 8 石磯
 ('boss',132,18,10,0,0),     # 9 紂王 (final)
]
ENEMY_SPR = {'shrimp':0,'crab':1,'yaksha':2,'boss':3}

# ---------------------------------------------------------------- text
# Two string kinds:
#  UI  (mode 0): [0x00, tokens..., 0xFF]  -- CJK tokens 0x80+resident_id, ASCII = tile id
#  DLG (mode 1): [0x01, n, gids..., tokens..., 0xFF] -- CJK 0xC0+slot; glyphs streamed
#      into the font window (FONTBASE + slot*4) before drawing.
def enc_ui(s):
    out = [0x00]
    for ch in s:
        if ch == '\n': out.append(0x0A); continue
        if ch in ASCII_ID: out.append(ASCII_ID[ch]); continue
        out.append(0x80 + res_glyph(ch))
    out.append(0xFF)
    return out

# UI text (resident) must be encoded first so the resident tiles + FONTBASE settle.
UI_STRINGS = {
 'menu0': enc_ui('對話'), 'menu1': enc_ui('法術'), 'menu2': enc_ui('調查'), 'menu3': enc_ui('狀態'),
 'bat_atk': enc_ui('攻擊'), 'bat_mag': enc_ui('法術'), 'bat_itm': enc_ui('仙丹'), 'bat_run': enc_ui('逃走'),
 'bs_hit': enc_ui('攻擊'), 'bs_mag': enc_ui('乾坤圈'), 'bs_itm': enc_ui('仙丹'),
 'bs_win': enc_ui('勝'), 'bs_hurt': enc_ui('傷'), 'bs_lvl': enc_ui('升'),
 'bs_dead': enc_ui('敗'), 'bs_run': enc_ui('逃'), 'auto': enc_ui('自動'),
 'lbl_hp': enc_ui('命'), 'lbl_mp': enc_ui('氣'), 'lbl_lv': enc_ui('級'), 'lbl_g': enc_ui('金'),
}
FONTBASE = (len(bg.tiles) + 3) & ~3
assert FONTBASE <= 232, 'resident BG tiles %d too many' % FONTBASE
FONT_SLOTS = (256 - FONTBASE) // 4

def enc_dlg(s):
    slots = []
    toks = []
    for ch in s:
        if ch == '\n': toks.append(0x0A); continue
        if ch in ASCII_ID: toks.append(ASCII_ID[ch]); continue
        gid = add_hanzi(ch)
        if gid not in slots: slots.append(gid)
        assert len(slots) <= FONT_SLOTS, 'dialog needs %d glyphs > %d slots' % (len(slots), FONT_SLOTS)
        toks.append(0xC0 + slots.index(gid))
    toks.append(0xFF)
    return [0x01, len(slots)] + slots + toks

DLG_STRINGS = {
 'title_banner': enc_dlg('封神榜\n\n\n伏魔三太子'),
 'npc_lijing': enc_dlg('哪吒除妖!'),
 'npc_sage':   enc_dlg('哪吒聽令'),
 'npc_villager': enc_dlg('東海有變'),
 'found':      enc_dlg('仙丹'),
  'boss_line': enc_dlg('吃我一戟'),
  'gate':      enc_dlg('妖孽未除'),
 'clear_banner': enc_dlg('過關\n\n\n\n哪吒除妖'),
 'gameover': enc_dlg('敗'),
}
STRINGS = {**UI_STRINGS, **DLG_STRINGS}
HANZI_NAMES = list(GLYPHS)

# ---------------------------------------------------------------- CPU waypoints
# per area list of (kind, x, y); kind 0=walk 1=talk 2=warp
CPU = {
 0:  [(1, 72, 72), (1, 128, 48), (0, 112, 180)],
 1:  [(0, 112, 88), (0, 240, 88)],
 2:  [(0, 16, 88), (0, 232, 56)],
 3:  [(0, 112, 88), (0, 232, 88)],
 4:  [(0, 232, 120), (0, 128, 48), (0, 8, 168)],
 5:  [(0, 120, 4)],
 6:  [(0, 128, 80), (0, 112, 4)],
 7:  [(0, 120, 4)],
 8:  [(1, 128, 88), (0, 112, 4)],
 9:  [(0, 112, 88), (0, 240, 88)],
 10: [(0, 128, 120), (0, 128, 48)],
}

# ---------------------------------------------------------------- output
# chr.bin layout: SPR pattern table (tile 0..255 = $0000) then BG ($1000).
(BUILD / 'chr.bin').write_bytes(spr.chr().ljust(4096, b'\x00') + bg.chr().ljust(4096, b'\x00'))
assert len(spr.tiles) <= 256, 'SPR tiles %d > 256' % len(spr.tiles)
assert len(bg.tiles) <= 256, 'BG tiles %d > 256' % len(bg.tiles)

asm = ['; generated by tools/art.py -- do not edit', '.segment "RODATA"']
def bytes_(label, data):
    asm.append(label + ':')
    if not data: asm.append('  .byte 0'); return
    for i in range(0, len(data), 16):
        asm.append('  .byte ' + ','.join('$%02X' % (v & 255) for v in data[i:i+16]))

# RLE-compressed area maps + the area->map pointer table
for i, m in enumerate(MAPS):
    bytes_('map%d' % i, rle(m))
asm.append('area_n = %d' % len(MAPS))
asm.append('map_lo: .byte ' + ','.join('<map%d' % i for i in range(len(MAPS))))
asm.append('map_hi: .byte ' + ','.join('>map%d' % i for i in range(len(MAPS))))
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
for a in range(len(MAPS)):
    cpu_off[a] = len(cflat)
    cflat.append(len(CPU[a]))
    for (k, x, y) in CPU[a]: cflat += [k, x, y]
bytes_('cpu_data', cflat)
asm.append('cpu_base_lo: .byte ' + ','.join('<cpu_b%d' % a for a in range(len(MAPS))))
asm.append('cpu_base_hi: .byte ' + ','.join('>cpu_b%d' % a for a in range(len(MAPS))))
for a in range(len(MAPS)):
    asm.append('cpu_b%d = %d' % (a, cpu_off[a]))
# enemy type tables
asm.append('et_spr: .byte ' + ','.join(str(ENEMY_SPR[t[0]]) for t in ENEMYTYPE))
for i, nm in enumerate(('hp','atk','def','exp','gold')):
    asm.append('et_%s: .byte ' % nm + ','.join(str(t[1+i]) for t in ENEMYTYPE))
asm.append('et_n = %d' % len(ENEMYTYPE))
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
asm.append('FONTBASE = %d' % FONTBASE)
asm.append('RES_TILE_BASE = %d' % RES_TILE_BASE)
asm.append('font_n = %d' % len(GLYPHS))
# streamed glyph bitmaps: 32 bytes each (16 rows x 2 bytes, MSB = leftmost pixel)
asm.append('font_glyphs:')
for ch in GLYPHS:
    r = GLYPH_MONO[ch]
    for i in range(0, 32, 16):
        asm.append('  .byte ' + ','.join('$%02X' % v for v in r[i:i+16]))
# resident UI glyph chars (token 0x80+i -> tile RES_TILE_BASE + i*4), reference only
asm.append('res_glyphs = %d' % len(RCJK))
# ascii tile ids (index by char for reference)
asm.append('ascii_tiles:')
asm.append('  .byte ' + ','.join(str(ASCII_ID[c]) for c in ASCII_ORDER))
# charmap for ascii inline use
cm = ['.charmap %d, %d' % (ord(c), v) for c, v in ASCII_ID.items()]
(BUILD / 'data.inc').write_text('\n'.join(asm) + '\n')
(BUILD / 'charmap.inc').write_text('\n'.join(cm) + '\n')
print('sprites %d  bg(base) %d  font window %d tiles (%d glyphs)  glyphs %d'
      % (len(spr.tiles), FONTBASE, 256-FONTBASE, FONT_SLOTS, len(GLYPHS)))

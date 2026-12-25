# AGENTS.md

Homebrew NES game (NROM / iNES mapper 0): a top-down, single-screen RPG demake of
the C&E Inc. 1995 NES title 《封神榜 伏魔三太子》. Toolchain: cc65
(`ca65`/`ld65`), Python 3 + Pillow (`tools/art.py`), Node.js (`jsnes`). No linter.

## Build
```
make            # build/chr.bin + data.inc + charmap.inc -> assemble/link -> fsb001.nes -> docs/demo/
make clean      # remove build/ and the ROM
```

## Test (required before committing)
```
make test       # == node tools/test.js  (exits non-zero on failure)
```

## Screenshots (optional)
```
node tools/shots.js          # writes art/shot_*.ppm
```

## Notes
- `src/main.s` includes the generated `charmap.inc`, `chr.bin` and `data.inc`
  from `build/`. Always run `make` (not a bare `ca65`) so the generated files
  exist. `tools/art.py` is the single source of truth for ALL art, the tile/
  palette/solid tables, the maps, the Hanzi whitelist and the CPU route data.
- The whole game lives in one 32K PRG bank. Keep an eye on the `ld65` map; the
  mapper is NROM so there is no bank switching (CHR-RAM is not used; CHR is a
  fixed 8K ROM).
- ZP layout is fixed in `src/nes.cfg`; `nt` (the nametable shadow) is at `$0300`,
  `at` (attributes) at `$0600`. The engine renders by drawing into `nt`/`at`
  and then pushing them to the PPU.
- PPU blitting: `blit_full` pushes the whole `nt`+`at`; `blit_rect` pushes a
  sub-rectangle of `nt` only (rows/cols in `wro`/`wco`, size in `tmp+2`/`tmp+3`).
  BOTH MUST disable rendering (`$2001=0`) and NMI (`$2000=0`) during the writes
  and wait for vblank first, or the PPU scroll corrupts. `blit_rect` does NOT
  touch the attribute table, so callers that change tile palettes (e.g. the
  battle backdrop) must set `at` and use `blit_full`.
- Only blit when something changes. Blitting every frame (as an earlier
  `draw_battle_cursor` did) desyncs the NMI handshake and corrupts the scroll;
  redraw the cursor only on selection change.
- Hanzi glyphs are 16x16 (2x2 tiles = 2 tile-rows tall). Lay out menu/command
  lists on a 2x2 grid or leave a blank row between entries, or they overlap.
- All BG palettes keep colour 0 = `$0F` (black) so the BLANK tile (id 0)
  always renders black; text colour 3 is always white.
- `php`/`hpval`: a variable named `php` collides with the 6502 `PHP`
  instruction in ca65 — player HP is stored in `hpval`/`hpmax`.
- Far branches: use the `bXX :+ / jmp far / :` idiom; `bXX label` out of range
  will not assemble.
- CPU auto-play: `tools/art.py` emits `cpu_data` (waypoints) folded into
  `data.inc`. `cpu_think` walks them, presses A on dialogs/NPCs, and picks
  battle commands. SELECT toggles `cpu` (only while in `ST_FIELD`). The CPU
  must clear level 1: 陳塘關 -> (太乙真人 opens the south gate) -> 東海之濱
  -> 東海龍宮 -> defeat 敖丙.
- jsnes does not render nametable row 0 and clips the leftmost column; keep HUD
  text off row 0 / column 0. The renderer also blanks the screen for one frame
  while blitting a nametable, so captures should settle a few frames (see
  `tools/shots.js`).
```

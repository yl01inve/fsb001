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
  palette/solid tables, the maps, the Hanzi whitelist, the enemy types
  (`ENEMYTYPE`), the 11 areas and the CPU route data.
- The whole game lives in one 32K PRG bank. Keep an eye on the `ld65` map; the
  mapper is NROM so there is no bank switching.
- CHR is **8K CHR-RAM**, uploaded from PRG at boot by `load_chr` (`chr.bin` =
  SPR pattern table then BG pattern table). BG tiles `0..FONTBASE-1` are baked
  (map + ASCII + resident UI Hanzi `RES_TILE_BASE..`); tiles `FONTBASE..255`
  are a **streamed font window**. Dialog/story strings (`enc_dlg`, mode 1) carry
  a glyph list that `upload_font` expands from the mono bitmaps in
  `font_glyphs` into the window (2bpp, both planes = mask) before `print`
  renders the slot tokens. No two streamed strings may be visible at once
  (they share the window) - combine them into one string, or make the text
  resident. UI text (`enc_ui`, mode 0) uses resident glyphs so it survives
  dialogs. `draw_text` consumes a leading mode byte then dispatches.
- `Bank.add` de-duplicates identical tiles; resident 2x2 Hanzi use
  `Bank.add_new` so `base..base+3` are always the four quadrants (the old code
  relied on this and it silently broke when tiles were de-duped).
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
- Maps are stored **RLE**-compressed (`tools/art.py` `rle()`) and expanded at
  runtime by `build_map_nt`; the source-index pointer must advance as a 16-bit
  value (an 8-bit `tmp+6` index silently wraps past a few KB).
- Enemy stats are data-driven: `ENEMYTYPE` emits `et_spr/hp/atk/def/exp/gold`
  into `data.inc`; `battle_setup` and the OAM putters index these (no per-boss
  special cases). Hero tables cover **6 levels**; `level_check` caps at 6.
- CPU auto-play: `tools/art.py` emits a per-area `cpu_data` (waypoints) folded
  into `data.inc`. `cpu_think` walks them, presses A on dialogs/NPCs, and picks
  battle commands; winning a normal battle must NOT advance `cpidx` (the route
  is purely spatial). SELECT toggles `cpu` (only while in `ST_FIELD`). The CPU
  must clear the whole quest: 陳塘關 -> …… -> 朝歌城 -> defeat 紂王 (btype 9)
  -> `enter_clear`. Keep interior gates on the walkable row (e.g. a cave exit on
  the chamber's top row, not the border behind solid rock).
- jsnes does not render nametable row 0 and clips the leftmost column; keep HUD
  text off row 0 / column 0. The renderer also blanks the screen for one frame
  while blitting a nametable, so captures should settle a few frames (see
  `tools/shots.js`).

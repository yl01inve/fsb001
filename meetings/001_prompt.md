You are one of THREE AI agents jointly building a homebrew NES game.
Team: deepseek (lead/controller), glm, muse. Project codename: fsb001.

TASK: Make a "port" (homebrew NROM demake) of the Famicom RPG 《封神榜 伏魔三太子》
(1995, C&E Inc.) — a top-down, Dragon-Quest-style Chinese RPG where you play
哪吒 (Nezha, the Third Prince) who sets out to subdue demons. The ORIGINAL ROM is
mapper 246, 512KB PRG + 512KB CHR, so a literal byte-for-byte port is impossible on
our target hardware; we recreate the GENRE + look + the first chapter faithfully.

HARDWARE CONSTRAINT: NROM / iNES mapper 0 ONLY — 32KB PRG-ROM + 8KB CHR-ROM, no
mapper chip, no extra chips, no expansion audio (2A03 only), no cart RAM. PPU:
2 pattern tables (256 BG tiles + 256 sprite tiles). 2KB console RAM.

DELIVERABLE REQUIREMENTS (from the client, non-negotiable):
- A playable ROM + a browser jsnes demo page.
- Faithful feel: top-down tile RPG, Chinese dialogue boxes, a command menu
  (對話/法術/調查/狀態 style), turn-based battles vs demons, Nezha hero.
- "過第一關" — Level 1 must be COMPLETABLE: a short chapter ending in a boss
  fight that, when won, shows LEVEL CLEARED. Suggested chapter: 陳塘關 town ->
  東海 coast -> dragon-palace, boss = 龍王三太子敖丙 (Ao Bing), which is the
  canonical first deed of Nezha.
- A CPU AUTO-PLAY mode that, by itself, walks the map, talks to the needed NPC,
  fights (and wins) the battles including the boss, and reaches LEVEL CLEARED.
- Only the three AI agents verify it (no human playtest).

Produce a SHORT design spec, MAX 14 bullet lines, concrete and terse. Cover:
(1) screen layout (field vs status bar), (2) controls/menu, (3) hero stats &
progression, (4) enemy/encounter + battle rules, (5) the exact Level-1 flow from
spawn to boss to clear, (6) how the 8KB CHR budget is respected with Chinese text,
(7) two concrete risks. Do not write code.

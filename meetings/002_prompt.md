You are glm or muse, reviewing the FIRST PLAYABLE BUILD of fsb001, a homebrew
NROM (iNES mapper 0, 32K PRG + 8K CHR) demake of the 1995 NES RPG
《封神榜 伏魔三太子》 (top-down Dragon-Quest-style Chinese RPG, hero 哪吒).

deepseek (lead) reports the build is complete and passes its automated tests:
- ROM is a valid mapper-0 NROM, 40976 bytes.
- `make test` PASSES: boots to title; START enters 陳塘關 (area 0) with HP30/MP12/
  Lv1/gold0/2 仙丹; walking + collision work; START opens the 對話/法術/調查/狀態
  menu; an NPC dialog opens and A dismisses it; SELECT toggles the CPU auto-play;
  and the CPU auto-play CLEARS LEVEL 1 (reaches the 過關 screen in ~1000 frames,
  beating 蝦兵/蟹將/夜叉 and the boss 敖丙).
- Attached are 9 screenshots of the running game (256x240 each):
  title, town(陳塘關), coast(東海之濱), dialog, battle, palace(東海龍宮), boss(敖丙),
  clear(過關), menu.

Level-1 flow: 陳塘關 (talk to 太乙真人 to open the south gate) -> 東海之濱
(fight 蝦兵/蟹將/夜叉) -> 東海龍宮 (defeat 敖丙) -> 過關 (LEVEL CLEARED).

Review the screenshots as a game artist / QA. Answer concisely:
1. Does each screen read correctly to you? Point out any screen that is garbled,
   blank, has overlapping/unreadable text, wrong colours, or misplaced elements.
2. Are the Chinese characters legible? Name any that look broken.
3. Is the level-1 flow visually coherent (town -> coast -> palace -> boss -> clear)?
4. List concrete DEFECTS (max 8), each with the screen name.
5. Give a verdict: PASS or FAIL, with one-line justification.

Be terse and specific. If you see no blocking defect, say so.

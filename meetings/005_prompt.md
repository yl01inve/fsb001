You are glm or muse. FINAL frame-by-frame acceptance for fsb001 (homebrew NROM
demake of 《封神榜 伏魔三太子》).

Attached docs/playthrough.png is a contact sheet of the CPU AUTO-PLAY of the
whole level-1 run (one continuous deterministic take), sampled ~every 24 frames,
left-to-right / top-to-bottom, ending with the cell marked CLEAR.

HOW THE GAME WORKS (so the sequence is read correctly):
- This is a single-screen overworld. Enemies STAND ON THE FIELD. Walking into an
  enemy triggers a battle on a Dragon-Quest-style BLACK backdrop (only the enemy
  sprite + white command text 攻擊/法術/仙丹/逃走 are visible); after the battle
  you RETURN to the same field. Therefore the sheet ALTERNATES field frames and
  black battle frames — that is EXPECTED, not out of order.
- Scene colours: 陳塘關 town = green grass + brown path; 東海之濱 coast =
  green/brown top + blue sea; 東海龍宮 palace = BLUE water with white framed
  columns; BATTLES = BLACK. The boss 敖丙 is a 24x24 CYAN dragon-prince; regular
  enemies (蝦兵/蟹將) are 16x16 GREEN.
- In 龍宮 the CPU fights a roaming 蟹將 first (a black battle amid the blue
  palace), then continues to 敖丙. So you will see palace, battle, palace, boss.

Acceptance questions:
1. Is this a continuous, coherent playthrough: town -> NPC dialog -> coast ->
   (coast/battle alternation) -> blue palace -> (palace/battle) -> cyan 敖丙 boss
   -> CLEAR? Any cell that is NOT one of these valid scenes?
2. Is any cell blank/garbled/scroll-broken (i.e. a broken frame), as opposed to a
   valid field/battle/palace frame?
3. Does the run END on the 過關 clear banner?
4. Verdict: PASS or FAIL (do you agree the CPU auto-play clears level 1 and every
   sampled cell is a valid game frame?).

Be terse. If you agree, reply "PASS".

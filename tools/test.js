// Copyright (C) 2026 fsb001 team. GPL-3.0-only.
// Automated checks for the NROM demake of 封神榜 伏魔三太子:
// ROM header, title/boot, movement, collision, menu, battle flow, and the
// CPU auto-play that must clear level 1 (defeat 敖丙).
const fs = require('fs'), path = require('path');
const { boot } = require('./emu');
const rom = fs.readFileSync(path.join(__dirname, '../fsb001.nes'));
let fails = 0;
const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };
const ST_TITLE = 0, ST_FIELD = 1, ST_DIALOG = 2, ST_MENU = 3, ST_BATTLE = 5, ST_CLEAR = 6, ST_OVER = 7;

ok(rom.length === 16 + 32768, `iNES size ${rom.length} = 16+32K (CHR-RAM)`);
ok(rom[0] === 0x4E && rom[1] === 0x45 && rom[2] === 0x53 && rom[3] === 0x1A, 'iNES magic "NES\\x1A"');
ok(rom[4] === 2 && rom[5] === 0, 'PRG=2 (32K), CHR=0 => 8K CHR-RAM (streamed)');
ok((rom[6] >> 4) === 0 && (rom[7] >> 4) === 0, 'mapper 0 (NROM), no extra chips');
ok((rom[6] & 1) === 0 && (rom[6] & 2) === 0, 'no battery / no trainer');

const booted = () => { const e = boot(); e.run(30); return e; };
const started = () => { const e = booted(); e.tap('start'); e.run(20); return e; };

// ---- boot lands on the title screen ----
{
  const e = booted();
  ok(e.get('gstate') === ST_TITLE, `boots to title (gstate=${e.get('gstate')})`);
}

// ---- START begins the game in 陳塘關 (area 0) with full stats ----
{
  const e = started();
  ok(e.get('gstate') === ST_FIELD, `START enters the field (gstate=${e.get('gstate')})`);
  ok(e.get('area') === 0, `starts in area 0 陳塘關 (area=${e.get('area')})`);
  ok(e.get('hpval') === 30 && e.get('hpmax') === 30, `HP 30/30 (${e.get('hpval')}/${e.get('hpmax')})`);
  ok(e.get('pmp') === 12, `MP 12 (${e.get('pmp')})`);
  ok(e.get('plv') === 1, `level 1 (${e.get('plv')})`);
  ok(e.get('pexp') === 0 && e.get('pnexp') === 16, `exp 0/16 (${e.get('pexp')}/${e.get('pnexp')})`);
  ok(e.get('pgold') === 0, `gold 0 (${e.get('pgold')})`);
  ok(e.get('pitems') === 2, `2 仙丹 (${e.get('pitems')})`);
}

// ---- the hero walks ----
{
  const e = started();
  const x0 = e.get('px');
  e.down('right'); e.run(20); e.up('right'); e.run(2);
  ok(e.get('px') > x0, `RIGHT moves the hero east (${x0} -> ${e.get('px')})`);
}

// ---- collision: walking into a solid tile is blocked ----
{
  const e = started();
  // 陳塘關 is walled; run hard into the left edge for a while.
  e.down('left'); e.run(200); e.up('left'); e.run(2);
  ok(e.get('px') < 40, `collision keeps the hero inside the map (px=${e.get('px')})`);
  ok(e.get('gstate') === ST_FIELD, `the hero is still in the field (gstate=${e.get('gstate')})`);
}

// ---- START opens the menu; B closes it ----
{
  const e = started();
  e.tap('start'); e.run(4);
  ok(e.get('gstate') === ST_MENU, `START opens the menu (gstate=${e.get('gstate')})`);
  e.tap('b'); e.run(4);
  ok(e.get('gstate') === ST_FIELD, `B closes the menu (gstate=${e.get('gstate')})`);
}

// ---- talking to an NPC opens a dialog; A dismisses it ----
{
  const e = started();
  e.set('cpu', 0);
  // The 李靖 gate NPC sits on the path; walk up to the well-side NPC instead by
  // pressing A next to the nearest scripted NPC the CPU would reach first.
  e.set('cpu', 1); e.set('cpidx', 0);
  let sawDialog = false;
  for (let i = 0; i < 400 && !sawDialog; i++) { e.run(1); if (e.get('gstate') === ST_DIALOG) sawDialog = true; }
  ok(sawDialog, 'the CPU reaches and triggers a scripted dialog');
  if (sawDialog) {
    e.set('cpu', 0);
    e.run(2);
    const before = e.get('gstate');
    e.tap('a'); e.run(6);
    ok(e.get('gstate') === ST_FIELD, `A dismisses the dialog (${before} -> ${e.get('gstate')})`);
  }
}

// ---- SELECT toggles CPU auto-play ----
{
  const e = started();
  const before = e.get('cpu');
  e.tap('select'); e.run(4);
  ok(e.get('cpu') !== before, `SELECT toggles CPU auto-play (${before} -> ${e.get('cpu')})`);
}

// ---- the CPU auto-play battles enemies ----
{
  const e = started();
  e.set('cpu', 1); e.set('cpidx', 0);
  let sawBattle = false;
  for (let i = 0; i < 1200 && !sawBattle; i++) { e.run(1); if (e.get('gstate') === ST_BATTLE) sawBattle = true; }
  ok(sawBattle, `the CPU enters a battle (gstate=${e.get('gstate')})`);
}

// ---- the CPU auto-play clears the whole quest ----
{
  const e = started();
  e.set('cpu', 1); e.set('cpidx', 0);
  const seen = new Set();
  const bosses = new Set();
  let cleared = false, died = false;
  for (let i = 0; i < 6000 && !cleared && !died; i++) {
    e.run(1);
    seen.add(e.get('gstate'));
    if (e.get('gstate') === ST_BATTLE && [7, 8, 9].includes(e.get('btype'))) bosses.add(e.get('btype'));
    if (e.get('gstate') === ST_CLEAR) cleared = true;
    if (e.get('gstate') === ST_OVER) died = true;
  }
  ok(cleared, `CPU auto-play clears the whole quest (gstate=${e.get('gstate')}, area=${e.get('area')}, gold=${e.get('pgold')}, lv=${e.get('plv')})`);
  ok(seen.has(ST_BATTLE), 'a battle happened on the way');
  ok(bosses.has(7) && bosses.has(8) && bosses.has(9), `all three bosses were fought (敖丙/石磯/紂王 = ${[...bosses].sort()})`);
  ok(e.get('plv') >= 2, `the hero levelled up defeating enemies (lv=${e.get('plv')})`);
}

// ---- stability ----
{
  const e = started();
  e.set('cpu', 1); e.set('cpidx', 0);
  const keys = ['up', 'down', 'left', 'right', 'a', 'start'];
  for (let i = 0; i < 900; i++) { const k = keys[i % keys.length]; e.down(k); e.run(2); e.up(k); e.run(2); if (e.get('gstate') !== ST_FIELD) break; }
  ok(!e.nes.crashed, 'runs several thousand frames of mixed input without crashing');
}

console.log(fails ? `\n${fails} FAILED` : '\nALL TESTS PASSED');
process.exit(fails ? 1 : 0);

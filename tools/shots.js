// Capture clean screenshots of each game state / area.
// The renderer blanks the screen for one frame while blitting the nametable, so
// we freeze CPU auto-play the moment we reach a state, let it settle, then shoot.
const fs = require('fs'), path = require('path');
const { boot } = require('./emu.js');
const OUT = path.join(__dirname, '../art');
const e = boot();
const g = () => e.get('gstate'), a = () => e.get('area');
const shot = (tag) => { e.shot(path.join(OUT, tag + '.ppm')); console.log('shot', tag, 'g' + g(), 'area' + a()); };
function settleShot(tag, n) { for (let i = 0; i < n; i++) e.run(1); shot(tag); }

const AREA = { 0: 'shot_town', 1: 'shot_field', 2: 'shot_coast', 3: 'shot_river',
  4: 'shot_palace', 5: 'shot_mountain', 6: 'shot_cave', 7: 'shot_mountain2',
  8: 'shot_cave2', 9: 'shot_field2', 10: 'shot_city' };

// title
for (let i = 0; i < 40; i++) e.run(1);
shot('shot_title');

// start -> 陳塘關
e.tap('start'); e.run(20);
shot('shot_town');

// hand control to the CPU and snapshot each area + milestone
e.set('cpu', 1); e.set('cpidx', 0);
const seen = {};
const gone = (t) => { if (!seen[t]) { seen[t] = 1; return true; } return false; };
for (let f = 0; f < 6000; f++) {
  e.run(1);
  const gg = g(), aa = a();
  if (gg === 2 && gone('dialog')) { e.set('cpu', 0); settleShot('shot_dialog', 8); e.set('cpu', 1); continue; }
  if (gg === 5 && gone('battle:' + aa + ':' + e.get('btype'))) {
    e.set('cpu', 0); settleShot('shot_battle', 8); e.set('cpu', 1); continue;
  }
  if (gg === 1 && aa <= 10 && !seen['area' + aa]) {
    seen['area' + aa] = 1;
    e.set('cpu', 0); settleShot(AREA[aa], 10); e.set('cpu', 1); continue;
  }
  if (gg === 5 && (e.get('btype') === 7 || e.get('btype') === 8 || e.get('btype') === 9) && gone('boss' + e.get('btype'))) {
    e.set('cpu', 0); settleShot('shot_boss' + e.get('btype'), 8); e.set('cpu', 1); continue;
  }
  if (gg === 6) { e.set('cpu', 0); settleShot('shot_clear', 8); break; }
  if (gg === 7) { console.log('game over at', f); break; }
}

// menu (human)
{
  const m = boot();
  for (let i = 0; i < 40; i++) m.run(1);
  m.tap('start'); m.run(20); m.tap('start'); m.run(4);
  m.shot(path.join(OUT, 'shot_menu.ppm'));
  console.log('shot menu g' + m.get('gstate'));
}
console.log('done. cleared?', g() === 6);

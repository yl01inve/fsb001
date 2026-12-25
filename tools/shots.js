// Capture clean screenshots of each game state.
// The renderer blanks the screen for one frame while blitting the nametable, so
// we freeze CPU auto-play the moment we reach a state, let it settle, then shoot.
const fs = require('fs'), path = require('path');
const { boot } = require('./emu.js');
const OUT = path.join(__dirname, '../art');
const e = boot();
const g = () => e.get('gstate'), a = () => e.get('area');
const shot = (tag) => { e.shot(path.join(OUT, tag + '.ppm')); console.log('shot', tag, 'g' + g(), 'area' + a()); };
const settle = (n) => { e.run(n); shot_current = true; };
let shot_current = false;

function settleShot(tag, n) { for (let i = 0; i < n; i++) e.run(1); shot(tag); }

// title
for (let i = 0; i < 40; i++) e.run(1);
shot('shot_title');

// start -> 陳塘關
e.tap('start'); e.run(20);
shot('shot_town');

// hand control to the CPU and snapshot each milestone
e.set('cpu', 1); e.set('cpidx', 0);
const seen = {};
const gone = (t) => { if (!seen[t]) { seen[t] = 1; return true; } return false; };
for (let f = 0; f < 4000; f++) {
  e.run(1);
  const gg = g(), aa = a();
  if (gg === 2 && gone('dialog')) { e.set('cpu', 0); settleShot('shot_dialog', 8); e.set('cpu', 1); continue; }
  if (gg === 5 && aa === 1 && gone('battle')) { e.set('cpu', 0); settleShot('shot_battle', 8); e.set('cpu', 1); continue; }
  if (gg === 5 && aa === 2 && gg === e.get('gstate') && e.get('btype') === 9 && gone('boss')) { e.set('cpu', 0); settleShot('shot_boss', 8); e.set('cpu', 1); continue; }
  if (gg === 1 && aa === 1 && gone('coast')) { e.set('cpu', 0); settleShot('shot_coast', 8); e.set('cpu', 1); continue; }
  if (gg === 1 && aa === 2 && gone('palace')) { e.set('cpu', 0); settleShot('shot_palace', 8); e.set('cpu', 1); continue; }
  if (gg === 6) { e.set('cpu', 0); settleShot('shot_clear', 8); break; }
  if (gg === 7) { console.log('game over at', f); break; }
}

// menu (human)
{
  const m = require('./emu.js').boot();
  for (let i = 0; i < 40; i++) m.run(1);
  m.tap('start'); m.run(20); m.tap('start'); m.run(4);
  m.shot(path.join(OUT, 'shot_menu.ppm'));
  console.log('shot menu g' + m.get('gstate'));
}
console.log('done. cleared?', g() === 6);

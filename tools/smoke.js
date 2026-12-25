// quick smoke: boot, screenshot title, press start, screenshot field
const { boot } = require('./emu.js');
const e = boot();
function shot(f, n = 20) { e.shotBest(f, n); console.log('wrote', f); }
e.run(60);
shot('art/s_title.ppm');
console.log('gstate after 60:', e.get('gstate'), 'area', e.get('area'));
// press START to begin
e.tap('start'); e.run(60);
console.log('gstate after start:', e.get('gstate'), 'area', e.get('area'), 'hp', e.get('hpval'), 'px', e.get('px'), 'py', e.get('py'));
shot('art/s_field.ppm');
// press SELECT to enable cpu
e.tap('select'); e.run(10);
console.log('cpu:', e.get('cpu'));
e.run(300);
console.log('after 300 cpu frames: gstate', e.get('gstate'), 'area', e.get('area'), 'cpidx', e.get('cpidx'), 'px', e.get('px'), 'py', e.get('py'));
shot('art/s_cpu.ppm');

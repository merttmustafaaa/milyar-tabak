// Ekonomi denge testi: hep en hızlı geri dönen şeyi alan bir oyuncu
import * as E from './game/eco.js';
for (const [lab, scrubOn] of [['aktif', 1], ['az aktif', .25]]) { const s = E.fresh(); let t = 0, log = [], first = {}; const dt = .5;
 while (s.n < E.GOAL && t < 3600 * 40) { const sp = Math.min(1.1, .4 * Math.sqrt(E.mul(s, 'rad') * E.mul(s, 'pow'))) * scrubOn; const inc = (E.rate(s) + sp * E.handPlates(s)) * dt; s.n += inc; s.m += inc * E.value(s); t += dt;
  if (t % 2 == 0) { let best = null; const base = (E.rate(s) + sp * E.handPlates(s)) * E.value(s); const cand = [...E.MACHINES.map(m => [E.cost(s, m), () => { s.own[m.id] = (s.own[m.id] || 0) + 1; }, () => s.own[m.id]--, m.id]), ...E.UPGRADES.filter(u => E.upOpen(s, u)).map(u => [u.cost, () => s.up[u.id] = 1, () => delete s.up[u.id], u.id])];
   for (const [c, f, g, id] of cand) { f(); const sp2 = Math.min(1.1, .4 * Math.sqrt(E.mul(s, 'rad') * E.mul(s, 'pow'))) * scrubOn, gain = (E.rate(s) + sp2 * E.handPlates(s)) * E.value(s) - base; g(); if (gain <= 0) continue; const pay = c / gain + Math.max(0, c - s.m) / base; if (!best || pay < best[0]) best = [pay, c, f, id]; }
   if (best && s.m >= best[1]) { s.m -= best[1]; best[2](); if (!first[best[3]]) first[best[3]] = Math.round(t / 60 * 10) / 10; } } }
 console.log(lab, 'bitiş dk', Math.round(t / 60), 'hız', E.fmt(E.rate(s)), JSON.stringify(s.own)); console.log(E.MACHINES.map(m => m.id + ':' + first[m.id]).join(' '), '|', E.UPGRADES.slice(0, 14).map(m => m.id + ':' + first[m.id]).join(' ')); }

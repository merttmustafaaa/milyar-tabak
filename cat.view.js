// Salonun kedisi: gezer, oturur, uyur, tezgâha çıkar. Dokununca mırlar.
import { Group, Mesh, Vector3 as V3 } from './three.min.js?v=296af882';
import CAT from './cat.js?v=296af882';
const P = Math.PI, HIP = new V3(0, .3, -.24), rnd = (a, b) => a + Math.random() * (b - a), ease = (a, b, k) => a + (b - a) * k;
const SPOTS = [[0, -3.3], [-5, -3.3], [5, -3.3], [-2.6, -3.4], [2.6, -3.4], [-6, -9.9], [6, -9.9], [-2, -9.9], [2.5, -9.9]], XSPOTS = [...SPOTS.slice(0, 5), [0, -8.1], [0, -8.1]], DESK = new V3(-1.52, 1.54, -.7);
export class Cat {
  constructor(geo, mats) {
    const g = this.g = new Group(), n = this.n = {}; for (const k in CAT) { const o = n[k] = new Group(); for (const q in CAT[k].parts) o.add(new Mesh(geo(CAT[k].parts[q]), mats[q])); o.pv = new V3(...CAT[k].pivot); g.add(o); } g.scale.setScalar(1.25); g.position.set(-5, 0, -3.3);
    this.s = 'sit'; this.t = 4; this.a = 0; this.sit = 1; this.nap = 0; this.path = []; this.w = 0; this.love = 0; this.desk = false; this.yil = false; this.hat(0);
  }
  hat(v) { this.v = v; for (const i of [1, 2, 3, 4]) this.n['hat' + i].visible = i == 4 ? this.yil : i == v && (!this.yil || v == 3); } // yılbaşında Noel şapkası; uzayda kaskın tepesinde
  go(x, z) { const p = this.g.position; this.path = Math.abs(p.z - z) > 3 ? [[0, p.z], [0, z], [x, z]] : [[x, z]]; this.s = 'walk'; }
  next(home) { // sıradaki iş; home: oyuncu lavaboda mı
    if (this.desk) { this.s = 'down'; this.t = 0; return; } if (home && Math.random() < .6) { this.go(-1.52, -2.7); this.up = true; return; } const L = this.yil ? XSPOTS : SPOTS, [x, z] = L[Math.random() * L.length | 0]; this.go(x, z);
  }
  pet() { this.love = 2.2; if (this.s == 'nap') { this.s = 'sit'; this.t = 6; } if (this.s == 'walk') { this.s = 'sit'; this.t = 4; this.path = []; this.up = false; } this.t = Math.max(this.t, 3); }
  step(dt, t, home) {
    const g = this.g, p = g.position; this.love = Math.max(0, this.love - dt); let mv = 0;
    if (this.s == 'walk') { const q = this.path[0]; if (!q) { if (this.up) { this.up = false; this.s = 'jump'; this.t = 0; } else { this.s = Math.random() < .3 ? 'nap' : 'sit'; this.t = this.s == 'nap' ? rnd(14, 26) : rnd(5, 11); } } else { const dx = q[0] - p.x, dz = q[1] - p.z, d = Math.hypot(dx, dz); if (d < .06) this.path.shift(); else { mv = 1; const v = Math.min(d, 1.25 * dt); p.x += dx / d * v; p.z += dz / d * v; this.turn(Math.atan2(dx, dz), dt * 7); } } }
    else if (this.s == 'jump' || this.s == 'down') { const up = this.s == 'jump', k = this.t += dt * 1.7, u = Math.min(1, k), e = up ? u : 1 - u; p.set(DESK.x, DESK.y * e + Math.sin(u * P) * .55, ease(-2.7, DESK.z, e)); this.turn(up ? 0 : P, dt * 9); if (k >= 1) { this.desk = up; this.s = 'sit'; this.t = up ? rnd(16, 34) : .5; if (!up) p.y = 0; } }
    else { if (this.desk) this.turn(.35, dt * 5); else if (this.s == 'sit') this.turn(Math.atan2(-p.x * .4, 6), dt * 3); if ((this.t -= dt) < 0) this.next(home); }
    const air = this.s == 'jump' || this.s == 'down', k = Math.min(1, dt * 6); this.sit = ease(this.sit, this.s == 'sit' ? 1 : 0, k); this.nap = ease(this.nap, this.s == 'nap' ? 1 : 0, k); this.w += dt * 11 * mv; this.pose(t, mv, air);
  }
  turn(a, k) { let d = (a - this.a) % (2 * P); if (d > P) d -= 2 * P; if (d < -P) d += 2 * P; this.a += d * Math.min(1, k); this.g.rotation.y = this.a; }
  pose(t, mv, air) {
    const n = this.n, S = this.sit, N = this.nap, r = -.82 * S - (air ? .35 : 0), dy = -.13 * S - .2 * N + (mv ? Math.abs(Math.sin(this.w)) * .02 : 0), br = Math.sin(t * (this.love ? 16 : 1.8)) * (this.love ? .003 : .008), c = Math.cos(r), s = Math.sin(r);
    const at = q => { const y = q.y - HIP.y, z = q.z - HIP.z; return [q.x, HIP.y + dy + y * c - z * s, HIP.z + y * s + z * c]; };
    const b = n.body; b.rotation.x = r; { const [x, y, z] = at(new V3(0, 0, 0)); b.position.set(x, y, z); } b.scale.set(1 + br, 1 + br, 1); 
    for (const k of ['fl', 'fr', 'bl', 'br']) { const o = n[k], f = k[0] == 'f', [x, y, z] = at(o.pv); const w = Math.sin(this.w + (k == 'fl' || k == 'br' ? 0 : P)) * .55 * mv; o.position.set(x, f ? y : ease(y, .24, S), f ? z : z + .1 * S); o.rotation.x = w + (air ? (f ? -.9 : .9) : 0) - (f ? 0 : 1.15 * S) - (f ? -1 : 1) * -1.3 * N * (f ? 1 : -1); o.scale.y = f ? ease(1, Math.max(.4, y / .38), S) : 1; }
    const h = n.head, [hx, hy, hz] = at(h.pv), lk = this.love ? Math.sin(t * 5) * .12 : Math.sin(t * .5) * .35 * (1 - N); h.position.set(hx, hy - .1 * N, hz + .02 * S); h.rotation.set(.32 * N - (this.love ? .22 : 0) + Math.sin(t * .7) * .05, lk, (this.love ? .22 : .05) * Math.sin(t * .9) + .25 * N); for (const i of [1, 2, 3, 4]) { const o = n['hat' + i]; o.position.copy(h.position); o.rotation.copy(h.rotation); if (i == 4 && this.v == 3) o.translateY(.17); }
    const q = n.tail, [tx, ty, tz] = at(q.pv); q.position.set(tx, ty, tz); q.rotation.set(-.9 * S - .8 * N, 1.2 * N, Math.sin(t * (mv ? 4 : 1.7)) * .35);
  }
}

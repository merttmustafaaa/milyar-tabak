// Kayıt: cihaz (iki kopya), taşınabilir kod ve isteğe bağlı bulut
import { MACHINES, UPGRADES, fresh } from './eco.js?v=721250a3';
import { FIREBASE } from './cloud-config.js?v=721250a3';
const KEY = 'bir-milyar-tabak-v1', BAK = KEY + '-yedek', PRE = 'TABAK1.';
const num = (x, d = 0) => typeof x == 'number' && isFinite(x) && x >= 0 ? x : d;
// dışarıdan gelen her kayıt buradan geçer: yalnız bilinen alanlar, yalnız sayılar
export function clean(o) { if (!o || typeof o != 'object') return null; const s = fresh(), own = o.own || {}, up = o.up || {}; for (const k of ['n', 'm', 't', 'hand', 'gold', 'fact', 'done', 'era']) s[k] = num(o[k]); s.at = Math.min(Date.now(), num(o.at, Date.now())); for (const m of MACHINES) { const n = Math.min(5000, Math.floor(num(own[m.id]))); if (n) s.own[m.id] = n; } for (const u of UPGRADES) if (up[u.id]) s.up[u.id] = 1; s.loc = Math.min(3, Math.floor(num(o.loc))); s.star = Math.min(99, Math.floor(num(o.star))); s.cs = num(o.cs); if (Array.isArray(o.pl)) s.pl = s.pl.map((_, i) => Math.floor(num(o.pl[i]))); return s; }
export const ahead = (a, b) => a.era != b.era ? a.era > b.era : a.n > b.n; // era: son sıfırlama ya da kod yükleme anı
const sum = t => { let h = 2166136261; for (let i = 0; i < t.length; i++) h = Math.imul(h ^ t.charCodeAt(i), 16777619); return (h >>> 0).toString(36); };
export function encode(s) { const r = x => +x.toPrecision(12), t = btoa(JSON.stringify([r(s.n), r(s.m), MACHINES.map(m => s.own[m.id] || 0), Object.keys(s.up).join(), s.fact, Math.round(s.t), s.hand, s.gold, s.at, s.done, s.era, s.loc, s.star, s.pl, s.cs])).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); return PRE + t + '.' + sum(t); }
export function decode(c) { try { c = c.replace(/\s+/g, ''); if (!c.startsWith(PRE)) return null; const [t, h] = c.slice(PRE.length).split('.'); if (sum(t) != h) return null; const [n, m, own, up, fact, tm, hand, gold, at, done, era, loc, star, pl, cs] = JSON.parse(atob(t.replace(/-/g, '+').replace(/_/g, '/'))); return clean({ n, m, own: Object.fromEntries(MACHINES.map((q, i) => [q.id, own[i] || 0])), up: Object.fromEntries(up.split(',').filter(Boolean).map(k => [k, 1])), fact, t: tm, hand, gold, at, done, era, loc, star, pl, cs }); } catch (e) { return null; } }
export function loadLocal() { for (const k of [KEY, BAK]) try { const s = clean(JSON.parse(localStorage.getItem(k))); if (s) return s; } catch (e) { } return fresh(); }
let n = 0; export function saveLocal(s, force) { s.at = Date.now(); try { const j = JSON.stringify(s); localStorage.setItem(KEY, j); if (force || n++ % 12 == 0) localStorage.setItem(BAK, j); return true; } catch (e) { return false; } }
export const persist = () => { try { navigator.storage && navigator.storage.persist && navigator.storage.persist(); } catch (e) { } };

// ---- bulut (Firebase). cloud-config.js boşsa hiç yüklenmez ----
export const cloud = { on: !!FIREBASE, user: null, state: '', last: 0, err: '' }; let F, auth, db;
export async function startCloud(onUser) { if (!cloud.on) return; F = await import('./firebase.min.js?v=721250a3'); const { emu, ...cfg } = FIREBASE, app = F.initializeApp(cfg); auth = F.getAuth(app); db = F.getFirestore(app); if (emu) { F.connectAuthEmulator(auth, 'http://127.0.0.1:9099', { disableWarnings: true }); F.connectFirestoreEmulator(db, '127.0.0.1', 8080); cloud.test = t => F.signInWithCredential(auth, F.GoogleAuthProvider.credential(t)); } F.onAuthStateChanged(auth, u => { cloud.user = u; onUser(u); }); }
export const login = () => F.signInWithPopup(auth, new F.GoogleAuthProvider()); // tıklama içinden, beklemeden çağrılmalı
export const logout = () => F.signOut(auth);
const ref = () => F.doc(db, 'saves', cloud.user.uid);
// Buluttaki ileriyse onu döndürür, değilse eldekini yazar. Koleksiyon iki tarafın birleşimidir (cs: koleksiyonun sıfırlandığı an). Tek işlemde olduğu için iki cihaz birbirini ezmez.
export async function sync(s) { if (!cloud.user) return null; const r = ref(), mine = { ...s }; cloud.state = 'busy'; try { const got = await F.runTransaction(db, async t => { const q = await t.get(r); if (q.exists()) { const o = decode(q.data().d); if (o && o.cs == mine.cs) { const u = o.pl.map((n, i) => Math.max(n, mine.pl[i])); o.pl = u; mine.pl = u; } if (o && ahead(o, mine)) return o; } t.set(r, { d: encode(mine), at: F.serverTimestamp() }); return null; }); if (!got) s.pl = s.pl.map((n, i) => Math.max(n, mine.pl[i])); cloud.state = 'ok'; cloud.err = ''; cloud.last = Date.now(); return got; } catch (e) { cloud.state = 'err'; cloud.err = String(e.code || e.message || '').replace('firestore/', '').slice(0, 60); console.warn('bulut kaydı', e.code || e.message); return null; } }
export const wipe = () => F.deleteDoc(ref());

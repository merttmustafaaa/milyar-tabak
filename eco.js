// Ekonomi: makineler, yükseltmeler, sayılar. Üç boyutlu sahneden bağımsızdır.
import { EN, L, T, LOC, low } from './lang.js?v=f4645f3f';
export const GOAL = 1e9;
export const MACHINES = [
  { id: 'cirak', name: 'Çırak', one: 'Ustasından hızlı yıkar, çayını ister', base: .5, cost: 10, slots: 6 },
  { id: 'dw', name: 'Bulaşık makinesi', one: 'Döndür, köpürt, bitir', base: 4, cost: 220, slots: 6 },
  { id: 'tunnel', name: 'Tünel hattı', one: 'Kirli girer, pırıl pırıl çıkar', base: 22, cost: 4200, slots: 4 },
  { id: 'robot', name: 'Robot kol', one: 'Sünger tutmayı kendi öğrendi', base: 110, cost: 7.5e4, slots: 6 },
  { id: 'pool', name: 'Ultrasonik havuz', one: 'Kiri titreşimle söker', base: 480, cost: 1.6e6, slots: 4 },
  { id: 'drone', name: 'Drone filosu', one: 'Dağdan kapıp yıkayıp dizer', base: 2100, cost: 3e7, slots: 8 },
  { id: 'plant', name: 'Tabak santrali', one: 'Bir tur döner, bir mahalle doyar', base: 9e3, cost: 1.8e8, slots: 2 },
];
export const GROW = 1.15, STEPS = [25, 50, 100, 150, 200];
const TIER = [['Fazla mesai', 5, 20], ['Yeni nesil parça', 20, 500], ['Vardiya düzeni', 45, 2e4]];
if (EN) for (const m of MACHINES) [m.name, m.one] = T.mach[m.id];
export const UPGRADES = [
  { id: 'h1', name: 'Kalın sünger', one: 'Tek geçişte daha geniş alan', cost: 25, k: 'rad', v: 1.35 },
  { id: 'h2', name: 'Sıcak su', one: 'Kir çok daha kolay çözülür', cost: 90, k: 'pow', v: 1.8 },
  { id: 'h3', name: 'Üçlü istif', one: 'Elde yıkadığın her tabak 3 sayılır', cost: 400, k: 'hand', v: 3 },
  { id: 'h4', name: 'Çift el', one: 'Sünger iki kat genişler', cost: 2500, k: 'rad', v: 1.5 },
  { id: 'h5', name: 'Usta bileği', one: 'Elde yıkanan tabak, yarım saniyelik üretim de kazandırır', cost: 3e4, k: 'pct', v: .5 },
  { id: 'h6', name: 'Köpük tabancası', one: 'Elde yıkanan tabak, 1 saniyelik üretim daha kazandırır', cost: 5e6, k: 'pct', v: 1 },
  { id: 'v1', name: 'Limonlu deterjan', one: 'Tabak başına kazanç ×1,5', cost: 220, k: 'val', v: 1.5 },
  { id: 'v2', name: 'Parlatıcı', one: 'Tabak başına kazanç ×1,5', cost: 2e4, k: 'val', v: 1.5 },
  { id: 'v3', name: 'Lokantalar birliği', one: 'Tabak başına kazanç ×1,5', cost: 9e5, k: 'val', v: 1.5 },
  { id: 'v4', name: 'Otel zinciri anlaşması', one: 'Tabak başına kazanç ×1,5', cost: 4e7, k: 'val', v: 1.5 },
  { id: 'v5', name: 'Saray takımı', one: 'Tabak başına kazanç ×2', cost: 1.5e9, k: 'val', v: 2 },
  { id: 'g1', name: 'Nazar boncuğu', one: 'Altın tabak iki kat sık gelir', cost: 5e4, k: 'gold', v: 2 },
  { id: 's1', name: 'Kuvvetli çay', one: 'Bütün makineler ×1,5', cost: 6e5, k: 'all', v: 1.5 },
  { id: 's2', name: 'Güneş paneli', one: 'Bütün makineler ×1,5', cost: 1.2e8, k: 'all', v: 1.5 },
  ...MACHINES.flatMap(m => TIER.map(([n, req, c], i) => ({ id: m.id + i, name: `${m.name}: ${EN ? T.tier[i] : low(n)}`, one: L(`${m.name} üretimi ×2`, `${m.name} output ×2`), cost: m.cost * c, k: 'm:' + m.id, v: 2, req: [m.id, req] }))),
];
if (EN) for (const u of UPGRADES) if (T.up[u.id]) [u.name, u.one] = T.up[u.id];
const FACTS = [
  [[10, 'İlk on tabak tamam. Kaldı 999.999.990.'], [100, 'Üst üste dizsen 2 metre: bir basketçi boyu.'], [1250, 'Yıkadıkların İzmir Saat Kulesi kadar yükseldi.'], [9300, 'Kule artık Kadifekale’nin tepesinde.'], [41400, 'Burj Halife’yi geçtin.'], [257000, 'Ağrı Dağı’nın zirvesindesin.'], [442500, 'Everest de geride kaldı.'], [5e6, 'Uzay sınırına ulaştın, 100 kilometre.'], [204e5, 'Uluslararası Uzay İstasyonu’na el salla.'], [1e8, 'Yüzde on bitti! Dağ gözle görülür küçülüyor.'], [5e8, 'Yarısı bitti! Kim derdi ki…'], [6371e5, 'Kule Dünya’nın çapı kadar oldu.'], [9e8, 'Son yüz milyon. Kolları sıva!']],
  [[10, 'Boğaz’da ilk on tabak. Martılar şimdiden izliyor.'], [3200, 'Üst üste dizsen Galata Kulesi’ni geçti.'], [6300, 'Yan yana dizsen köprüden karşıya geçersin.'], [125000, 'Boğaz’ı baştan sona tabakla döşedin.'], [135e4, 'Yan yana dizsen İstanbul’dan İzmir’e vardın.'], [335e5, 'Türkiye’nin bütün kıyılarını tabakla döşedin.'], [161e6, 'Tabaklar Dünya’nın çevresini dolandı.'], [5e8, 'Yarısı bitti! Dünya’yı üç kez turladın.'], [9e8, 'Son yüz milyon. Vapur düdük çalıyor!']],
  [[10, 'Aşçıbaşı ilk on tabağı ışığa tutup baktı: olmuş.'], [4000, 'Sarayın bir günlük bulaşığı tamam: 4.000 kişilik.'], [28000, 'Bir haftalık saray bulaşığı bitti.'], [146e4, 'Sarayın bir yıllık bulaşığı bitti.'], [146e5, 'On yıllık bulaşık bitti, padişah hâlâ tatlıda.'], [146e6, 'Yüz yıllık saray bulaşığı bitti.'], [5e8, 'Yarısı bitti! Kazanlar bile parlıyor.'], [9e8, 'Son yüz milyon. Mehter hazırlanıyor!']],
  [[10, 'Yerçekimsiz ilk on tabak. Köpük yukarı kaçıyor.'], [165e4, 'Yan yana dizsen istasyondan Dünya’ya iner.'], [437e5, 'Tabaklar Ay’ın çevresini dolandı.'], [161e6, 'Dünya’nın çevresini de dolandı.'], [5e8, 'Yarısı bitti! Ay yolunun üçte birindesin.'], [9e8, 'Son yüz milyon. Uzaylılar bile sıraya girdi!']],
];
if (EN) FACTS.forEach((f, v) => f.forEach((q, i) => q[1] = T.facts[v][i]));
export const facts = s => FACTS[s.loc];
// Mekânlar: dağ bitince taşınılır. Makineler kalır, ustalık ve koleksiyon seninle gelir.
export const PLACES = [
  { name: 'Eski depo', to: 'Depoya', gift: 'Her şeyin başladığı yer', end: 'Dağ dümdüz oldu. Üst üste dizsen 20.000 kilometre: Dünya çevresinin yarısı.' },
  { name: 'Boğaz lokantası', to: 'Boğaz’a', gift: 'Altın tabak %50 daha sık gelir', end: 'Boğaz’da kirli tabak kalmadı. Martılar kırıntı bulamıyor.' },
  { name: 'Saray mutfağı', to: 'Saraya', gift: 'Tabak başına kazanç %25 fazla', end: 'Saray mutfağı pırıl pırıl. Aşçıbaşı sana kendi önlüğünü verdi.' },
  { name: 'Uzay istasyonu', to: 'Uzaya', gift: 'Makineler %25 daha hızlı', end: 'Galaksinin en temiz istasyonu burası. Buradan öteye bulaşık yok.' },
];
if (EN) PLACES.forEach((p, i) => [p.name, p.to, p.gift, p.end] = T.places[i]);
export const unlocked = s => Math.min(PLACES.length - 1, s.star + (s.done ? 1 : 0));
export const costK = s => s.star < 4 ? [1, 3, 8, 20][s.star] : 20 * 2.2 ** (s.star - 3); // her taşınmada makineler pahalanır, ustalık bunu dengeler
export const found = s => s.pl.reduce((a, n) => a + (n > 0), 0);
export const setDone = (s, v) => s.pl.slice(v * 6, v * 6 + 6).every(n => n > 0);
export const colMul = s => (1 + .03 * found(s)) * 1.25 ** [0, 1, 2, 3, 4].filter(v => setDone(s, v)).length;
// Yılbaşı: 20 Aralık - 7 Ocak. Dört özel tabak (24-27) yalnız bu günlerde çıkar.
export const season = (d = new Date()) => d.getMonth() == 11 && d.getDate() >= 20 || d.getMonth() == 0 && d.getDate() <= 7;
export const fresh = () => ({ n: 0, m: 0, own: {}, up: {}, fact: 0, t: 0, hand: 0, gold: 0, at: Date.now(), done: 0, era: 0, loc: 0, star: 0, pl: Array(28).fill(0), cs: 0 });
export const mul = (s, k) => UPGRADES.reduce((a, u) => u.k == k && s.up[u.id] ? a * u.v : a, 1);
export const pct = s => UPGRADES.reduce((a, u) => u.k == 'pct' && s.up[u.id] ? a + u.v : a, 0);
export const stepMul = n => 2 ** STEPS.filter(x => n >= x).length;
export const mRate = (s, m) => { const n = s.own[m.id] || 0; return n ? n * m.base * stepMul(n) * mul(s, 'm:' + m.id) * mul(s, 'all') * (1 + s.star) * (s.loc == 3 ? 1.25 : 1) : 0; };
export const rate = s => MACHINES.reduce((a, m) => a + mRate(s, m), 0);
export const value = s => mul(s, 'val') * colMul(s) * (s.loc == 2 ? 1.25 : 1);
export const goldK = s => mul(s, 'gold') * (s.loc == 1 ? 1.5 : 1);
export const upCost = (s, u) => u.cost * costK(s);
export const handPlates = s => mul(s, 'hand') * (1 + s.star) + pct(s) * rate(s);
export const cost = (s, m, k = 1) => { const n = s.own[m.id] || 0; return costK(s) * m.cost * GROW ** n * (GROW ** k - 1) / (GROW - 1); };
export const maxBuy = (s, m) => Math.max(0, Math.floor(Math.log(s.m * (GROW - 1) / (costK(s) * m.cost * GROW ** (s.own[m.id] || 0)) + 1) / Math.log(GROW) + 1e-9));
export const upOpen = (s, u) => !s.up[u.id] && (!u.req || (s.own[u.req[0]] || 0) >= u.req[1]);
const nf = new Intl.NumberFormat(LOC, { maximumFractionDigits: 0 }), nd = new Intl.NumberFormat(LOC, { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const UNIT = EN ? [[1e15, 'quadrillion'], [1e12, 'trillion'], [1e9, 'billion'], [1e6, 'million'], [1e3, 'k']] : [[1e15, 'katrilyon'], [1e12, 'trilyon'], [1e9, 'milyar'], [1e6, 'milyon'], [1e3, 'bin']];
export const full = n => nf.format(Math.floor(n));
export function fmt(n) { if (n < 100 && n % 1 > .04) return nd.format(n); if (n < 1e5) return nf.format(Math.floor(n)); for (const [v, s] of UNIT) if (n >= v) return (n / v < 100 ? nd : nf).format(Math.floor(n / v * 10) / 10) + (s == 'k' ? '' : ' ') + s; }

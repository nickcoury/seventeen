export const TW = 48, TH = 24; // half-diamond in world px
export const isoX = (x, y) => (x - y) * TW, isoY = (x, y) => (x + y) * TH;
export const unX = (sx, sy) => (sx / TW + sy / TH) / 2, unY = (sx, sy) => (sy / TH - sx / TW) / 2;
export const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
export const lerp = (a, b, t) => a + (b - a) * t;
export const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
/** screen facing 0..7: 0 = right, 2 = toward viewer */
export const dir8 = (dx, dy) => Math.round(Math.atan2(dx + dy, dx - dy) / (Math.PI / 4)) & 7;
export class RNG {
  constructor(seed) { this.s = (seed >>> 0) || 1; }
  next() { let t = (this.s += 0x6D2B79F5); t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
  f(a = 0, b = 1) { return a + this.next() * (b - a); }
  i(a, b) { return Math.floor(a + this.next() * (b - a + 1)); }
  pick(a) { return a[Math.floor(this.next() * a.length)]; }
  chance(p) { return this.next() < p; }
  shuffle(a) { for (let i = a.length - 1; i > 0; i--) { const j = this.i(0, i); [a[i], a[j]] = [a[j], a[i]]; } return a; }
}
export const R = new RNG((Math.random() * 2 ** 32) | 0);
export const hash = (...n) => { let h = 2166136261; for (const v of n.join('|')) h = Math.imul(h ^ v.charCodeAt(0), 16777619); return h >>> 0; };
/** weighted table "name:weight:blocks" */
export const parseW = l => l.map(s => { const [n, w = 1, b = 1] = s.split(':'); return { n, w: +w, b: +b }; });
export const wpick = (rng, t) => { let s = 0; for (const e of t) s += e.w; let r = rng.next() * s; for (const e of t) if ((r -= e.w) < 0) return e; return t[0]; };
export const fmt = n => n >= 1e6 ? (n / 1e6).toFixed(1) + 'M' : n >= 1e4 ? (n / 1e3).toFixed(n >= 1e5 ? 0 : 1) + 'k' : String(Math.round(n));

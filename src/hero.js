// Character sheet: attributes, equipment, derived stats, skills, experience, inventory grids.
import { CLASSES, SKILL, v2 } from './data/skills.js';
import { BASE, WEAPONS, itemMods, addMods, wDamage, aDefense, reqs, setMods, make } from './loot.js';
import { clamp } from './core.js';
import { DIFF } from './data/world.js';
export const SLOTS = ['helm', 'amulet', 'armor', 'weapon', 'shield', 'gloves', 'belt', 'ring1', 'ring2', 'boots'];
export const GRID = { inv: [10, 4], stash: [10, 10], stash2: [10, 10], stash3: [10, 10], mix: [4, 4] };
export const monXp = l => 8 + 3 * l + .9 * l * l;
export const need = l => Math.round(monXp(l) * (7 + 3.1 * l + (l > 30 ? (l - 30) ** 1.5 * .7 : 0) + (l > 60 ? (l - 60) ** 2 * 1.1 : 0)));
export function newHero(cls, name, hard) {
  const C = CLASSES[cls], h = { v: 1, skv: 2, cls, name, hard: !!hard, lvl: 1, xp: 0, base: { ...C.base }, pts: 0, sp: 0, sk: {}, life: 1, mana: 1, stam: 1, gold: 0, sgold: 0, eq: {}, eq2: {}, inv: [], stash: [], stash2: [], stash3: [], mix: [], belt: Array(16).fill(null), left: 'attack', right: C.first, hot: [C.first, null, null, null, null, null, null, null], diff: 0, maxDiff: 0, act: 1, area: 'camp', prog: [{ act: 1, q: {}, wp: { camp: 1 } }, { act: 1, q: {}, wp: { camp: 1 } }, { act: 1, q: {}, wp: { camp: 1 } }], bonus: { life: 0, ra: 0 }, seed: (Math.random() * 2 ** 31) | 0, merc: null, played: 0, kills: 0, deaths: 0, created: Date.now() };
  h.sk[C.first] = 1; const w = make(C.start[0], 'normal', 1, { soc: 0 }); h.eq.weapon = w; const sh = C.start[1] || (cls === 'ben' ? 'shield0' : null); if (sh) h.eq.shield = make(sh, 'normal', 1, { soc: 0 });
  if (C.alt) h.eq2.weapon = make(C.alt[0], 'normal', 1, { soc: 0 }); for (let i = 0; i < 4; i++) h.belt[i] = make(i < 2 ? 'hp0' : i === 2 ? 'mp0' : 'hp0'); add(h, 'inv', Object.assign(make('ttp'), { c: 5 })); add(h, 'inv', Object.assign(make('tid'), { c: 5 })); return h;
}
// ---- grids ----
export const size = it => [BASE[it.id].w, BASE[it.id].h];
export const at = (h, g, x, y) => h[g].find(i => x >= i.x && y >= i.y && x < i.x + BASE[i.id].w && y < i.y + BASE[i.id].h);
export function canPlace(h, g, it, x, y, ign) { const [W, H] = GRID[g], [w, k] = size(it); if (x < 0 || y < 0 || x + w > W || y + k > H) return false; return !h[g].some(i => i !== ign && i !== it && x < i.x + BASE[i.id].w && i.x < x + w && y < i.y + BASE[i.id].h && i.y < y + k); }
export function add(h, g, it) { const [W, H] = GRID[g]; const b = BASE[it.id]; if (b.stack) { const s = h[g].find(i => i.id === it.id && i.c < b.stack); if (s) { const n = Math.min(it.c, b.stack - s.c); s.c += n; it.c -= n; if (!it.c) return true; } } for (let x = 0; x < W; x++) for (let y = 0; y < H; y++) if (canPlace(h, g, it, x, y)) { it.x = x; it.y = y; h[g].push(it); return true; } return false; }
export const rem = (h, g, it) => { const i = h[g].indexOf(it); if (i >= 0) h[g].splice(i, 1); };
export function sort(h, g) { const all = h[g].slice().sort((a, b) => { const A = BASE[a.id], B = BASE[b.id]; return (B.w * B.h - A.w * A.h) || A.cls.localeCompare(B.cls) || a.id.localeCompare(b.id); }), old = all.map(i => [i.x, i.y]); h[g] = []; for (const i of all) if (!add(h, g, i)) { h[g] = all; all.forEach((i, k) => [i.x, i.y] = old[k]); return false; } return true; }
export const beltRows = h => h.eq.belt ? clamp(2 + (BASE[h.eq.belt.id].tier || 0) + (BASE[h.eq.belt.id].idx >> 1), 2, 4) : 1;
export function beltAdd(h, it) { const b = BASE[it.id]; if (b.cls !== 'potion') return false; const n = beltRows(h); for (let c = 0; c < 4; c++) { const f = h.belt[c]; if (f && BASE[f.id].ptype === b.ptype) for (let r = 1; r < n; r++) if (!h.belt[r * 4 + c]) { h.belt[r * 4 + c] = it; return true; } } for (let c = 0; c < 4; c++) if (!h.belt[c]) { h.belt[c] = it; return true; } return false; }
export function beltUse(h, c) { const it = h.belt[c]; if (!it) return null; for (let r = 0; r < 3; r++) h.belt[r * 4 + c] = h.belt[(r + 1) * 4 + c]; h.belt[12 + c] = null; return it; }
// ---- stats ----
export const canWear = (h, it, st) => { const r = reqs(it); return h.lvl >= r.lvl && (st?.str ?? h.base.str) >= r.str && (st?.dex ?? h.base.dex) >= r.dex; };
export function stats(h, buffs = []) {
  const C = CLASSES[h.cls], t = {}; let def = 0, block = 0, wd = [1, 2], spd = .6, wcls = 'fist', two = false; const sets = {}, names = new Set(), eq = Object.values(h.eq).filter(Boolean); const base = { ...h.base };
  const worn = []; for (const it of eq) { if (it.un) continue; const r = reqs(it); if (h.lvl >= r.lvl) worn.push([it, r]); }
  let S = { str: base.str, dex: base.dex }; for (let k = 0; k < 2; k++) { let s = base.str, d = base.dex; for (const [it, r] of worn) { if (S.str >= r.str && S.dex >= r.dex) { const m = itemMods(it); s += (m.str || 0) + (m.all || 0); d += (m.dex || 0) + (m.all || 0); } } for (const c of h.inv) if (BASE[c.id].cls === 'charm' && !c.un && h.lvl >= reqs(c).lvl) { s += (c.m.str || 0) + (c.m.all || 0); d += (c.m.dex || 0) + (c.m.all || 0); } S = { str: Math.max(s, S.str), dex: Math.max(d, S.dex) }; }
  const dead = new Set();
  for (const [it, r] of worn) { if (S.str < r.str || S.dex < r.dex) { dead.add(it.u); continue; } const b = BASE[it.id], m = { ...itemMods(it) }; if (it.d) { wd = wDamage(it); spd = b.spd; wcls = b.cls; two = b.two; delete m.ed; delete m.dmin; delete m.dmax; delete m.dmg; } if (it.a !== undefined) { def += aDefense(it); if (b.block) block += b.block + (m.block || 0); delete m.edef; delete m.def; delete m.block; } addMods(t, m); if (it.st !== undefined && !names.has(it.n)) { sets[it.st] = (sets[it.st] || 0) + 1; } names.add(it.n); }
  for (const it of h.inv) if (BASE[it.id].cls === 'charm' && !it.un && h.lvl >= reqs(it).lvl) addMods(t, it.m); addMods(t, setMods(sets)); for (const b of buffs) addMods(t, b.st);
  const res = DIFF[h.diff].res; const s = { t, sets, names, dead, wcls, two, spd };
  // skill levels: hard points + bonuses
  s.sl = id => { if (id === 'attack') return 1; const k = SKILL[id], p = h.sk[id] || 0; if (!p) return 0; return p + (t.allsk || 0) + (t['sk_' + k.cls] || 0) + (t[`t_${k.cls}${k.t}`] || 0); };
  let wmEd = 0; for (const k of C.skills) if (k.k === 'passive') { const l = s.sl(k.id); if (!l) continue; if (k.wm) { if (k.wm.includes(wcls)) { const p = k.st(l); wmEd += p.ed; addMods(t, { arp: p.arp, ds: p.ds }); } } else addMods(t, k.st(l)); }
  const all = t.all || 0; s.str = base.str + (t.str || 0) + all; s.dex = base.dex + (t.dex || 0) + all; s.vit = base.vit + (t.vit || 0) + all; s.ene = base.ene + (t.ene || 0) + all;
  s.maxLife = Math.round((C.life + C.lpl * (h.lvl - 1) + (s.vit - C.base.vit) * C.lpv + (t.life || 0) + h.bonus.life + (t.lpl2 || 0) * (h.lvl >> 1)) * (1 + (t.lifep || 0) / 100)); s.maxMana = Math.round((C.mana + C.mpl * (h.lvl - 1) + (s.ene - C.base.ene) * C.mpe + (t.mana || 0)) * (1 + (t.manap || 0) / 100)); s.maxStam = Math.round((C.stam + h.lvl + (s.vit - C.base.vit) + (t.stam || 0)) * (1 + (t.stamp || 0) / 100));
  const bow = wcls === 'bow' || wcls === 'xbow', sb = (bow ? s.dex : wcls === 'spear' || wcls === 'dagger' ? (s.str + s.dex) * .6 : wcls === 'mace' ? s.str * 1.1 : s.str) + wmEd + (t.ed || 0) + (t.dmgaura || 0); s.wmul = 1 + sb / 100; s.wd = [wd[0] + (t.dmin || 0) + (t.dmg || 0), wd[1] + (t.dmax || 0) + (t.dmg || 0)]; s.dmg = s.wd.map(x => Math.max(1, x * s.wmul)); if (s.dmg[1] < s.dmg[0]) s.dmg[1] = s.dmg[0];
  s.ar = Math.max(5, Math.round((s.dex * 5 + C.ar - 35 + h.lvl * 4 + 20 + (t.ar || 0)) * (1 + (t.arp || 0) / 100))); s.def = Math.max(0, Math.round((def + s.dex / 4 + (t.def || 0)) * (1 + (t.edef || 0) / 100)));
  s.block = h.eq.shield && !two && !dead.has(h.eq.shield.u) ? clamp(Math.round((block + (t.block || 0) + 10) * Math.min(1.15, (s.dex - 5) / (h.lvl * 2 + 6))), 0, 75) : 0;
  const mx = Math.min(95, 75 + (t.maxres || 0)); s.res = {}; for (const [k, n] of [['rf', 'fire'], ['rc', 'cold'], ['rl', 'light'], ['rp', 'poison']]) s.res[n] = clamp((t[k] || 0) + (t.ra || 0) + h.bonus.ra + res, -100, mx);
  const dim = (v, k) => v * k / (k + Math.max(0, v)); s.ias = dim(t.ias || 0, 120); s.fcr = dim(t.fcr || 0, 120); s.fhr = dim(t.fhr || 0, 120); s.frw = dim(t.frw || 0, 150); s.atk = Math.max(.24, spd / (1 + s.ias / 100)); s.cast = Math.max(.24, .56 / (1 + s.fcr / 100)); s.run = 4.9 * (1 + s.frw / 100); s.walk = 3.1 * (1 + s.frw / 100);
  s.mf = t.mf || 0; s.gf = t.gf || 0; s.lreg = (t.lifereg || 0) * .6; s.mreg = s.maxMana / 110 * (1 + (t.manareg || 0) / 100); s.lrad = clamp(6.2 + (t.light || 0) * .6, 4, 11); s.bow = bow; s.lance = ['spear', 'polearm', 'staff'].includes(wcls);
  for (const it of eq) if (it.un || h.lvl < reqs(it).lvl) dead.add(it.u); return s;
}
export function gainXp(h, x) { if (h.lvl >= 99) return 0; h.xp += x; let n = 0; while (h.lvl < 99 && h.xp >= need(h.lvl)) { h.xp -= need(h.lvl); h.lvl++; h.pts += 5; h.sp++; n++; } return n; }
export const canLearn = (h, k) => h.sp > 0 && h.lvl >= k.r + (h.sk[k.id] || 0) && (h.sk[k.id] || 0) < 20 && k.rq.every(r => h.sk[r]);
export const manaCost = (k, l) => k.mc ? Math.max(0, +(k.mc[0] + k.mc[1] * (l - 1)).toFixed(1)) : 0;
export const usable = (h, s, k) => !(k.bow && !s.bow) && !(k.lance && !s.lance);
export function respec(h) { const C = CLASSES[h.cls]; let n = 0; for (const k in h.sk) n += h.sk[k]; h.sk = { [C.first]: 1 }; h.sp += n - 1; h.pts += Object.keys(C.base).reduce((a, k) => a + h.base[k] - C.base[k], 0); h.base = { ...C.base }; h.right = C.first; h.left = 'attack'; h.hot = [C.first, ...Array(7).fill(null)]; }

/** heroes saved before the skill rebuild get every point back */
export function migrate(h) { if (h.skv === 2) return false; const C = CLASSES[h.cls]; let n = 0; for (const k in h.sk) n += h.sk[k]; h.sk = { [C.first]: 1 }; h.sp += Math.max(0, n - 1); h.right = C.first; h.left = 'attack'; h.hot = [C.first, ...Array(7).fill(null)]; h.sk2 = null; h.skv = 2; return true; }

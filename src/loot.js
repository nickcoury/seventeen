// Item generation, sockets, chords, mixing desk, prices, drop tables.
import { R, RNG, clamp } from './core.js';
import { BASE, WEAPONS, ARMORS, AFFIX, UNIQUES, SETS, GEMS, TONES, CHORD_ID, CHORDS, RARE1, RARE2, STAT, FLAGS } from './data/items.js';
export { BASE, WEAPONS, ARMORS };
export const QCOL = { normal: '#e9e4da', socketed: '#8f8a84', magic: '#7f8cff', rare: '#ffe75e', set: '#3fe05a', unique: '#c9a765', crafted: '#ff9d2e', chord: '#c9a765', tone: '#ffa53a', quest: '#c9a765' };
let uid = 1; export const setUid = v => uid = Math.max(uid, v); export const nextUid = () => uid++;
const isJewel = c => c === 'ring' || c === 'amulet';
export const equipSlot = b => WEAPONS.has(b.cls) ? 'weapon' : b.cls === 'shield' ? 'shield' : ARMORS.has(b.cls) ? b.cls : isJewel(b.cls) ? b.cls : null;
const roll = (s, r = R) => { const o = {}; for (const p of s.split(' ')) { const [k, v = '1'] = p.split(':'), [a, b] = v.split('-').map(Number); if (/^[fclm]dmg$/.test(k)) o[k] = [a, b ?? a]; else o[k] = b === undefined ? a : r.i(a, b); } return o; };
export const addMods = (t, m, k = 1) => { for (const s in m) { const v = m[s]; if (Array.isArray(v)) { const e = t[s] || [0, 0]; t[s] = [e[0] + v[0] * k, e[1] + v[1] * k]; } else t[s] = (t[s] || 0) + v * k; } return t; };
const fits = (af, b) => af.on.some(o => o === b.cls || (o === 'weapon' && WEAPONS.has(b.cls)) || (o === 'armors' && ARMORS.has(b.cls)) || (o === 'jewelry' && isJewel(b.cls)) || (o === 'charm2' && b.id === 'charm2') || (o === 'charm' && b.cls === 'charm') || (o === 'jewel' && b.cls === 'jewel'));
const CHARMK = { charm0: .45, charm1: .7, charm2: 1 };
export function make(id, q = 'normal', ilvl = 1, o = {}) {
  const b = BASE[id]; if (!b) throw new Error('no base ' + id); const it = { u: uid++, id, q, il: ilvl, m: {} };
  if (b.dmin !== undefined) { it.d = [b.dmin, b.dmax]; } if (b.amin !== undefined) it.a = R.i(b.amin, b.amax);
  if (b.stack) it.c = 1; if (b.cls === 'tome') it.c = o.c ?? 1; if (b.cls === 'charm' || b.cls === 'jewel') it.q = q === 'normal' ? 'magic' : q;
  if (WEAPONS.has(b.cls) || ARMORS.has(b.cls)) { if (it.q === 'normal' && b.soc && R.chance(o.soc ?? .3)) { it.so = R.i(1, Math.min(b.soc, ilvl < 20 ? 3 : ilvl < 40 ? 4 : 6)); it.g = []; } if (it.q === 'normal' && R.chance(.12)) { it.sup = 1; it.m = it.d ? { ed: R.i(5, 15) } : { edef: R.i(5, 15) }; } if (it.q !== 'unique' && it.q !== 'set' && !it.so && R.chance(.04)) it.eth = 1; }
  if (it.q === 'magic') affixes(it, b, ilvl, 1, 2); else if (it.q === 'rare') rare(it, b, ilvl, 3, 6);
  if (it.eth) { if (it.d) it.d = it.d.map(x => Math.round(x * 1.5)); if (it.a) it.a = Math.round(it.a * 1.5); }
  if (it.q !== 'normal' && it.q !== 'magic' && b.cls !== 'potion' && !o.id) it.un = 1; else if (it.q === 'magic' && !o.id && R.chance(.85)) it.un = 1;
  return it;
}
function affixes(it, b, il, lo, hi) {
  const n = R.i(lo, hi), gs = new Set(); let pre = 0, suf = 0; const cap = Math.max(1, Math.ceil(hi / 2)); it.af = [];
  for (let k = 0; k < 40 && it.af.length < n; k++) { const a = pickAff(b, il, gs, pre >= cap, suf >= cap); if (!a) break; gs.add(a.g); a.pre ? pre++ : suf++; it.af.push(a.n); const ck = CHARMK[b.id] || (b.cls === 'jewel' ? .55 : 1); let v = R.i(a.lo, a.hi); if (!/sk/.test(a.st) && !/^t_/.test(a.st)) v = Math.max(1, Math.round(v * ck)); if (/^[fclm]dmg$/.test(a.st)) { const mx = Math.max(2, v); v = a.st === 'ldmg' ? [1, mx * 2] : [Math.max(1, Math.round(mx * .5)), mx]; } addMods(it.m, { [a.st]: v }); }
  if (it.q === 'magic') { const p = it.af.find(x => !x.startsWith('of ')), s = it.af.find(x => x.startsWith('of ')); it.n = `${p ? p + ' ' : ''}${b.n}${s ? ' ' + s : ''}`; }
}
function pickAff(b, il, gs, np, ns) { const c = AFFIX.filter(a => a.lvl <= il && !gs.has(a.g) && !(np && a.pre) && !(ns && !a.pre) && fits(a, b) && a.lvl > il - 45); if (!c.length) return null; let s = 0; const w = c.map(a => { const x = (a.st.startsWith('t_') || a.st.startsWith('sk_') ? .22 : 1) * (1 + (a.lvl / Math.max(1, il)) * .4); s += x; return x; }); let r = R.next() * s; for (let i = 0; i < c.length; i++) if ((r -= w[i]) < 0) return c[i]; return c[0]; }
function rare(it, b, il, lo, hi) { affixes(it, b, il, lo, hi); const k = WEAPONS.has(b.cls) ? 'weapon' : RARE2[b.cls] ? b.cls : 'jewelry'; it.n = `${R.pick(RARE1)} ${R.pick(RARE2[k])}`; }
export function makeUnique(u, il) { const it = make(u.base, 'unique', il ?? u.lvl); it.n = u.n; it.m = roll(u.mods); it.af = null; it.rl = u.lvl; it.un = 1; return it; }
export function makeSet(si, ii, il) { const s = SETS[si], p = s.items[ii], it = make(p.base, 'set', il ?? s.lvl); it.n = p.n; it.m = roll(p.mods); it.af = null; it.st = si; it.rl = s.lvl; it.un = 1; return it; }
/** upgrade quality for a base given item level and magic find */
export function rollQuality(b, il, mf = 0, bonus = 1) {
  const gear = WEAPONS.has(b.cls) || ARMORS.has(b.cls) || isJewel(b.cls); if (b.cls === 'jewel' || b.cls === 'charm') { const u = UNIQUES.filter(x => x.base === b.id && x.lvl <= il); if (u.length && R.chance(.03 * (1 + mf / 150))) return makeUnique(R.pick(u), il); return make(b.id, b.cls === 'jewel' && R.chance(.15) ? 'rare' : 'magic', il); }
  if (!gear) return make(b.id, 'normal', il); const e = k => 1 + mf * k / (mf + k) / 100, over = 1 + Math.max(0, il - b.lvl) * .015;
  const u = UNIQUES.filter(x => x.base === b.id && x.lvl <= il + 1); if (u.length && R.chance(.028 * e(250) * bonus * over)) return makeUnique(R.pick(u), il);
  const ss = []; SETS.forEach((s, i) => s.items.forEach((p, j) => { if (p.base === b.id && s.lvl <= il + 2) ss.push([i, j]); })); if (ss.length && R.chance(.045 * e(500) * bonus)) return makeSet(...R.pick(ss), il);
  if (R.chance(.075 * e(600) * bonus * over)) return make(b.id, 'rare', il); const jw = isJewel(b.cls); if (jw || R.chance(.3 * (1 + mf / 100) * bonus)) return make(b.id, 'magic', il); return make(b.id, 'normal', il);
}
const GEAR = Object.values(BASE).filter(b => WEAPONS.has(b.cls) || ARMORS.has(b.cls));
export function randBase(il, cls) { let c = GEAR.filter(b => b.lvl <= il && b.lvl >= Math.min(il - 26, 40) && (!cls || b.cls === cls)); if (!c.length) c = GEAR.filter(b => b.lvl <= Math.max(3, il) && (!cls || b.cls === cls)); if (!c.length) c = GEAR.filter(b => b.tier === 0 && (!cls || b.cls === cls)); return R.pick(c); }
const potTier = il => clamp(Math.floor((il + R.i(0, 4)) / 11), 0, 4);
/** one monster's worth of loot. kind: normal|champ|unique|boss|chest|gchest|barrel */
export function drops(kind, il, mf, gf, np = 1) {
  const o = [], n = { normal: 1, champ: 2, unique: 4, boss: 8, chest: 3, gchest: 5, barrel: 1 }[kind], sp = kind === 'unique' || kind === 'boss' || kind === 'gchest';
  const bonus = { normal: 1, champ: 1.8, unique: 3.2, boss: 6, chest: 1, gchest: 2.6, barrel: .5 }[kind];
  for (let i = 0; i < n; i++) {
    const r = R.next(); if (!sp && r < (kind === 'barrel' ? .62 : .5)) continue; const q = R.next();
    if (q < (sp ? .14 : .33)) o.push({ gold: Math.max(1, Math.round((4 + il * 2.6 + il * il * .05) * R.f(.5, 1.6) * (1 + gf / 100) * (sp ? 3 : 1))) });
    else if (q < (sp ? .26 : .62)) { const z = R.next(); o.push(z < .42 ? make('hp' + potTier(il)) : z < .76 ? make('mp' + potTier(il)) : z < .82 ? make(il > 28 && R.chance(.3) ? 'rj1' : 'rj0') : z < .9 ? make('stp') : z < .97 ? make('sid') : make('key')); }
    else if (q < (sp ? .33 : .655)) { const mq = il < 6 ? 0 : il < 16 ? 1 : il < 30 ? 2 : 3; o.push(make(R.pick(Object.keys(GEMS)) + R.i(Math.max(0, mq - 2), mq))); }
    else if (q < (sp ? .4 : .675) && il > 5) { let t = 0; const mx = TONES.reduce((a, _, i) => BASE['tone' + i].lvl <= il ? i : a, 0); while (t < mx && R.chance(.62)) t++; o.push(make('tone' + t)); }
    else if (q < (sp ? .5 : .73)) o.push(rollQuality(BASE[R.next() < .55 ? 'ring' : 'amulet'], il, mf, bonus)); else if (q < (sp ? .56 : .765) && il > 3) o.push(rollQuality(BASE[il > 12 && R.chance(.35) ? 'jewel' : R.pick(['charm0', 'charm1', 'charm2'].filter(c => BASE[c].lvl <= il))], il, mf, bonus));
    else o.push(rollQuality(randBase(il), il, mf, bonus));
  }
  return o;
}
// ---- derived ----
export function itemMods(it) { // full mod list incl. sockets & chord
  if (it._m && it._k === (it.g ? it.g.length : 0) + ':' + (it.q || '')) return it._m; const t = addMods({}, it.m); if (it.g && it.g.length) { const b = BASE[it.id], k = WEAPONS.has(b.cls) ? 0 : b.cls === 'shield' ? 2 : 1; for (const g of it.g) { const gb = BASE[g.id]; if (gb.cls === 'gem') addMods(t, roll(GEMS[gb.gem][1 + k][gb.q])); else if (gb.cls === 'tone') addMods(t, roll(TONES[gb.tone][2 + k])); else addMods(t, g.m); } if (it.ch !== undefined) addMods(t, it.cm); }
  Object.defineProperty(it, '_m', { value: t, writable: true, enumerable: false, configurable: true }); Object.defineProperty(it, '_k', { value: (it.g ? it.g.length : 0) + ':' + (it.q || ''), writable: true, enumerable: false, configurable: true }); return t;
}
export const wDamage = it => { const m = itemMods(it), e = 1 + (m.ed || 0) / 100, d = m.dmg || 0; const lo = Math.floor(it.d[0] * e) + (m.dmin || 0) + d; return [lo, Math.max(lo + 1, Math.floor(it.d[1] * e) + (m.dmax || 0) + d)]; };
export const aDefense = it => { const m = itemMods(it); return Math.floor(it.a * (1 + (m.edef || 0) / 100)) + (m.def || 0); };
export const reqs = it => { const b = BASE[it.id], m = itemMods(it), k = (1 - (m.reqlow || 0) / 100) * (it.eth ? .85 : 1); let l = b.req || 0; if (it.rl) l = Math.max(l, Math.round(it.rl * .85)); else if (it.q === 'magic' || it.q === 'rare' || it.q === 'crafted') l = Math.max(l, Math.min(Math.round(it.il * .72), it.il - 3)); if (it.g) for (const g of it.g) l = Math.max(l, BASE[g.id].req || 0, g.il ? reqs(g).lvl : 0); if (it.ch !== undefined) l = Math.max(l, ...CHORDS[it.ch].seq.map(t => TONES[t][1])); return { lvl: Math.max(1, l), str: Math.round((b.str || 0) * k), dex: Math.round((b.dex || 0) * k) }; };
export const iname = it => { const b = BASE[it.id]; if (it.un) return b.n; return it.ch !== undefined ? CHORDS[it.ch].n : it.n || (it.sup ? 'Superior ' : '') + b.n; };
export const icolor = it => { const b = BASE[it.id]; if (b.cls === 'tone') return QCOL.tone; if (b.cls === 'quest') return QCOL.quest; if (it.ch !== undefined) return QCOL.chord; if (it.q === 'normal' && (it.so || it.eth)) return QCOL.socketed; return QCOL[it.q] || QCOL.normal; };
export function socketInto(it, g) { if (!it.so || it.g.length >= it.so) return false; const c = BASE[g.id].cls; if (!['gem', 'tone', 'jewel'].includes(c)) return false; it.g.push({ u: g.u, id: g.id, q: g.q, il: g.il, m: g.m, n: g.n }); if (it.q === 'normal' && it.g.length === it.so && it.g.every(x => BASE[x.id].cls === 'tone')) { const k = CHORD_ID[it.g.map(x => BASE[x.id].tone).join(',')]; if (k && k.on.includes(BASE[it.id].cls)) { it.ch = CHORDS.indexOf(k); it.cm = roll(k.mods); } } it._m = null; return true; }
export function price(it, sell) { const b = BASE[it.id]; if (b.cost && b.cls !== 'gear') { const v = b.cost * (it.c && b.cls === 'key' ? it.c : 1); return Math.max(1, Math.round(sell ? v * .25 : v)); } let v = 20 + b.lvl * b.lvl * 1.4 + b.lvl * 18 + (it.a || 0) * 2 + (it.d ? it.d[1] * 9 : 0); v *= { normal: 1, magic: 2.4, rare: 4.5, set: 6, unique: 8, crafted: 5 }[it.q] || 1; if (it.ch !== undefined) v *= 3; for (const s in it.m) v += (Array.isArray(it.m[s]) ? it.m[s][1] * 10 : Math.abs(it.m[s]) * (/sk|^t_/.test(s) ? 2500 : 22)); v = Math.round(v); return sell ? Math.min(35000, Math.max(1, Math.round(v * .16))) : Math.max(10, v); }
const show = (k, v) => { const a = Array.isArray(v) ? `${v[0]}-${v[1]}` : v; let s = STAT[k] || k + ' #'; if (typeof v === 'number' && v < 0) { s = s.replace('+#', '#').replace('-#', '+#'); return s.replace('#', k === 'epierce' ? -v : v); } return s.replace('#', a); };
/** what a stat means, in plain words (shown on the phone item sheet) */
export const GLOSS = { ed: 'More damage from this weapon', ar: 'You miss less often', arp: 'You miss less often', def: 'Foes miss you more often', edef: 'More defense from this item', block: 'Shield stops a hit completely', str: 'Melee damage; lets you wear heavier gear', dex: 'Accuracy, bow damage and blocking', vit: 'More life and stamina', ene: 'More mana', all: 'Strength, dexterity, vitality and energy', stam: 'Run for longer', lpl2: 'Grows as you level', maxres: 'Raises the 75% resistance cap', ra: 'Less fire, cold, lightning and poison damage', fcr: 'Cast skills faster', ias: 'Swing and shoot faster', fhr: 'Recover from being hit faster', frw: 'Move faster', ll: 'Weapon hits heal you', ml: 'Weapon hits restore mana', cb: 'Chance to knock off a chunk of remaining life', ds: 'Chance to deal double damage', ow: 'Chance to make foes bleed', mf: 'Better loot drops', gf: 'More gold drops', epierce: 'Your elemental damage ignores some resistance', thorns: 'Hurts anyone who hits you up close', dr: 'Taken off every physical hit', pdr: 'Take less physical damage', mdr: 'Taken off every magic hit', light: 'See farther in the dark', reqlow: 'Easier to equip', knock: 'Hits push foes back', cbf: 'Cold never slows you', hf: 'Cold slows you for less time', freeze: 'Hits can freeze foes solid', slow: 'Hits slow foes', pierce: 'Arrows can pass through foes', lak: 'Heal on every kill', mak: 'Mana on every kill', dtm: 'Getting hit restores mana', itd: 'Never misses because of armor', mindmg: 'Your band and helpers hit harder', minhp: 'Your band and helpers last longer', lifereg: 'Heals you constantly', manareg: 'Mana comes back faster', pdmg: 'Hits poison foes', allsk: 'Every skill you know gets stronger', xp: 'Level up faster', dmin: 'Raises your weakest hits', dmax: 'Raises your best hits', fdp: 'Stronger fire skills', cdp: 'Stronger cold skills', ldp: 'Stronger lightning skills', pdp: 'Stronger poison skills', undead: 'Skeletons, dancers, wraiths and the like' };
const HN = { mag: 'Magnetha', bea: 'Bearon', ben: 'Bengrave', val: 'Valfrida' };
export const gloss = (k, cls) => { const m = /^(?:sk_|t_)(mag|bea|ben|val)/.exec(k); return m ? (m[1] === cls ? 'Your skills get stronger' : `Only helps ${HN[m[1]]}`) : GLOSS[k]; };
export const modLines = m => Object.entries(m).filter(([, v]) => v && (!Array.isArray(v) || v[1])).sort((a, b) => ord(a[0]) - ord(b[0])).map(([k, v]) => FLAGS.has(k) ? STAT[k] : show(k, v)); const keys = Object.keys(STAT), ord = k => { const i = keys.indexOf(k); return /sk|^t_/.test(k) ? i - 100 : i; };
/** tooltip as [text, color] rows. ctx: {lvl,str,dex, setCount(si), has(name)} */
export function tip(it, ctx) {
  const b = BASE[it.id], o = [], W = '#e9e4da', M = '#8f9bff', R0 = '#ff5a52', G = '#a9a297'; o.push([iname(it), icolor(it), 'n']); if (!it.un && (it.n || it.ch !== undefined) && it.q !== 'magic') o.push([b.n, it.ch !== undefined ? '#8f8a84' : icolor(it), 'n']);
  if (it.ch !== undefined) o.push([`'${CHORDS[it.ch].seq.map(t => TONES[t][0]).join(' ')}'`, QCOL.tone]);
  if (it.d) { const d = it.un ? it.d : wDamage(it); o.push([`${b.two ? 'Two' : 'One'}-Hand Damage: ${d[0]} to ${d[1]}`, itemMods(it).ed && !it.un ? M : W]); o.push([`${b.cls === 'xbow' ? 'Crossbow' : b.cls[0].toUpperCase() + b.cls.slice(1)} - ${b.spd <= .56 ? 'Very Fast' : b.spd <= .62 ? 'Fast' : b.spd <= .72 ? 'Normal' : b.spd <= .84 ? 'Slow' : 'Very Slow'} Attack Speed`, G]); }
  if (it.a !== undefined) { o.push([`Defense: ${it.un ? it.a : aDefense(it)}`, itemMods(it).edef && !it.un ? M : W]); if (b.block) o.push([`Chance to Block: ${b.block + (it.un ? 0 : itemMods(it).block || 0)}%`, W]); }
  if (b.heal) o.push([`Heals ${b.heal} Life over time`, W]); if (b.mana) o.push([`Restores ${b.mana} Mana over time`, W]); if (b.rejuv) o.push([`Instantly restores ${b.rejuv}% Life and Mana`, W]); if (b.stamp) o.push(['Refills stamina; no drain for 30s', W]); if (b.antidote) o.push(['Cures poison', W]);
  if (b.id === 'stp' || b.id === 'ttp') o.push(['Opens a curtain back to town', W]); if (b.id === 'sid' || b.id === 'tid') o.push(['Identifies an item', W]); if (b.cls === 'tome') o.push([`Pages: ${it.c} / 20`, W]); if (b.id === 'key') o.push([`Opens locked glitter chests (${it.c})`, W]); if (b.id === 'mixer') o.push(['Put things in. Push the faders up.', W]); if (b.id === 'hubcap') o.push(['Smells faintly of olives and goat. Mix it with a Tome of Curtain Calls.', W]); if (b.id === 'respec') o.push(['Resets all skill and attribute points', W]);
  if (b.cls === 'gem') { const g = GEMS[b.gem];[['Weapons', 1], ['Armor and Helms', 2], ['Shields', 3]].forEach(([n, i]) => o.push([`${n}: ${modLines(roll(g[i][b.q])).join(', ')}`, W])); } if (b.cls === 'tone') { const t = TONES[b.tone];[['Weapons', 2], ['Armor and Helms', 3], ['Shields', 4]].forEach(([n, i]) => o.push([`${n}: ${modLines(roll(t[i])).join(', ')}`, W])); } if (['gem', 'tone', 'jewel'].includes(b.cls)) o.push(['Can be inserted into socketed items', G]); if (b.cls === 'charm') o.push(['Keep in inventory to gain the bonus', G]);
  const r = reqs(it); if (r.str) o.push([`Required Strength: ${r.str}`, ctx && ctx.str < r.str ? R0 : W]); if (r.dex) o.push([`Required Dexterity: ${r.dex}`, ctx && ctx.dex < r.dex ? R0 : W]); if (r.lvl > 1) o.push([`Required Level: ${r.lvl}`, ctx && ctx.lvl < r.lvl ? R0 : W]);
  if (it.un) { o.push(['Unidentified', R0, '', 'Its bonuses are hidden until you identify it']); return o; }
  { const m = itemMods(it); for (const k of Object.keys(m).filter(k => m[k] && (!Array.isArray(m[k]) || m[k][1])).sort((a, b) => ord(a) - ord(b))) o.push([modLines({ [k]: m[k] })[0], M, '', gloss(k, ctx?.cls)]); } if (it.eth) o.push(['Ethereal', M]); if (it.so) o.push([`Socketed (${it.g.length}/${it.so})`, M]);
  if (it.st !== undefined && ctx) { const s = SETS[it.st], n = ctx.setCount(it.st); s.partial.forEach((p, i) => o.push([`${modLines(roll(p)).join(', ')} (${i + 2} items)`, n >= i + 2 ? '#3fe05a' : '#6d6a64'])); o.push(['', W]); o.push([s.n, QCOL.unique]); s.items.forEach(p => o.push([p.n, ctx.has(p.n) ? '#3fe05a' : '#ff5a52'])); if (n >= s.items.length) modLines(roll(s.full)).forEach(l => o.push([l, QCOL.unique])); }
  return o;
}
export const setMods = counts => { const t = {}; for (const si in counts) { const s = SETS[si], n = counts[si]; s.partial.forEach((p, i) => { if (n >= i + 2) addMods(t, roll(p)); }); if (n >= s.items.length) addMods(t, roll(s.full)); } return t; };
// ---- the mixing desk ----
export const RECIPES = [
  ['3 identical sequins', '1 sequin of the next grade'], ['3 identical tones', '1 of the next tone up'], ['3 rings', '1 amulet'], ['3 amulets', '1 ring'], ['3 potions of any kind + 1 sequin', '1 Full Rejuvenation Potion'],
  ['1 magic item + 3 Perfect sequins', 'Rerolls the magic item'], ['1 rare item + 6 Perfect sequins', 'Rerolls the rare item'], ['1 plain unsocketed weapon or armor + 1 Topaz (any clean or better) + 1 tone', 'Adds sockets'], ['1 socketed item + 1 Curtain Call Scroll + 1 Ut Tone', 'Empties the sockets (fillings are lost)'],
  ['1 unique or rare weapon or armor + 1 Kvint Tone or higher + 1 Perfect sequin', 'Upgrades it to the next tier of base'], ['1 magic item + 1 Rhinestone + 1 tone + 1 Perfect Ruby / Sapphire / Emerald / Amethyst', 'Crafted item: Blood / Caster / Hit Power / Safety'], ['1 Star Key + 3 tones of any kind', '1 random Rhinestone'], ['Tome of Curtain Calls + Dungaree Button', '???'],
];
export function mix(items) {
  const B = items.map(i => BASE[i.id]), n = items.length, cnt = f => B.filter(f).length, all = f => B.every(f), tones = items.filter(i => BASE[i.id].cls === 'tone'), gems = items.filter(i => BASE[i.id].cls === 'gem'), perf = gems.filter(i => BASE[i.id].q === 4), gear = items.filter(i => { const c = BASE[i.id].cls; return WEAPONS.has(c) || ARMORS.has(c) || isJewel(c); });
  if (n === 2 && cnt(b => b.id === 'ttp') && cnt(b => b.id === 'hubcap')) return { rave: 1 };
  if (n === 3 && all(b => b.cls === 'gem' && b.id === B[0].id) && B[0].q < 4) return { out: make(B[0].gem + (B[0].q + 1)) }; if (n === 3 && all(b => b.cls === 'tone' && b.id === B[0].id) && B[0].tone < 16) return { out: make('tone' + (B[0].tone + 1)) };
  const il = Math.max(...items.map(i => i.il || 1)); if (n === 3 && all(b => b.cls === 'ring')) return { out: make('amulet', 'magic', il) }; if (n === 3 && all(b => b.cls === 'amulet')) return { out: make('ring', 'magic', il) };
  if (n === 4 && cnt(b => b.cls === 'potion') === 3 && gems.length === 1) return { out: make('rj1') }; if (n === 4 && cnt(b => b.id === 'key') === 1 && tones.length === 3) return { out: make('jewel', 'magic', 40) };
  if (gear.length === 1) { const g = gear[0], b = BASE[g.id];
    if (n === 4 && perf.length === 3 && g.q === 'magic') return { out: make(g.id, 'magic', Math.max(30, g.il), { id: 1 }) }; if (n === 7 && perf.length === 6 && g.q === 'rare') return { out: make(g.id, 'rare', Math.max(40, Math.round(g.il * .7)), { id: 1 }) };
    if (n === 3 && g.q === 'normal' && !g.so && b.soc && tones.length === 1 && gems.length === 1 && BASE[gems[0].id].gem === 'topaz' && BASE[gems[0].id].q >= 2) { const o = { ...g, u: uid++, so: R.i(1, Math.min(b.soc, 6)), g: [] }; return { out: o }; }
    if (n === 3 && g.so && g.g.length && cnt(b => b.id === 'stp') === 1 && tones.length === 1 && BASE[tones[0].id].tone === 0) { const o = { ...g, u: uid++, g: [] }; delete o.ch; delete o.cm; return { out: o }; }
    if (n === 3 && (g.q === 'unique' || g.q === 'rare') && b.norm !== b.cls && b.tier < 2 && perf.length === 1 && tones.length === 1 && BASE[tones[0].id].tone >= 9) { const nb = BASE[b.norm + 'xe'[b.tier]]; if (nb) { const o = { ...g, u: uid++, id: nb.id }; if (g.d) o.d = [nb.dmin, nb.dmax]; if (g.a !== undefined) o.a = nb.amax; return { out: o }; } }
    if (n === 4 && g.q === 'magic' && cnt(b => b.cls === 'jewel') === 1 && tones.length === 1 && perf.length === 1) { const f = { ruby: ['Blood', 'll:2-4 life:12-24 cb:5-10'], sapphire: ['Caster', 'fcr:8-12 mana:15-25 manareg:8-14'], emerald: ['Hit Power', 'thorns:8-20 knock:1 dex:4-9'], amethyst: ['Safety', 'pdr:4-8 mdr:2-5 block:5-10 lifereg:4-8'] }[BASE[perf[0].id].gem]; if (f) { const o = make(g.id, 'rare', Math.max(20, g.il), { id: 1 }); o.q = 'crafted'; o.n = `${f[0]} ${o.n}`; addMods(o.m, roll(f[1])); return { out: o }; } }
  }
  return null;
}
export const starter = cls => [];

/** one short line that says what an item is for */
export function brief(it) { const b = BASE[it.id]; if (it.un) return 'Unidentified ' + (it.d ? 'weapon' : it.a !== undefined ? 'armor' : 'item'); const m = modLines(itemMods(it)); if (it.d) { const d = wDamage(it); return [`${d[0]}-${d[1]} damage`, ...m.filter(x => !/Enhanced Damage|to M(in|ax)imum Damage/.test(x)).slice(0, 2)].join(', '); } if (it.a !== undefined) return [`${aDefense(it)} defense`, ...m.filter(x => !/Enhanced Defense/.test(x)).slice(0, 2)].join(', '); if (m.length) return m.slice(0, 3).join(', '); return (tip(it, null).slice(1).map(r => r[0]).filter(x => x && !/Can be inserted/.test(x))[0]) || b.n; }

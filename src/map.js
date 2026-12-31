// Seeded area generation: towns, wilderness, caves, room dungeons, arenas.
import { RNG, parseW, wpick, hash } from './core.js';
import { AREAS, THEME, NPCS, SUPER } from './data/world.js';
export const LIGHT = { torch: [4, 1, .62, .28, 1.2], brazier: [5, 1, .6, .25, 1], campfire: [7.5, 1.1, .68, .32, .5], lamp: [5, 1, .75, .42, 1.5], lamp_pink: [5, 1, .35, .7, 1.5], lamp_blue: [5, .35, .6, 1.1, 1.5], crystal: [2.6, .2, .45, .75, .4], shrine: [3.5, .9, .75, .35, 1.2], waypoint_on: [4, .35, .6, 1.1, .2], waypoint: [2, .15, .22, .4, .2], altar: [2.6, .8, .5, .25, .9], shroom: [2.2, .15, .55, .6, .4], mirrorball: [4, .6, .6, .85, 1.5], house: [4.5, .9, .6, .3, .5], house2: [4.5, .9, .6, .3, .5], snowhouse: [4.5, .9, .6, .3, .5], snowhouse2: [4.5, .9, .6, .3, .5], adobe: [4, .9, .6, .3, .5], hut: [4, .9, .55, .28, .8], tent: [3.5, .8, .5, .25, .3], tent2: [3.5, .7, .5, .35, .3], anvil: [3, 1, .4, .1, .5], well: [2, .15, .35, .6, .4], wagon: [3, .8, .65, .4, .4], shard: [3, .5, .6, 1, .5], deadgate: [4, 1, .15, .15, 1], icegate: [3, .2, .4, 1, 1], w_disco0: [2.6, .55, .12, .4, .5], w_disco1: [3, .2, .4, .7, .8], w_disco2: [3, .65, .5, .15, .8], w_neon1: [3, .3, .25, .7, .8], w_neon2: [3, .6, .15, .5, .8], xtree: [4, .8, .65, .4, 1.4], xtree2: [3, .8, .65, .4, 1.4], gbhouse: [4.5, .9, .6, .3, .5], jukebox: [4, 1, .5, .4, 1], neon_pink: [4, 1, .15, .5, .4], neon_cyan: [4, .1, .65, .95, .4], holopad: [3, .15, .65, .9, .8], server: [2.4, .15, .5, .55, 1.5], ledwall: [4, .75, .25, .85, 1.5], scoreboard: [3, .6, .5, .35, .5], softbox: [4, .7, .7, .75, 0], trophy: [2.6, .35, .5, .65, .4], floor1: [3, .9, .15, .5, 2], floor2: [3, .15, .55, .95, 2], floor3: [3, .85, .6, .15, 2] };
const BLOCKR = { house: 1, house2: 1, snowhouse: 1, snowhouse2: 1, adobe: 1, hut: 1, wagon: 1, tent: 1, tent2: 1, piano: 0, boat: 1, gbhouse: 1 };
export function generate(id, seed, opt = {}) {
  const A = AREAS[id], T = THEME[A.th], g = new RNG(hash(seed, id)), town = A.kind === 'town', boss = A.kind === 'boss';
  const W = town ? 44 : boss ? 40 : A.kind === 'wild' ? (A.small ? 50 : A.secret ? 60 : 76) : A.small ? 46 : 64, H = W, N = W * H;
  const wall = new Uint8Array(N).fill(1), m = { id, w: W, h: H, area: A, theme: T, wall, block: new Uint8Array(N), objs: [], packs: [], exits: {}, spawns: {}, npcs: [], chests: [], lights: [] };
  const I = (x, y) => y * W + x, inb = (x, y, k = 2) => x >= k && y >= k && x < W - k && y < H - k;
  const blob = (cx, cy, r) => { for (let y = Math.floor(cy - r); y <= cy + r; y++) for (let x = Math.floor(cx - r); x <= cx + r; x++) if (inb(x, y, 3) && Math.hypot(x - cx, y - cy) < r + g.f(-.6, .4)) wall[I(x, y)] = 0; };
  const rect = (x0, y0, w, h) => { for (let y = y0; y < y0 + h; y++) for (let x = x0; x < x0 + w; x++) if (inb(x, y)) wall[I(x, y)] = 0; };
  const pathCells = []; const links = A.links.slice(); const ends = {}; let entry, rooms = [];
  if (town) {
    const c = W / 2; blob(c, c, 14.5); for (let i = 0; i < 10; i++) { const a = g.f(0, 6.28); blob(c + Math.cos(a) * 11, c + Math.sin(a) * 11, g.f(3, 5)); }
    links.forEach((l, i) => { const a = [Math.PI * .25, Math.PI * 1.25][i % 2] + (A.act === 2 ? i * .5 : 0); const ex = c + Math.cos(a) * 17, ey = c + Math.sin(a) * 17; for (let t = 0; t <= 1; t += .05) blob(c + (ex - c) * t, c + (ey - c) * t, 2.6); ends[l] = { x: Math.round(ex), y: Math.round(ey) }; });
    entry = { x: c - 1, y: c + 2 };
  } else if (boss) {
    const c = W / 2; rect(9, 9, 22, 22); if (!T.void) for (const [x, y] of [[9, 9], [30, 9], [9, 30], [30, 30]]) for (let i = -2; i < 3; i++) for (let j = -2; j < 3; j++) if (Math.abs(i) + Math.abs(j) < 4 && inb(x + i, y + j)) wall[I(x + i, y + j)] = 1;
    rect(18, 29, 4, 8); ends[links[0]] = { x: 20, y: 35 }; if (links[1]) { rect(18, 4, 4, 7); ends[links[1]] = { x: 20, y: 5 }; } m.center = { x: c, y: c - 4 };
  } else if (A.kind === 'wild' || T.cave) {
    const cave = A.kind !== 'wild', n = links.length, a0 = g.f(0, 6.28), rr = W / 2 - 7, pts = links.map((l, i) => { const a = a0 + i * 6.283 / Math.max(2, n) + g.f(-.25, .25); const sq = 1 / Math.max(Math.abs(Math.cos(a)), Math.abs(Math.sin(a))) * .93; return { l, x: W / 2 + Math.cos(a) * rr * sq, y: H / 2 + Math.sin(a) * rr * sq }; });
    if (!pts.length) pts.push({ l: '_', x: 9, y: 9 }); const hub = { x: W / 2 + g.f(-6, 6), y: H / 2 + g.f(-6, 6) }, far = []; if (n < 2) far.push({ x: W - pts[0].x, y: H - pts[0].y });
    const walk = (p, q, r) => { let { x, y } = p, a = Math.atan2(q.y - y, q.x - x); for (let k = 0; k < 400 && Math.hypot(q.x - x, q.y - y) > 1.5; k++) { const t = Math.atan2(q.y - y, q.x - x); let d = t - a; while (d > Math.PI) d -= 6.283; while (d < -Math.PI) d += 6.283; a += d * .22 + g.f(-.55, .55); x += Math.cos(a); y += Math.sin(a); x = Math.max(6, Math.min(W - 7, x)); y = Math.max(6, Math.min(H - 7, y)); blob(x, y, r * g.f(.75, 1.25)); pathCells.push([Math.round(x), Math.round(y)]); } };
    for (const p of [...pts, ...far]) { blob(p.x, p.y, cave ? 2.6 : 4); walk(p, hub, cave ? 1.9 : 4.4); if (p.l && p.l !== '_') ends[p.l] = { x: Math.round(p.x), y: Math.round(p.y) }; }
    const extra = cave ? 7 : 11; for (let i = 0; i < extra; i++) { const c = g.pick(pathCells), q = { x: g.f(9, W - 9), y: g.f(9, H - 9) }; walk({ x: c[0], y: c[1] }, q, cave ? 1.7 : 3.2); blob(q.x, q.y, cave ? g.f(2.5, 4.5) : g.f(4, 6.5)); }
    entry = ends[links[0]] || pts[0];
  } else {
    const n = A.small ? 8 : 13; for (let k = 0; k < 500 && rooms.length < n; k++) { const w = g.i(6, 11), h = g.i(6, 11), x = g.i(4, W - w - 4), y = g.i(4, H - h - 4); if (rooms.some(r => x < r.x + r.w + 3 && r.x < x + w + 3 && y < r.y + r.h + 3 && r.y < y + h + 3)) continue; rooms.push({ x, y, w, h, cx: x + w / 2 | 0, cy: y + h / 2 | 0 }); }
    for (const r of rooms) rect(r.x, r.y, r.w, r.h);
    const con = (a, b) => { const w = g.i(2, 3); let x = a.cx, y = a.cy; const hz = g.chance(.5); const sx = () => { while (x !== b.cx) { x += Math.sign(b.cx - x); rect(x, y, w, w); pathCells.push([x, y]); } }, sy = () => { while (y !== b.cy) { y += Math.sign(b.cy - y); rect(x, y, w, w); pathCells.push([x, y]); } }; hz ? (sx(), sy()) : (sy(), sx()); };
    const inn = [rooms[0]], out = rooms.slice(1); while (out.length) { let b = [1e9]; for (const a of inn) for (const c of out) { const d = Math.abs(a.cx - c.cx) + Math.abs(a.cy - c.cy); if (d < b[0]) b = [d, a, c]; } con(b[1], b[2]); inn.push(b[2]); out.splice(out.indexOf(b[2]), 1); } for (let i = 0; i < 3; i++) con(g.pick(rooms), g.pick(rooms));
    let bp = [-1]; for (const a of rooms) for (const b of rooms) { const d = Math.hypot(a.cx - b.cx, a.cy - b.cy); if (d > bp[0]) bp = [d, a, b]; } const [, ra, rb] = bp; ends[links[0]] = { x: ra.x + 2, y: ra.y + 2 }; if (links[1]) ends[links[1]] = { x: rb.x + 2, y: rb.y + 2 }; m.farRoom = rb; m.entryRoom = ra; entry = ends[links[0]];
  }
  if (!entry) entry = ends[links[0]] || { x: W / 2, y: H / 2 };
  const floor = (x, y) => inb(x, y, 1) && !wall[I(x, y)];
  // distances from entry
  const dist = m.dist = new Int16Array(N).fill(-1); { const q = [I(Math.round(entry.x), Math.round(entry.y))]; dist[q[0]] = 0; for (let h = 0; h < q.length; h++) { const c = q[h], x = c % W, y = c / W | 0; for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (floor(x + dx, y + dy) && dist[I(x + dx, y + dy)] < 0) { dist[I(x + dx, y + dy)] = dist[c] + 1; q.push(I(x + dx, y + dy)); } } for (let i = 0; i < N; i++) if (!wall[i] && dist[i] < 0) wall[i] = 1; m.cells = q; }
  let far = m.cells[m.cells.length - 1]; m.far = { x: far % W, y: far / W | 0 };
  const used = new Uint8Array(N), put = (n, x, y, o = {}) => { const e = { n, x, y, ...o }; m.objs.push(e); if (o.b) { const r = BLOCKR[n] || 0; for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) { const X = Math.floor(x) + i, Y = Math.floor(y) + j; if (inb(X, Y, 0)) { m.block[I(X, Y)] = 1; used[I(X, Y)] = 1; } } } if (LIGHT[n]) m.lights.push([x, y, ...LIGHT[n]]); return e; };
  const reserve = (x, y, r) => { for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) if (inb(x + i, y + j, 0)) used[I(x + i, y + j)] = 1; };
  // exits
  const gateFor = t => { const th = t.th; return t.kind === 'wild' || t.kind === 'town' ? null : ({ cloak: 'stairs', crypt: 'stairs', club: 'deadgate', backst: 'gate', palace: 'gate', stage: 'curtain', toys: 'gate', icecave: 'icecave', bonfire: 'gate', white: 'frame', servers: 'icegate', finale: 'icegate' })[th]; };
  for (const l in ends) {
    const e = ends[l], t = AREAS[l]; let n = gateFor(t); const outd = A.kind === 'wild' || town; if (!n) n = outd ? null : 'stairsup'; if (!outd && links[0] === l && t.kind !== 'wild') n = 'stairsup';
    const x = e.x + .5, y = e.y + .5; if (n) put(n, x, y, { flat: n === 'stairs' }); else { put('lamp', x - 1.4, y + 1.2, { b: 1 }); put('lamp', x + 1.4, y - 1.2, { b: 1 }); }
    reserve(e.x, e.y, 3); m.exits[l] = { x, y, to: l, n: t.n };
    // spawn point: the open cell 3 steps toward the interior
    let c = I(e.x, e.y); const bfs = new Map([[c, 0]]), q = [c]; let sp = c; for (let h = 0; h < q.length; h++) { const v = q[h], d = bfs.get(v); if (d === 3) { sp = v; if (Math.hypot(v % W - W / 2, (v / W | 0) - H / 2) < Math.hypot(e.x - W / 2, e.y - H / 2)) break; } if (d > 3) break; const X = v % W, Y = v / W | 0; for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const k = I(X + dx, Y + dy); if (floor(X + dx, Y + dy) && !bfs.has(k)) { bfs.set(k, d + 1); q.push(k); } } } m.spawns[l] = { x: sp % W + .5, y: (sp / W | 0) + .5 };
  }
  const start = m.spawns[links[0]] || { x: entry.x + .5, y: entry.y + .5 }; m.start = town ? { x: entry.x + .5, y: entry.y + .5 } : start; reserve(Math.floor(m.start.x), Math.floor(m.start.y), 2);
  const free = (x, y) => floor(x, y) && !used[I(x, y)], open = (x, y) => { for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) if (!floor(x + i, y + j) || m.block[I(x + i, y + j)]) return false; return !used[I(x, y)]; };
  const find = (min, max, tries = 400) => { for (let i = 0; i < tries; i++) { const c = g.pick(m.cells), x = c % W, y = c / W | 0; if (dist[c] >= min && dist[c] <= max && open(x, y)) return { x, y }; } for (const c of m.cells) if (open(c % W, c / W | 0)) return { x: c % W, y: c / W | 0 }; return { x: entry.x, y: entry.y }; };
  const D = dist[far];
  if (town) townLayout();
  else {
    if (A.wp) { const p = find(6, boss ? 20 : D * .35); m.wp = put('waypoint', p.x + .5, p.y + .5, { flat: 1 }); reserve(p.x, p.y, 2); }
    if (A.obj) objective(A.obj);
    if (A.seals) [[12, 13], [27, 13], [12, 27]].forEach(([x, y], i) => { put('softbox', x + .5, y + .5, { b: 1, use: 'seal', k: i }); reserve(x, y, 2); });
    if (boss) { for (const [x, y] of [[13, 13], [26, 13], [13, 26], [26, 26], [13, 20], [26, 20]]) if (open(x, y)) put({ club: 'speaker', stage: 'goldcolumn', bonfire: 'xtree2', white: 'cube', finale: 'holopad' }[A.th] || 'column', x + .5, y + .5, { b: 1 }); for (const [x, y] of [[10, 17], [29, 17], [10, 23], [29, 23]]) if (open(x, y)) put({ club: 'neon_pink', stage: 'lamp_blue', white: 'dchair', finale: 'neon_cyan' }[A.th] || 'torch', x + .5, y + .5, { b: 1 }); }
    // interactables
    const nc = (A.kind === 'dungeon' ? 7 : boss ? 0 : 5) + (A.secret ? 4 : 0); for (let i = 0; i < nc; i++) { const p = find(10, 999); put(g.chance(A.gold ? .3 : .08) ? 'gchest' : 'chest', p.x + .5, p.y + .5, { b: 1, use: 'chest', s: g.i(1, 1e9) }); }
    if (A.gold) { const p = { x: m.far.x, y: m.far.y }; const q = open(p.x, p.y) ? p : find(D * .7, 999); put('gchest', q.x + .5, q.y + .5, { b: 1, use: 'chest', s: g.i(1, 1e9), big: 1 }); }
    const ns = boss ? 0 : A.kind === 'wild' ? 3 : 2; for (let i = 0; i < ns; i++) { const p = find(10, 999); put('shrine', p.x + .5, p.y + .5, { b: 1, use: 'shrine', k: g.i(0, 9) }); }
    const nb = boss ? 0 : A.kind === 'wild' ? 9 : 16; for (let i = 0; i < nb; i++) { const p = find(5, 999); put(g.pick(['barrel', 'crate', 'urn']), p.x + .5, p.y + .5, { b: 1, use: 'barrel', s: g.i(1, 1e9) }); }
    // scenery
    const tb = parseW(T.props), dens = A.kind === 'wild' ? .085 : boss ? .03 : .055; for (const c of m.cells) { if (!g.chance(dens)) continue; const x = c % W, y = c / W | 0, p = wpick(g, tb); if (p.b ? open(x, y) : free(x, y)) { put(p.n, x + g.f(.3, .7), y + g.f(.3, .7), { b: p.b, soft: !p.b }); } }
    // packs
    if (!boss) { const n = Math.round(m.cells.length / (A.dense ? 40 : 82)); const ps = []; for (let k = 0; k < 900 && ps.length < n; k++) { const c = g.pick(m.cells); if (dist[c] < 12) continue; const x = c % W + .5, y = (c / W | 0) + .5; if (m.block[c] || ps.some(p => Math.hypot(p.x - x, p.y - y) < (A.dense ? 5 : 6.5))) continue; ps.push({ x, y, t: g.pick(A.mons), n: g.i(2, 5) + (A.dense || 0) * 2, k: g.next() }); } m.packs = ps; if (A.boss) { const cand = m.cells.filter(c => dist[c] > D * .6 && !m.block[c]); const c = A.links.length > 1 ? g.pick(cand) : (m.block[far] ? g.pick(cand) : far); m.packs.push({ x: c % W + .5, y: (c / W | 0) + .5, super: A.boss, t: SUPER[A.boss][0], n: 5 }); } }
  }
  function objective(o) {
    const p = find(D * .55, 999); reserve(p.x, p.y, 2);
    if (o === 'busker') { put('cage', p.x + .5, p.y + .5, { b: 1, use: 'q3' }); } else if (o === 'mixer') put('gchest', p.x + .5, p.y + .5, { b: 1, use: 'q6' }); else if (o === 'orb') put('altar', p.x + .5, p.y + .5, { b: 1, use: 'q10' });
    else if (o === 'doors') { put('statue', p.x + .5, p.y + .5, { b: 1, use: 'door', k: 0 }); for (let i = 1; i < 3; i++) { const q = find(D * .25, 999); put('statue', q.x + .5, q.y + .5, { b: 1, use: 'door', k: i }); reserve(q.x, q.y, 1); } }
  }
  function townLayout() {
    const c = W / 2, a = A.act; const hs = { 1: ['tent', 'jukebox', 'wagon', 'tent2', 'house'], 2: ['house2', 'scoreboard', 'house2', 'podium'], 3: ['gbhouse', 'snowhouse', 'strawgoat', 'gbhouse'], 4: ['curtain', 'speaker', 'curtain', 'mirror'], 5: ['wagon', 'ledwall', 'tent2', 'ledwall', 'server'] }[a];
    const ang = i => .25 * Math.PI + (i + .5) * 6.283 / hs.length; hs.forEach((n, i) => { const t = ang(i) + .3, x = Math.round(c + Math.cos(t) * 10.5), y = Math.round(c + Math.sin(t) * 10.5); put(n, x + .5, y + .5, { b: 1 }); reserve(x, y, 2); });
    put({ 1: 'campfire', 2: 'trophy', 3: 'xtree', 4: 'piano', 5: 'holopad' }[a], c + .5, c + .5, { b: 1 }); reserve(c, c, 1); if (a !== 3) { put('mirrorball', c - 2.5, c - 2.5, { b: 1 }); }
    const np = NPCS[a]; np.forEach((n, i) => { const t = -1.15 + i * 6.283 / np.length * .82, r = 6.2; const x = c + Math.cos(t) * r + .5, y = c + Math.sin(t) * r + .5; m.npcs.push({ ...n, x, y }); m.block[I(x | 0, y | 0)] = 1; reserve(x | 0, y | 0, 1); if (n.role === 'smith') put('anvil', x - 1.3, y + .6, { b: 1 }); if (n.role === 'magic') put(a % 2 ? 'stall' : 'stall2', x - 1, y - 1, { b: 1 }); });
    put('stash', c + 3.5, c - .5, { b: 1, use: 'stash' }); reserve(c + 3, c - 1, 1); m.wp = put('waypoint', c - .5, c + 5.5, { flat: 1 }); reserve(c - 1, c + 5, 2); m.tp = { x: c + 1.5, y: c + 6.5 };
    reserve(c, c, 4); for (let k = 0; k < 90; k++) { const p = find(0, 999, 40), t = wpick(g, parseW(T.props.filter(s => !/tomb|skull|bones|cage|spire|gbhouse|adobe|boat|strawgoat/.test(s)))); if (Math.hypot(p.x - c, p.y - c) < 8.5 && t.b) continue; put(t.n, p.x + .5, p.y + .5, { b: t.b, soft: !t.b }); if (k > 40) break; }
    for (let i = 0; i < 6; i++) { const t = i * 1.05 + .4, x = Math.round(c + Math.cos(t) * 8), y = Math.round(c + Math.sin(t) * 8); if (free(x, y)) put({ 1: 'lamp_pink', 3: i % 2 ? 'candycane' : 'torch', 5: i % 2 ? 'neon_pink' : 'neon_cyan' }[a] || (i % 2 ? 'lamp' : 'torch'), x + .5, y + .5, { b: 1 }); }
  }
  // ground layers, visibility, shading, walls
  const [ga, gb, gc] = T.g, w1 = W + 1, ph = [g.f(0, 9), g.f(0, 9), g.f(0, 9), g.f(0, 9)], nz = (x, y) => Math.sin(x * .31 + ph[0]) + Math.sin(y * .27 + ph[1]) + Math.sin((x + y) * .19 + ph[2]) + Math.sin((x - y) * .23 + ph[3]) + g.f(-.5, .5);
  m.ground = new Uint8Array(w1 * w1); m.shade = new Float32Array(w1 * w1); m.vis = new Uint8Array(N); const outdoor = A.kind === 'wild' || town;
  for (let y = 0; y <= H; y++) for (let x = 0; x <= W; x++) { const n = nz(x, y); m.ground[y * w1 + x] = n > 1.9 ? gc : n > .75 ? gb : ga; }
  for (const [x, y] of pathCells) for (const [i, j] of [[0, 0], [1, 0], [0, 1], [1, 1]]) if (g.chance(outdoor ? .8 : .95) && inb(x + i, y + j, 0)) m.ground[(y + j) * w1 + x + i] = T.path;
  if (town || boss) { const c = W / 2; for (let y = 0; y <= H; y++) for (let x = 0; x <= W; x++) { const d = Math.hypot(x - c, y - c) + g.f(-.7, .7); if (d < (town ? 7.5 : 7)) m.ground[y * w1 + x] = town ? { 1: 2, 2: 4, 3: 8, 4: 12, 5: 10 }[A.act] : T.path; } }
  const near = (x, y, r) => { for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) if (floor(x + i, y + j)) return true; return false; };
  const vr = outdoor ? 4 : 1, et = T.edge || []; m.walls = [];
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = I(x, y); if (!wall[i]) { m.vis[i] = 1; continue; } if (!near(x, y, vr)) continue; m.vis[i] = 1;
    if (T.void) { if (outdoor ? g.chance(.05) && near(x, y, 1) : near(x, y, 1)) outdoor ? m.objs.push({ n: g.pick(et), x: x + .5, y: y + .5, edge: 1 }) : m.walls.push({ n: `w_white0`, x, y }); } else if (outdoor) { const n1 = near(x, y, 1); if (g.chance(n1 ? .62 : .45)) { const e = g.pick(et); if (e === T.wall || (n1 && g.chance(.22))) m.walls.push({ n: `w_${T.wall}${g.i(0, 2)}`, x, y }); else m.objs.push({ n: e, x: x + g.f(.2, .8), y: y + g.f(.2, .8), edge: 1 }); } else if (n1) m.objs.push({ n: g.pick(et.filter(e => e !== T.wall)), x: x + .5, y: y + .5, edge: 1 }); }
    else if (near(x, y, 1)) { const v = g.next(); m.walls.push({ n: `w_${T.wall}${v < .7 ? 0 : v < .82 ? 1 : 2}`, x, y }); const wn = m.walls[m.walls.length - 1].n; if (LIGHT[wn] && g.chance(v < .7 ? .12 : .6)) m.lights.push([x + .5, y + .5, ...LIGHT[wn]]); } }
  for (let y = 0; y <= H; y++) for (let x = 0; x <= W; x++) { let k = 0; for (const [i, j] of [[-1, -1], [0, -1], [-1, 0], [0, 0]]) k += floor(x + i, y + j) ? 1 : 0; let s = outdoor ? .5 + k * .125 : .28 + k * .18; if (outdoor && !k) { let d = 4; for (let r = 1; r < 4; r++) if (near(Math.min(x, W - 1), Math.min(y, H - 1), r)) { d = r; break; } s = Math.max(0, .5 - d * .13); } if (T.void) s = outdoor || k ? 1 : .8; m.shade[y * w1 + x] = s; }
  if (T.g.includes(10) || T.path === 10) for (const c of m.cells) if (g.chance(.06) && m.ground[(c / W | 0) * w1 + c % W] === 10) m.lights.push([c % W + .5, (c / W | 0) + .5, ...LIGHT['floor' + g.i(1, 3)]]);
  if (T.water && A.kind === 'wild') for (let k = 0; k < 14; k++) { const p = find(12, 999, 60), r = g.i(1, 2); let ok = true; for (let j = -r - 1; j <= r + 1; j++) for (let i = -r - 1; i <= r + 1; i++) if (!free(p.x + i, p.y + j) || m.block[I(p.x + i, p.y + j)]) ok = false; if (!ok || m.packs.some(q => Math.hypot(q.x - p.x, q.y - p.y) < r + 2)) continue; for (let j = 0; j <= r; j++) for (let i = 0; i <= r; i++) m.ground[(p.y + j) * w1 + p.x + i] = 15; for (let j = 0; j < r; j++) for (let i = 0; i < r; i++) { m.block[I(p.x + i, p.y + j)] = 1; used[I(p.x + i, p.y + j)] = 1; } if (g.chance(.5)) m.objs.push({ n: 'lily', x: p.x + r / 2, y: p.y + r / 2, soft: 1 }); }
  m.outdoor = outdoor; m.start.x = Math.max(2, m.start.x); return m;
}
export const solid = (m, x, y) => { x |= 0; y |= 0; if (x < 0 || y < 0 || x >= m.w || y >= m.h) return true; const i = y * m.w + x; return !!(m.wall[i] || m.block[i]); };
export const opaque = (m, x, y) => { x |= 0; y |= 0; return x < 0 || y < 0 || x >= m.w || y >= m.h || !!m.wall[y * m.w + x]; };
/** circle vs. tile movement with sliding */
export function moveBy(m, e, dx, dy, r = .28) {
  const n = Math.max(1, Math.ceil(Math.hypot(dx, dy) / .2)); dx /= n; dy /= n; let ok = false;
  const hit = (x, y) => solid(m, x - r, y - r) || solid(m, x + r, y - r) || solid(m, x - r, y + r) || solid(m, x + r, y + r);
  const stuck = hit(e.x, e.y);
  for (let i = 0; i < n; i++) { if (!hit(e.x + dx, e.y) || (stuck && !solid(m, e.x + dx, e.y))) { e.x += dx; ok = ok || dx !== 0; } if (!hit(e.x, e.y + dy) || (stuck && !solid(m, e.x, e.y + dy))) { e.y += dy; ok = ok || dy !== 0; } } return ok;
}
export function los(m, a, b) { const d = Math.hypot(b.x - a.x, b.y - a.y), n = Math.ceil(d * 3); for (let i = 1; i < n; i++) if (opaque(m, a.x + (b.x - a.x) * i / n, a.y + (b.y - a.y) * i / n)) return false; return true; }
/** BFS field of steps to target; monsters descend it */
export function flow(m, tx, ty, R = 26, F) {
  const W = m.w; F = F && F.length === W * m.h ? F : new Int16Array(W * m.h); F.fill(-1); const s = (ty | 0) * W + (tx | 0), q = [s]; F[s] = 0;
  for (let h = 0; h < q.length; h++) { const c = q[h], d = F[c]; if (d >= R) break; const x = c % W, y = c / W | 0; for (let k = 0; k < 4; k++) { const X = x + (k === 0) - (k === 1), Y = y + (k === 2) - (k === 3); if (solid(m, X, Y)) continue; const i = Y * W + X; if (F[i] < 0) { F[i] = d + 1; q.push(i); } } } return F;
}
/** A* for click-to-move */
export function path(m, ax, ay, bx, by, lim = 3500) {
  const W = m.w, S = (ay | 0) * W + (ax | 0); bx |= 0; by |= 0; if (solid(m, bx, by)) { let b = null, bd = 9; for (let j = -3; j <= 3; j++) for (let i = -3; i <= 3; i++) if (!solid(m, bx + i, by + j)) { const d = Math.hypot(i, j) + Math.hypot(bx + i - ax, by + j - ay) * .02; if (d < bd) { bd = d; b = [bx + i, by + j]; } } if (!b) return null; [bx, by] = b; }
  const G = by * W + bx, g = new Map([[S, 0]]), from = new Map(), hp = [[0, S]], done = new Set(), h = c => Math.hypot(c % W - bx, (c / W | 0) - by); let best = S, bh = h(S);
  const up = n => { hp.push(n); let i = hp.length - 1; while (i) { const p = (i - 1) >> 1; if (hp[p][0] <= hp[i][0]) break;[hp[p], hp[i]] = [hp[i], hp[p]]; i = p; } }, pop = () => { const r = hp[0], l = hp.pop(); if (hp.length) { hp[0] = l; let i = 0; for (; ;) { let c = 2 * i + 1; if (c >= hp.length) break; if (c + 1 < hp.length && hp[c + 1][0] < hp[c][0]) c++; if (hp[i][0] <= hp[c][0]) break;[hp[c], hp[i]] = [hp[i], hp[c]]; i = c; } } return r; };
  for (let it = 0; hp.length && it < lim; it++) { const c = pop()[1]; if (done.has(c)) continue; done.add(c); const hh = h(c); if (hh < bh) { bh = hh; best = c; } if (c === G) { best = G; break; } const x = c % W, y = c / W | 0; for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { if (!i && !j) continue; if (solid(m, x + i, y + j) || (i && j && (solid(m, x + i, y) || solid(m, x, y + j)))) continue; const n = (y + j) * W + x + i, d = g.get(c) + (i && j ? 1.414 : 1); if (d < (g.get(n) ?? 1e9)) { g.set(n, d); from.set(n, c); up([d + h(n), n]); } } }
  const out = []; let c = best; while (c !== S) { out.push({ x: c % W + .5, y: (c / W | 0) + .5 }); c = from.get(c); if (c === undefined) break; } return out.reverse();
}

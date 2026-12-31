// Item bases, affixes, uniques, sets, tones (rune-like) and chords (runeword-like).
// Mod strings: "ed:20-40 str:5" -> rolled integers. See STAT for how each is shown.
export const STAT = {
  ed: '+#% Enhanced Damage', dmin: '+# to Minimum Damage', dmax: '+# to Maximum Damage', dmg: '+# Damage', ar: '+# to Attack Rating', arp: '#% Bonus to Attack Rating',
  def: '+# Defense', edef: '+#% Enhanced Defense', block: '#% Increased Chance of Blocking', str: '+# to Strength', dex: '+# to Dexterity', vit: '+# to Vitality', ene: '+# to Energy', all: '+# to all Attributes',
  life: '+# to Life', mana: '+# to Mana', stam: '+# Maximum Stamina', lifep: 'Increase Maximum Life #%', manap: 'Increase Maximum Mana #%', lpl2: '+# to Life per 2 Levels',
  rf: 'Fire Resist +#%', rc: 'Cold Resist +#%', rl: 'Lightning Resist +#%', rp: 'Poison Resist +#%', ra: 'All Resistances +#', maxres: '+#% to Maximum Resistances',
  fcr: '+#% Faster Cast Rate', ias: '+#% Increased Attack Speed', fhr: '+#% Faster Hit Recovery', frw: '+#% Faster Run/Walk', ll: '#% Life Stolen per Hit', ml: '#% Mana Stolen per Hit',
  cb: '#% Chance of Crushing Blow', ds: '#% Deadly Strike', ow: '#% Chance of Open Wounds', mf: '#% Better Chance of Getting Magic Items', gf: '#% Extra Gold from Monsters',
  allsk: '+# to All Skills', sk_mag: '+# to Magnetha Skills', sk_bea: '+# to Bearon Skills', sk_ben: '+# to Bengrave Skills', sk_val: '+# to Valfrida Skills',
  t_mag0: '+# to Glitter Skills', t_mag1: '+# to Ballad Skills', t_mag2: '+# to Disco Skills', t_bea0: '+# to Riff Skills', t_bea1: '+# to Folk Dance Skills', t_bea2: '+# to Chorus Skills',
  t_ben0: '+# to Backing Band Skills', t_ben1: '+# to Keys Skills', t_ben2: '+# to Studio Skills', t_val0: '+# to Strings Skills', t_val1: '+# to Wardrobe Skills', t_val2: '+# to High Note Skills',
  fdmg: 'Adds # Fire Damage', cdmg: 'Adds # Cold Damage', ldmg: 'Adds # Lightning Damage', pdmg: '+# Poison Damage over 3s', mdmg: 'Adds # Magic Damage',
  fdp: '+#% to Fire Skill Damage', cdp: '+#% to Cold Skill Damage', ldp: '+#% to Lightning Skill Damage', pdp: '+#% to Poison Skill Damage', epierce: '-#% to Enemy Elemental Resistances',
  lifereg: 'Replenish Life +#', manareg: 'Regenerate Mana #%', thorns: 'Attacker Takes Damage of #', dr: 'Damage Reduced by #', pdr: 'Damage Reduced by #%', mdr: 'Magic Damage Reduced by #',
  light: '+# to Light Radius', reqlow: 'Requirements -#%', knock: 'Knockback', cbf: 'Cannot Be Frozen', hf: 'Half Freeze Duration', freeze: 'Freezes Target +#', slow: 'Slows Target by #%', pierce: '+#% Piercing Attack', xp: '+#% to Experience Gained',
  lak: '+# Life after each Kill', mak: '+# to Mana after each Kill', dtm: '#% Damage Taken Goes to Mana', itd: "Ignore Target's Defense", indestr: 'Indestructible', undead: '+#% Damage to Undead', demon: '+#% Damage to Demons', mindmg: '+#% Summon Damage', minhp: '+#% Summon Life', repair: 'Repairs Itself',
};
export const FLAGS = new Set(['knock', 'cbf', 'hf', 'itd', 'indestr', 'repair']);

// ---- bases: [names n/x/e, w,h, min,max, str,dex, lvl, speed(s), sockets, icon, 2H?] ----
const W = (cls, rows) => rows.map((r, i) => ({ cls, idx: i, names: r[0].split('/'), w: r[1], h: r[2], dmin: r[3], dmax: r[4], str: r[5], dex: r[6], lvl: r[7], spd: r[8], soc: r[9], icon: r[10], two: !!r[11] }));
const A = (cls, rows) => rows.map((r, i) => ({ cls, idx: i, names: r[0].split('/'), w: r[1], h: r[2], amin: r[3], amax: r[4], str: r[5], lvl: r[6], soc: r[7], icon: r[8], block: r[9] || 0, dur: 0 }));
const RAW = [
  ...W('sword', [['Short Sword/Gladius/Falcata', 1, 3, 2, 7, 0, 0, 1, .62, 2, 'sword'], ['Sabre/Cutlass/Hydra Edge', 1, 3, 3, 9, 25, 25, 5, .58, 2, 'sword'], ['Long Sword/Rune Sword/Winter Edge', 2, 3, 4, 14, 55, 39, 12, .66, 4, 'sword'], ['Broad Sword/War Sword/Conquest Blade', 2, 3, 7, 16, 71, 45, 18, .66, 4, 'sword'],
    ['Two-Handed Sword/Espadon/Legend Sword', 1, 4, 8, 19, 35, 27, 8, .8, 3, 'bigsword', 1], ['Great Sword/Zweihander/Colossus Blade', 2, 4, 17, 34, 95, 50, 20, .84, 6, 'bigsword', 1]]),
  ...W('axe', [['Practice Axe/Club Axe/Signature Axe', 1, 3, 3, 7, 0, 0, 1, .6, 2, 'axe'], ['Six-String/Seven-String/Twelve-String', 2, 3, 4, 12, 32, 0, 6, .68, 4, 'axe'], ['Star Guitar/Twin Star/Berserker Star', 2, 3, 8, 18, 67, 0, 16, .7, 5, 'axe2'], ['Bass Axe/Fretless Bass/Silver Bass', 2, 3, 9, 20, 48, 0, 10, .82, 5, 'axe2', 1], ['Double-Neck/Triple-Neck/Glorious Double-Neck', 2, 3, 20, 42, 88, 0, 22, .9, 6, 'axe2', 1]]),
  ...W('mace', [['Maraca/Drumstick/Mallet', 1, 3, 2, 6, 0, 0, 1, .6, 2, 'mace'], ['Mace/Flanged Mace/Reinforced Mace', 1, 3, 4, 10, 27, 0, 7, .64, 2, 'mace'], ['Morning Star/Jagged Star/Devil Star', 1, 3, 7, 15, 48, 0, 14, .68, 3, 'mace'], ['War Hammer/Battle Hammer/Legendary Mallet', 2, 3, 15, 24, 63, 0, 20, .74, 4, 'hammer'], ['Maul/War Club/Ogre Maul', 2, 4, 24, 38, 79, 0, 18, .95, 6, 'hammer', 1]]),
  ...W('dagger', [['Dagger/Poignard/Bone Knife', 1, 2, 1, 5, 0, 0, 1, .5, 1, 'dagger'], ['Kris/Cinquedea/Fanged Knife', 1, 3, 3, 10, 0, 45, 13, .52, 3, 'dagger']]),
  ...W('wand', [['Baton/Burnt Baton/Polished Baton', 1, 2, 2, 5, 0, 0, 1, .62, 1, 'wand'], ['Yew Baton/Petrified Baton/Ghost Baton', 1, 2, 3, 9, 0, 0, 9, .62, 1, 'wand'], ['Bone Baton/Tomb Baton/Lich Baton', 1, 2, 4, 11, 0, 0, 18, .62, 3, 'wand']]),
  ...W('scepter', [['Hand Mic/Rune Mic/Mighty Mic', 1, 3, 6, 11, 25, 0, 4, .64, 2, 'scepter'], ['Gold Mic/Wireless Mic/Seraph Mic', 1, 3, 9, 17, 47, 0, 15, .66, 4, 'scepter']]),
  ...W('staff', [['Mic Stand/Chrome Stand/Diva Stand', 1, 3, 2, 6, 0, 0, 1, .72, 2, 'staff', 1], ['Boom Stand/Studio Boom/Legend Boom', 1, 4, 4, 13, 0, 0, 8, .72, 4, 'staff', 1], ['Straight Stand/Gothic Stand/Tour Stand', 1, 4, 6, 18, 0, 0, 17, .74, 4, 'staff', 1], ['Headliner Stand/Rune Stand/Archon Stand', 2, 4, 12, 28, 0, 0, 24, .76, 6, 'staff', 1]]),
  ...W('bow', [['Short Bow/Edge Bow/Spider Bow', 2, 3, 2, 5, 0, 15, 1, .6, 3, 'bow', 1], ["Hunter's Bow/Razor Bow/Shadow Bow", 2, 3, 3, 8, 0, 28, 5, .58, 4, 'bow', 1], ['Composite Bow/Double Bow/Great Bow', 2, 3, 5, 11, 25, 35, 12, .64, 4, 'bow', 1], ['Long War Bow/Gothic Bow/Hydra Bow', 2, 4, 6, 18, 50, 65, 20, .68, 6, 'bow', 1]]),
  ...W('xbow', [['Light Crossbow/Arbalest/Pellet Bow', 2, 3, 8, 12, 21, 27, 6, .82, 3, 'xbow', 1], ['Heavy Crossbow/Ballista/Colossus Crossbow', 2, 4, 15, 28, 60, 40, 17, .92, 6, 'xbow', 1]]),
  ...W('spear', [['Spear/War Spear/Hyperion Spear', 2, 4, 3, 13, 0, 20, 1, .68, 3, 'spear', 1], ['Trident/Fuscina/Stygian Pike', 2, 4, 9, 17, 38, 24, 9, .72, 4, 'spear', 1], ['Pike/Lance/War Pike', 2, 4, 15, 50, 90, 45, 21, .88, 6, 'spear', 1]]),
  ...W('polearm', [['Scythe/Battle Scythe/Thresher', 2, 4, 8, 20, 41, 41, 11, .74, 5, 'polearm', 1], ['Halberd/Bec-de-Corbin/Great Poleaxe', 2, 4, 12, 45, 75, 47, 20, .86, 6, 'polearm', 1]]),
  ...A('armor', [['Satin Blouse/Kimono/Dusk Kimono', 2, 3, 8, 11, 12, 1, 2, 'robe'], ['Suede Vest/Snakeskin Vest/Wyrm Vest', 2, 3, 14, 17, 15, 3, 2, 'armor0'], ['Studded Jacket/Fringe Jacket/Beetle Jacket', 2, 3, 32, 35, 27, 8, 2, 'armor0'], ['Sequin Mail/Mirror Mail/Diamond Mail', 2, 3, 45, 48, 36, 11, 3, 'armor1'], ['Medallion Mail/Mesh Shirt/Boneweave', 2, 3, 72, 75, 48, 15, 3, 'armor1'], ['Gold Lamé Plate/Lamé Cuirass/Grand Lamé', 2, 3, 65, 68, 30, 18, 3, 'armor1'], ['Jumpsuit/Star Jumpsuit/Archon Jumpsuit', 2, 3, 90, 107, 41, 25, 3, 'armor2'], ['Caped Jumpsuit/Chaos Jumpsuit/Shadow Jumpsuit', 2, 3, 150, 161, 80, 28, 4, 'armor2']]),
  ...A('helm', [['Beret/Bucket Hat/Peaked Cap', 2, 2, 3, 5, 0, 1, 2, 'helm0'], ['Headband/Sweatband/Hydra Band', 2, 2, 8, 11, 15, 5, 2, 'helm0'], ['Horned Helm/Casque/Armet', 2, 2, 15, 18, 26, 11, 2, 'helm1'], ['Star Shades/Mirror Shades/Giant Shades', 2, 2, 23, 26, 41, 15, 2, 'helm1'], ['Stage Mask/Death Mask/Demon Mask', 2, 2, 9, 27, 23, 19, 3, 'helm2'], ['Crown/Grand Crown/Corona', 2, 2, 25, 45, 55, 22, 3, 'crown']]),
  ...A('shield', [['Buckler/Defender/Heater', 2, 2, 4, 6, 12, 1, 1, 'shield0', 5], ['Small Shield/Round Shield/Luna', 2, 2, 8, 10, 22, 5, 2, 'shield0', 10], ['Large Shield/Scutum/Hyperion', 2, 3, 12, 14, 34, 11, 3, 'shield1', 12], ['Bone Shield/Grim Shield/Troll Nest', 2, 3, 10, 30, 25, 19, 2, 'skullshield', 20], ['Star Shield/Pavise/Monarch', 2, 3, 26, 36, 60, 24, 4, 'shield2', 18]]),
  ...A('gloves', [['Satin Gloves/Velvet Gloves/Bramble Mitts', 2, 2, 2, 3, 0, 3, 0, 'gloves0'], ['Heavy Gloves/Sharkskin Gloves/Vampirebone Gloves', 2, 2, 5, 6, 0, 7, 0, 'gloves0'], ['Chain Gloves/Heavy Bracers/Vambraces', 2, 2, 8, 9, 25, 12, 0, 'gloves1'], ['Gauntlets/War Gauntlets/Ogre Gauntlets', 2, 2, 12, 15, 60, 27, 0, 'gloves2']]),
  ...A('boots', [['Dance Shoes/Velvet Shoes/Wyrmhide Shoes', 2, 2, 2, 3, 0, 3, 0, 'boots0'], ['Clogs/Sharkskin Clogs/Beetleshell Clogs', 2, 2, 5, 6, 18, 7, 0, 'boots0'], ['Knee Boots/Silver Knee Boots/Boneweave Knee Boots', 2, 2, 8, 9, 30, 12, 0, 'boots1'], ['Platform Boots/War Platforms/Myrmidon Platforms', 2, 2, 12, 15, 60, 27, 0, 'boots2']]),
  ...A('belt', [['Satin Sash/Velvet Sash/Spiderweb Sash', 2, 1, 2, 2, 0, 3, 0, 'belt0'], ['Light Belt/Sharkskin Belt/Vampirefang Belt', 2, 1, 3, 3, 0, 7, 0, 'belt0'], ['Belt/Mesh Belt/Mithril Coil', 2, 1, 5, 5, 25, 12, 0, 'belt1'], ['Star Girdle/War Belt/Colossus Girdle', 2, 1, 8, 11, 60, 27, 0, 'belt2']]),
];
export const WEAPONS = new Set(['sword', 'axe', 'mace', 'dagger', 'wand', 'scepter', 'staff', 'bow', 'xbow', 'spear', 'polearm']);
export const ARMORS = new Set(['armor', 'helm', 'shield', 'gloves', 'boots', 'belt']);
export const BASE = {};
for (const r of RAW) for (let t = 0; t < 3; t++) {
  const k = [1, 1.75, 2.9][t], b = { ...r, id: r.cls + r.idx + (t ? 'xe'[t - 1] : ''), n: r.names[t], tier: t, lvl: t ? Math.round([0, 31, 54][t] + r.lvl * [1, .75, 1.1][t]) : r.lvl, norm: r.cls + r.idx };
  if (WEAPONS.has(r.cls)) { b.dmin = Math.round(r.dmin * k + t * 2); b.dmax = Math.round(r.dmax * k + t * 4); }
  else { b.amin = Math.round(r.amin * [1, 1.6, 2][t] + [0, 28, 72][t] * (r.cls === 'armor' ? 2.6 : .55)); b.amax = Math.round(r.amax * [1, 1.8, 2.3][t] + [0, 32, 84][t] * (r.cls === 'armor' ? 2.6 : .55)); }
  b.str = Math.round(r.str * [1, 1.25, 1.6][t] + (r.str ? t * 12 : 0)); b.dex = Math.round((r.dex || 0) * [1, 1.2, 1.5][t] + (r.dex ? t * 8 : 0));
  b.req = Math.max(0, Math.round(b.lvl * [.75, .8, .82][t]) - (t ? 0 : 1)); BASE[b.id] = b;
}
const misc = (id, n, w, h, icon, o = {}) => (BASE[id] = { id, n, w, h, icon, cls: o.cls || 'misc', lvl: o.lvl || 1, req: o.req || 0, tier: 0, norm: id, ...o });
misc('ring', 'Ring', 1, 1, 'ring0', { cls: 'ring', lvl: 1 }); misc('amulet', 'Amulet', 1, 1, 'amu0', { cls: 'amulet', lvl: 3 }); misc('jewel', 'Rhinestone', 1, 1, 'jewel', { cls: 'jewel', lvl: 12 });
misc('charm0', 'Pin Badge', 1, 1, 'charm0', { cls: 'charm', lvl: 3 }); misc('charm1', 'Backstage Pass', 1, 2, 'charm1', { cls: 'charm', lvl: 8 }); misc('charm2', 'Tour Medallion', 1, 3, 'charm2', { cls: 'charm', lvl: 14 });
const HP = [30, 60, 110, 190, 320], MP = [25, 50, 90, 160, 260], PN = ['Minor', 'Light', '', 'Greater', 'Super'];
for (let i = 0; i < 5; i++) { misc('hp' + i, `${PN[i]} Healing Potion`.trim(), 1, 1, i < 2 ? 'hps' : 'hp', { cls: 'potion', heal: HP[i], lvl: 1 + i * 9, cost: [20, 60, 140, 320, 600][i], ptype: 'hp' }); misc('mp' + i, `${PN[i]} Mana Potion`.trim(), 1, 1, i < 2 ? 'mps' : 'mp', { cls: 'potion', mana: MP[i], lvl: 1 + i * 9, cost: [25, 75, 170, 380, 700][i], ptype: 'mp' }); }
misc('rj0', 'Rejuvenation Potion', 1, 1, 'rjs', { cls: 'potion', rejuv: 35, lvl: 5, cost: 400, ptype: 'rj' }); misc('rj1', 'Full Rejuvenation Potion', 1, 1, 'rj', { cls: 'potion', rejuv: 100, lvl: 30, cost: 1200, ptype: 'rj' });
misc('st', 'Stamina Potion', 1, 1, 'sts', { cls: 'potion', stamp: 1, lvl: 1, cost: 15, ptype: 'st' }); misc('ad', 'Antidote', 1, 1, 'ads', { cls: 'potion', antidote: 1, lvl: 1, cost: 20, ptype: 'ad' });
misc('stp', 'Curtain Call Scroll', 1, 1, 'scroll_tp', { cls: 'scroll', cost: 80 }); misc('sid', 'Liner Notes Scroll', 1, 1, 'scroll_id', { cls: 'scroll', cost: 80 });
misc('ttp', 'Tome of Curtain Calls', 1, 2, 'tome_tp', { cls: 'tome', cost: 400 }); misc('tid', 'Tome of Liner Notes', 1, 2, 'tome_id', { cls: 'tome', cost: 200 });
misc('key', 'Star Key', 1, 1, 'key', { cls: 'key', cost: 45, stack: 12 }); misc('gold', 'Gold', 1, 1, 'gold', { cls: 'gold' });
misc('mixer', 'The Mixing Desk', 2, 2, 'mixer', { cls: 'quest' }); misc('hubcap', 'Dungaree Button', 1, 1, 'shard', { cls: 'quest', cost: 1 }); misc('respec', 'Token of Reinvention', 1, 1, 'orb', { cls: 'quest', cost: 50000 });

// ---- gems ("sequins"): quality 0..4; effects in weapon / armor+helm / shield ----
export const GEMQ = ['Chipped', 'Flawed', '', 'Flawless', 'Perfect'];
const G5 = (s, v) => v.map(x => s.replace(/#/g, x));
export const GEMS = {
  ruby: ['Ruby Sequin', G5('fdmg:#', ['3-5', '5-9', '9-15', '12-20', '18-24']), G5('life:#', [10, 17, 24, 31, 38]), G5('rf:#', [12, 16, 22, 28, 40])],
  sapphire: ['Sapphire Sequin', G5('cdmg:#', ['1-3', '3-6', '5-9', '8-14', '12-18']), G5('mana:#', [10, 17, 24, 31, 38]), G5('rc:#', [12, 16, 22, 28, 40])],
  topaz: ['Topaz Sequin', G5('ldmg:#', ['1-8', '1-14', '1-22', '1-30', '1-44']), G5('mf:#', [9, 13, 16, 20, 24]), G5('rl:#', [12, 16, 22, 28, 40])],
  emerald: ['Emerald Sequin', G5('pdmg:#', [12, 24, 45, 80, 120]), G5('dex:#', [3, 4, 6, 8, 10]), G5('rp:#', [12, 16, 22, 28, 40])],
  amethyst: ['Amethyst Sequin', G5('ar:#', [40, 60, 80, 100, 150]), G5('str:#', [3, 4, 6, 8, 10]), G5('def:#', [8, 12, 18, 24, 30])],
  diamond: ['Diamond Sequin', G5('undead:#', [28, 34, 44, 54, 68]), G5('ar:#', [20, 40, 60, 80, 100]), G5('ra:#', [6, 8, 11, 14, 19])],
  onyx: ['Onyx Sequin', ['ll:2 ml:1', 'll:2 ml:2', 'll:3 ml:2', 'll:3 ml:3', 'll:4 ml:3'], G5('lifereg:# manareg:8', [2, 3, 3, 4, 5]), G5('thorns:#', [4, 8, 12, 16, 20])],
};
for (const g in GEMS) for (let q = 0; q < 5; q++) misc(g + q, `${GEMQ[q]} ${GEMS[g][0]}`.trim(), 1, 1, g + q, { cls: 'gem', gem: g, q, lvl: [1, 6, 14, 26, 99][q], req: [1, 5, 12, 15, 18][q], cost: [50, 150, 500, 1500, 5000][q] });
// ---- the seventeen tones: [name, req level, weapon, armor/helm, shield] ----
export const TONES = [
  ['Ut', 11, 'ar:50 light:1', 'def:15', 'block:7'], ['Re', 11, 'mak:2', 'mak:2', 'mak:2'], ['Mi', 13, 'pdmg:40', 'rp:30', 'rp:35'], ['Fa', 15, 'fdmg:5-30', 'rf:30', 'rf:35'], ['Sol', 17, 'dmin:9', 'dr:7', 'dr:7'], ['La', 19, 'ldmg:1-50', 'rl:30', 'rl:35'], ['Ti', 21, 'cdmg:3-14', 'rc:30', 'rc:35'],
  ['Dur', 25, 'll:7', 'lifereg:7', 'lifereg:7'], ['Moll', 29, 'ias:20', 'fhr:20', 'block:20'], ['Kvint', 35, 'dex:10', 'dex:10', 'dex:10'], ['Triton', 39, 'ed:50', 'edef:30', 'edef:30'], ['Sus', 43, 'mf:30', 'mf:30', 'mf:25'], ['Septim', 47, 'ow:25', 'ra:15', 'ra:22'],
  ['Forte', 51, 'cb:20', 'pdr:8', 'pdr:8'], ['Oktav', 57, 'ds:20', 'maxres:3', 'maxres:3'], ['Klang', 63, 'freeze:3', 'cbf:1', 'cbf:1'], ['Sjutton', 69, 'indestr:1 allsk:1', 'indestr:1 allsk:1', 'indestr:1 allsk:1'],
];
TONES.forEach((t, i) => misc('tone' + i, `${t[0]} Tone`, 1, 1, 'tone' + i, { cls: 'tone', tone: i, lvl: [6, 8, 11, 13, 16, 19, 22, 27, 33, 39, 45, 52, 58, 64, 70, 75, 80][i], req: t[1], cost: 300 * (i + 1) * (i + 1) }));
// ---- chords: play the tones in order in a plain socketed base ----
const Ch = (n, seq, on, mods) => ({ n, seq: seq.split(' ').map(x => TONES.findIndex(t => t[0] === x)), on: on.split(' '), mods });
export const CHORDS = [
  Ch('Warm-Up', 'Ut Re', 'sword axe mace scepter dagger spear polearm', 'ed:60 ar:80 ias:15 lifereg:4 dmin:4 fhr:10'), Ch('Soundcheck', 'Re Mi', 'helm', 'allsk:1 mana:30 manareg:25 light:2 ra:10'),
  Ch('Lantern Song', 'Ut Fa', 'armor', 'frw:20 fhr:25 life:30 rf:20 edef:50'), Ch('Kindling', 'Fa Re Fa', 'staff wand scepter', 'allsk:1 fdp:20 t_mag0:2 fcr:20 fdmg:10-25 mana:40'), Ch('Quiet Water', 'Ti Re Ut', 'staff wand', 'allsk:1 cdp:20 t_mag1:2 fcr:20 rc:20 mana:45'),
  Ch('Footbridge', 'Mi Ut', 'helm armor', 'life:25 frw:10 ra:8'), Ch('Marching Tune', 'Sol La', 'shield', 'ra:18 fhr:20 block:15 fcr:10 life:30'), Ch('Open Strings', 'La Sol Mi', 'bow xbow', 'ed:110 ias:20 pierce:25 sk_val:1 ar:120'),
  Ch('Wolf Interval', 'Sol Ti Mi', 'axe mace sword polearm', 'ed:130 cb:15 ow:20 ias:15 str:10'), Ch('Lullaby', 'Ti Dur', 'helm', 'll:4 ml:4 life:40 dr:5 allsk:1'), Ch('Chain Gang', 'Dur La Fa', 'mace axe sword spear polearm', 'ed:160 ias:20 str:15 fdmg:20-45 lak:6'),
  Ch('Stained Glass', 'Moll Re Ti', 'armor', 'allsk:2 fcr:25 ra:35 mana:40 edef:75'), Ch('Company', 'Dur Moll Sol', 'armor', 'allsk:2 ra:25 lifep:8 frw:20 mindmg:35 minhp:25 edef:80'), Ch('Undertow', 'Mi Moll Mi', 'wand scepter dagger', 'sk_ben:2 pdp:25 mindmg:25 fcr:25 life:35'),
  Ch('White Nights', 'Kvint Ti Moll', 'staff wand scepter', 'allsk:2 fcr:35 cdp:25 epierce:8 mana:70'), Ch('Hall of Echoes', 'Kvint Dur Re Ut', 'sword scepter mace', 'allsk:2 fcr:30 ra:40 vit:20 mana:80'), Ch('Iron Rhythm', 'Triton Sol Kvint', 'axe mace sword polearm spear', 'ed:210 ias:30 cb:25 ds:20 ar:200'),
  Ch('Golden Record', 'Sus Kvint La', 'helm armor shield', 'mf:60 gf:80 allsk:1 ra:20 life:40'), Ch('Northern Lights', 'Septim Triton Moll', 'bow xbow spear', 'ed:220 ias:35 cdmg:40-90 ldmg:1-160 sk_val:2 pierce:33 ds:20'), Ch('Mirror Dance', 'Septim Kvint Moll Sus', 'armor', 'allsk:2 frw:35 ra:45 str:15 maxres:3 edef:120 dtm:10'),
  Ch('Last Waltz', 'Forte Dur Triton', 'polearm spear sword axe', 'ed:280 ll:9 cb:30 ow:30 ias:35 lifereg:10 dex:15'), Ch('Standing Ovation', 'Oktav Septim Dur', 'shield', 'allsk:2 ra:50 block:30 life:80 fcr:25 maxres:4'), Ch('Wall of Voices', 'Klang Forte Septim Kvint', 'mace axe scepter staff', 'ed:300 allsk:3 cb:35 fcr:35 ias:35 ra:30 lifep:12'),
  Ch('Seventeen', 'Sjutton Oktav Forte Sus', 'sword axe mace staff bow spear polearm scepter', 'ed:317 allsk:3 ias:40 fcr:40 ds:35 epierce:17 mf:117 ll:8'), Ch('The Whole Show', 'Sjutton Klang Oktav', 'armor helm', 'allsk:3 ra:65 lifep:17 frw:30 cbf:1 pdr:12 mf:50'),
];
export const CHORD_ID = Object.fromEntries(CHORDS.map(c => [c.seq.join(','), c]));

// ---- affixes: [group, where, stat, tiers [ilvl, name, lo, hi], prefix?] ----
const all = 'weapon armor jewelry charm jewel', w = 'weapon jewel', am = 'armors';
const P = (g, on, st, tiers) => tiers.map(t => ({ g, on: on.split(' '), st, lvl: t[0], n: t[1], lo: t[2], hi: t[3], pre: true }));
const F = (g, on, st, tiers) => tiers.map(t => ({ g, on: on.split(' '), st, lvl: t[0], n: 'of ' + t[1], lo: t[2], hi: t[3], pre: false }));
export const AFFIX = [
  ...P('ed', 'weapon jewel', 'ed', [[1, 'Loud', 10, 20], [5, 'Brash', 21, 30], [8, 'Keen', 31, 40], [14, 'Fierce', 41, 50], [20, 'Merciless', 51, 65], [30, 'Savage', 66, 80], [40, 'Ruthless', 81, 110], [55, 'Showstopping', 111, 160], [70, 'Legendary', 161, 230]]),
  ...P('ar', 'weapon ring amulet charm gloves', 'ar', [[1, 'Bronze', 10, 20], [8, 'Iron', 21, 40], [14, 'Steel', 41, 70], [24, 'Silver', 71, 110], [36, 'Gold', 111, 170], [52, 'Platinum', 171, 260]]),
  ...P('edef', am, 'edef', [[1, 'Sturdy', 10, 20], [8, 'Strong', 21, 35], [16, 'Padded', 36, 50], [26, 'Plated', 51, 70], [40, 'Blessed', 71, 100], [58, 'Hallowed', 101, 140]]),
  ...P('ra', 'shield amulet ring armor charm', 'ra', [[8, 'Shimmering', 3, 7], [20, 'Rainbow', 8, 12], [34, 'Scintillating', 13, 16], [50, 'Prismatic', 17, 22], [65, 'Mirrored', 23, 30]]),
  ...P('rf', 'armors ring amulet charm jewel', 'rf', [[1, 'Crimson', 5, 10], [10, 'Russet', 11, 20], [24, 'Garnet', 21, 30], [42, 'Ruby', 31, 40]]), ...P('rc', 'armors ring amulet charm jewel', 'rc', [[1, 'Azure', 5, 10], [10, 'Lapis', 11, 20], [24, 'Cobalt', 21, 30], [42, 'Sapphire', 31, 40]]),
  ...P('rl', 'armors ring amulet charm jewel', 'rl', [[1, 'Ochre', 5, 10], [10, 'Tangerine', 11, 20], [24, 'Coral', 21, 30], [42, 'Amber', 31, 40]]), ...P('rp', 'armors ring amulet charm jewel', 'rp', [[1, 'Beryl', 5, 10], [10, 'Viridian', 11, 20], [24, 'Jade', 21, 30], [42, 'Emerald', 31, 40]]),
  ...P('mana', 'ring amulet helm wand staff scepter charm', 'mana', [[1, "Lizard's", 5, 12], [9, "Snake's", 13, 22], [20, "Serpent's", 23, 36], [35, "Drake's", 37, 60], [52, "Wyrm's", 61, 100]]),
  ...P('mfp', 'ring amulet boots gloves helm charm', 'mf', [[10, 'Lucky', 5, 10], [25, 'Fortuitous', 11, 17], [45, 'Charmed', 18, 28]]),
  ...P('allsk', 'amulet', 'allsk', [[45, 'Starlit', 1, 1], [75, 'Headlining', 2, 2]]),
  ...['mag', 'bea', 'ben', 'val'].flatMap((c, i) => P('allsk', 'amulet helm ' + ['staff', 'axe sword mace', 'wand', 'bow spear'][i], 'sk_' + c, [[15, ["Magnetha's", "Bearon's", "Bengrave's", "Valfrida's"][i], 1, 1], [50, ['Stormsinging', 'Roaring', 'Grave', 'Valkyrie'][i], 2, 2]])),
  ...['mag', 'bea', 'ben', 'val'].flatMap((c, i) => [0, 1, 2].flatMap(t => P('allsk', ['staff', 'axe sword mace', 'wand', 'bow spear'][i] + ' amulet charm2', `t_${c}${t}`, [[6, [['Glittered', 'Wistful', 'Mirrored'], ['Riffing', 'Reeling', 'Rousing'], ['Rehearsed', 'Tuned', 'Distorted'], ['Strung', 'Tailored', 'Soaring']][i][t], 1, 1], [28, [['Dazzling', 'Heartbroken', 'Strobing'], ['Shredding', 'Whirling', 'Deafening'], ['Sold-Out', 'Virtuoso', 'Mastered'], ['Resonant', 'Couture', 'Glass-Breaking']][i][t], 2, 2]]))),
  ...P('fd', 'weapon ring gloves charm', 'fdmg', [[4, 'Fiery', 3, 6], [18, 'Smoking', 7, 14], [36, 'Scorching', 15, 30], [60, 'Infernal', 31, 70]]), ...P('ldm', 'weapon ring gloves charm', 'ldmg', [[4, 'Static', 4, 9], [18, 'Buzzing', 10, 22], [36, 'Arcing', 23, 48], [60, 'Thunderous', 49, 110]]),
  ...P('stam', 'boots belt', 'stam', [[1, "Runner's", 5, 15], [15, "Harrier's", 16, 40]]), ...P('dmaxp', 'weapon charm ring', 'dmin', [[6, 'Weighted', 1, 3], [24, 'Leaden', 4, 8], [50, 'Crushing', 9, 16]]),
  ...F('str', all, 'str', [[1, 'Strength', 1, 3], [9, 'Might', 4, 6], [20, 'the Ox', 7, 10], [36, 'the Giant', 11, 16], [56, 'the Titan', 17, 25]]), ...F('dex', all, 'dex', [[1, 'Dexterity', 1, 3], [9, 'Skill', 4, 6], [20, 'Accuracy', 7, 10], [36, 'Precision', 11, 16], [56, 'Perfection', 17, 25]]),
  ...F('ene', all, 'ene', [[1, 'Energy', 1, 3], [9, 'the Mind', 4, 6], [20, 'Brilliance', 7, 10], [36, 'Wit', 11, 16], [56, 'the Muse', 17, 25]]), ...F('life', all, 'life', [[1, 'the Fox', 4, 9], [9, 'the Wolf', 10, 18], [20, 'the Bear', 19, 30], [36, 'the Mammoth', 31, 48], [56, 'the Whale', 49, 85]]),
  ...F('ias', 'weapon gloves jewel', 'ias', [[6, 'Readiness', 10, 10], [18, 'Haste', 15, 20], [36, 'Quickness', 25, 30], [58, 'Presto', 35, 40]]), ...F('fcr', 'wand staff ring amulet scepter helm', 'fcr', [[12, 'the Apprentice', 10, 10], [34, 'the Magus', 15, 20]]),
  ...F('fhr', 'armors charm', 'fhr', [[5, 'Balance', 10, 10], [20, 'Equilibrium', 17, 17], [38, 'Stability', 24, 30]]), ...F('frw', 'boots charm2', 'frw', [[4, 'Pacing', 10, 10], [18, 'Speed', 20, 20], [38, 'the Negative Split', 30, 30], [60, 'the Ultra', 40, 40]]),
  ...F('ll', 'weapon ring gloves', 'll', [[14, 'the Leech', 3, 5], [38, 'the Bat', 6, 7], [60, 'the Vampire', 8, 9]]), ...F('ml', 'weapon ring', 'ml', [[14, 'the Moth', 3, 4], [38, 'the Wraith', 5, 6]]),
  ...F('mf', 'ring amulet boots charm belt', 'mf', [[8, 'Chance', 5, 12], [26, 'Fortune', 13, 24], [50, 'the Jackpot', 25, 35]]), ...F('gf', 'ring amulet gloves boots belt charm', 'gf', [[1, 'Pennies', 15, 30], [18, 'Wealth', 40, 70], [40, 'Royalties', 80, 120]]),
  ...F('lr', 'armors ring amulet', 'lifereg', [[4, 'Regrowth', 2, 4], [24, 'Renewal', 5, 8], [48, 'Revival', 9, 14]]), ...F('dr', 'armors', 'dr', [[8, 'Health', 1, 2], [24, 'Protection', 3, 5], [48, 'Absorption', 6, 10]]), ...F('thorn', 'armors', 'thorns', [[4, 'Thorns', 2, 5], [24, 'Spikes', 6, 14], [48, 'Razors', 15, 40]]),
  ...F('cd', 'weapon ring charm', 'cdmg', [[4, 'Frost', 2, 4], [18, 'Ice', 5, 10], [36, 'the Glacier', 11, 24], [60, 'Midwinter', 25, 55]]), ...F('pd', 'weapon charm', 'pdmg', [[4, 'Blight', 8, 16], [20, 'Venom', 20, 45], [40, 'Pestilence', 50, 110], [60, 'Plague', 120, 260]]),
  ...F('light', 'helm amulet ring', 'light', [[1, 'Light', 1, 1], [10, 'the Spotlight', 2, 3]]), ...F('block', 'shield', 'block', [[4, 'Blocking', 10, 15], [20, 'Deflecting', 16, 25]]), ...F('ds', 'gloves weapon', 'ds', [[24, 'Slaying', 5, 10], [50, 'Butchery', 11, 20]]), ...F('cb', 'weapon gloves', 'cb', [[30, 'Crushing', 5, 10], [55, 'Shattering', 11, 20]]), ...F('mdr', 'armors amulet ring', 'mdr', [[7, 'Warding', 1, 2], [26, 'the Sentinel', 3, 5]]), ...F('mak', 'weapon belt', 'mak', [[8, 'the Encore', 1, 3], [32, 'the Curtain', 4, 7]]),
];
export const RARE1 = 'Velvet Glitter Doom Storm Raven Bone Ghost Star Amber Grim Plague Mirror Thunder Silver Dread Winter Blood Chrome Satin Rune Shadow Neon Viper Fell Honey Midnight Copper Hollow Moon Wolf'.split(' ');
export const RARE2 = { weapon: 'Edge Bite Song Fang Scratch Verdict Roar Chorus Splitter Hook Riff Needle Reaver Tempo'.split(' '), armor: 'Shroud Jacket Coat Suit Hide Shell Wrap Mantle'.split(' '), helm: 'Crown Visor Brow Cowl Halo Mane'.split(' '), shield: 'Guard Ward Mirror Tower Emblem'.split(' '), gloves: 'Grip Clutch Fingers Claps Hold'.split(' '), boots: 'Stride Heels Track Stomp Shuffle Platforms'.split(' '), belt: 'Clasp Cord Buckle Lash Strap'.split(' '), jewelry: 'Loop Spiral Gem Whorl Turn Token Knot Noose Eye'.split(' ') };

// ---- uniques: base | name | ilvl | mods ----
const UQ = `
sword0|Opening Number|4|ed:50-70 ias:20 ar:30 life:15
sword1|The Cutaway|9|ed:60-80 ow:25 ds:10 dex:10 frw:10
sword2|Silver Tongue|16|ed:80-110 ldmg:1-30 fcr:20 allsk:1 mana:25
sword3|Kingmaker's Cue|24|ed:100-130 ias:20 str:10 ra:15 gf:80
sword4|Slow Burn|12|ed:70-100 fdmg:8-20 rf:25 str:8
sword5|The Long Goodbye|26|ed:140-180 ll:6 life:40 cb:15
sword2x|Northern Star|45|ed:140-170 allsk:1 ias:30 cdmg:20-45 light:3 ra:15
sword5x|Heavy Rotation|52|ed:170-220 ias:20 ll:7 str:20 cb:25
sword3e|Encore's Edge|68|ed:200-240 allsk:2 ias:30 ds:25 ll:7 all:10
sword5e|Straw Goat's Horn|74|ed:230-290 ias:30 cb:35 ow:30 lifep:10 demon:60
axe0|Three Chords|4|ed:50-70 str:5 ias:15 stam:20
axe1|Splinter Group|9|ed:60-90 dmax:8 ow:20 dex:8
axe2|The Winning Entry|20|ed:90-120 cb:20 ias:20 rf:20
axe4|Timberfall|26|ed:140-180 cb:25 str:15 knock:1
axe2x|Hairline Fracture|48|ed:150-190 ias:30 ds:20 ll:6
axe2e|Star of the Show|71|ed:220-270 ias:40 sk_bea:2 cb:25 ll:6 ra:20
axe4e|Avalanche Choir|76|ed:250-310 cdmg:60-140 cb:40 str:25 ias:20
mace0|Sleigh Bell|4|ed:50-60 ias:20 ar:40 undead:30
mace1|Tambourine|10|ed:60-90 ias:20 light:2 fhr:15 mana:15
mace3|Kick Drum|24|ed:110-150 cb:25 knock:1 str:12
mace4|Wrecking Ball|24|ed:130-170 cb:30 vit:15 dr:6
mace3x|Thunderclap|50|ed:150-200 ldmg:1-160 ias:20 cb:25 rl:30
mace4e|The Last Word|75|ed:260-320 cb:50 ow:25 str:30 lifep:8 slow:20
dagger0|Whisper|5|ed:60-80 pdmg:20 ias:20 dex:6
dagger1x|Critic's Quill|46|ed:140-180 sk_ben:1 pdp:20 ds:25 fcr:20 mdmg:15-40
wand0|Tuning Fork|5|sk_ben:1 mana:20 fcr:20 light:1
wand1|Batonne|14|sk_ben:1 fcr:20 mindmg:20 minhp:20 mana:30
wand2|The Conductor|24|sk_ben:2 fcr:30 ene:12 mindmg:25 life:30
wand2x|Requiem|48|sk_ben:2 fcr:30 pdp:20 mindmg:35 minhp:30 mana:50
wand2e|Silent Partner|70|sk_ben:3 fcr:40 mindmg:50 minhp:40 pdp:30 epierce:12 life:50
scepter0|Master of Ceremonies|8|ed:50-80 allsk:1 light:2 ra:8
scepter1x|Gavel of the Hall|50|ed:150-200 allsk:2 fcr:20 cb:20 ra:20
staff0|Advent Candle|5|t_mag0:1 fdp:10 mana:20 fcr:20
staff1|Coldwater Cane|13|t_mag1:2 cdp:12 mana:35 fcr:20 rc:20
staff2|Lightning Rod|22|t_mag2:2 ldp:15 fcr:30 rl:30 mana:40
staff3x|Follow Spot|50|sk_mag:2 fcr:50 epierce:8 mana:80 ene:20
staff3e|Prima Donna|72|sk_mag:3 fcr:60 epierce:15 mana:120 lifep:8 ra:20
bow0|First String|4|ed:50-70 dex:5 ias:10 dmax:3
bow1|Plucked Raven|10|ed:60-90 ias:20 pierce:20 ar:50
bow2|Harpstring|18|ed:80-120 ias:20 cdmg:5-15 dex:12 t_val0:1
bow3x|Aurora|51|ed:150-200 ias:30 cdmg:20-50 pierce:33 sk_val:1 dex:15
bow3e|Standing Wave|73|ed:200-260 ias:40 sk_val:2 pierce:50 ll:6 dex:25 ds:20
xbow0|Twelve Points|10|ed:80-110 knock:1 str:10 dr:3
xbow1x|Ballad|49|ed:190-240 pierce:50 fdmg:30-80 ow:25
spear0|Mic Stand|6|ed:60-80 ias:20 ar:50 t_val2:1
spear1|Three-Part Harmony|14|ed:80-110 fdmg:3-10 cdmg:3-10 ldmg:1-20 dex:10
spear2x|Skewer of Reviews|52|ed:180-230 ias:30 ow:30 sk_val:1 ll:6
spear2e|Spear of the North|74|ed:240-300 ias:30 sk_val:2 ldmg:1-250 ll:7 dex:20
polearm0|Interval Act|13|ed:80-110 pdmg:40 ll:5 str:8
polearm1x|Curtain Hook|51|ed:180-230 ll:8 ias:20 ow:25 vit:15
polearm1e|Harvest Festival|75|ed:260-310 ll:9 cb:30 ias:30 ds:20 vit:25
armor0|Alley Cat Tunic|5|edef:60-80 life:20 lifereg:5 ra:8
armor1|Satin Knickerbockers|9|edef:70-90 frw:10 fhr:20 stam:40 dr:3
armor2|Fringe Benefits|14|edef:80-110 dex:10 ias:10 rl:25 frw:10
armor3|Medallion Man|18|edef:90-120 str:10 thorns:12 pdr:5
armor5|Sequined Heart|24|edef:90-120 allsk:1 life:40 ra:15
armor7|String of Fairy Lights|34|edef:110-150 ra:25 light:4 pdr:10 str:15
armor3x|Snakeskin Serenade|46|edef:120-150 dtm:15 ra:30 mdr:10 vit:15
armor6x|Diva's Demand|54|edef:130-160 allsk:2 ra:25 str:20 mf:30
armor6e|The Deductible Jumpsuit|72|edef:150-190 allsk:2 fcr:20 ra:40 all:15 frw:20
armor7e|Immovable Baritone|77|edef:180-230 pdr:25 lifep:12 str:30 vit:20 cbf:1
helm0|The Little General's Hat|5|edef:50 mana:20 ene:6 fhr:10
helm1|Skull Session|10|edef:60-90 ml:4 undead:40 life:15
helm2|Horned Refrain|16|edef:70-100 str:8 ar:80 fhr:20 dr:4
helm4|Stage Mask|24|edef:60-90 allsk:1 fcr:10 ra:12
helm0x|Blue Eyeshadow|48|edef:120 allsk:1 mf:40 life:40 mana:40
helm0e|Harlequin's Afro|69|edef:140 allsk:2 mf:50 pdr:10 lpl2:3 all:2
helm5e|Crown of Curtains|76|edef:150-190 allsk:2 maxres:4 lifep:10 ds:15 ra:20
shield0|Paper Plate, Unsmashed|5|edef:50-70 block:15 str:5 dr:2
shield2|Tinned Mackerel|15|edef:70-100 block:20 ra:15 mana:20
shield3|Skullduggery|24|edef:60-90 sk_ben:1 ra:15 mana:30 block:15
shield4x|Disco Ball Bulwark|54|edef:120-160 ra:30 block:25 light:4 thorns:40
shield4e|Hall of Mirrors|74|edef:140-180 allsk:1 ra:45 block:30 maxres:3 mdr:12
gloves0|Jazz Hands|6|edef:40 ias:20 dex:6 light:1
gloves1|Clap Track|12|edef:50-70 ias:15 cb:8 fhr:15
gloves2|Frostfingers|20|edef:60-80 cdp:10 cdmg:5-15 mana:25 rc:30
gloves0x|Sticky Fingers|46|edef:80 mf:30 gf:100 ias:20 dex:10
gloves3x|Hands of Stone|53|edef:100 ias:20 ll:6 str:15 cb:15
gloves3e|Applause|72|edef:130 ias:20 sk_val:1 sk_bea:1 ll:5 ds:15 cb:10
boots0|Dancing Shoes|6|edef:40 frw:20 dex:8 stam:30
boots1|Trail Shoes of the Ultra|14|edef:60 frw:30 stam:173 lifereg:5 rc:15
boots2|Silver Platforms|20|edef:60-80 frw:20 ra:10 life:25
boots0x|Night Bus|46|edef:90 frw:30 mf:25 life:40 rf:25
boots3x|Platforms of Doom|54|edef:120 frw:30 cb:20 str:20 ra:12
boots3e|Seventeen-Inch Platforms|73|edef:140 frw:40 ra:20 all:12 mf:30
belt0|Fanny Pack|6|edef:40 life:15 mak:3 gf:40
belt1|Bow Tie|12|edef:50 fcr:10 mana:25 rl:15
belt2|Cummerbund|20|edef:60-90 life:35 fhr:20 str:8
belt0e|Spidersilk Sash|70|edef:100 allsk:1 fcr:20 manap:10 life:40
belt3e|Belt of the Big Finish|75|edef:150 pdr:15 vit:25 lifep:8 fhr:24
ring|Swapped Wedding Ring|12|life:20 mana:20 mf:12 lifereg:3
ring|Platinum Single|28|fcr:10 mana:40 allsk:1 ene:8
ring|Snow Angel|42|cbf:1 dex:15 ar:180 mana:35
ring|Vampire's Vinyl|52|ll:7 ml:4 str:12 life:30
ring|Ring of the Rolling Hills|62|allsk:1 lifep:5 ll:4 manap:5
ring|The Seventeenth Ring|74|allsk:1 mf:17 all:17 ra:17
amulet|Backstage Key|10|ra:8 mf:15 frw:5 light:2
amulet|Star Sign|24|allsk:1 ra:12 all:5
amulet|Conductor's Eye|44|allsk:1 fcr:15 ene:15 mana:50
amulet|Heart of the Hall|58|allsk:2 lifep:6 ra:20 mdr:8
amulet|Center Stage|72|allsk:2 ra:28 all:8 lpl2:2 manap:8
jewel|Facet of the Mirror|50|epierce:4 fdp:4 cdp:4 ldp:4 pdp:4
charm0|The Glitterfly|78|allsk:1 all:15 ra:15 xp:7
charm2|The Seventeen Medal|80|mf:30 gf:80 all:10 ra:10`;
export const UNIQUES = UQ.trim().split('\n').map(l => { const [base, n, lvl, mods] = l.split('|'); return { base, n, lvl: +lvl, mods }; });
// ---- sets ----
const St = (n, lvl, items, partial, full) => ({ n, lvl, items: items.map(([base, nn, mods]) => ({ base, n: nn, mods })), partial, full });
export const SETS = [
  St("Coat Check Hand-Me-Downs", 5, [['helm0', "Coat Checker's Cap", 'def:8 life:10'], ['armor0', "Coat Checker's Apron", 'def:12 rf:15'], ['belt0', "Coat Checker's Cord", 'def:4 stam:20'], ['gloves0', "Coat Checker's Mitts", 'def:4 ias:10']], ['life:20', 'ra:10'], 'all:6 lifereg:6 mf:25 edef:40'),
  St("Busker's Fortune", 12, [['boots1', "Busker's Boots", 'frw:20 dex:5'], ['gloves1', "Busker's Fingers", 'ias:20 dex:6'], ['ring', "Busker's Band", 'gf:60 mana:15'], ['amulet', "Busker's Plectrum", 'allsk:1 ra:8']], ['gf:80', 'mf:25'], 'mf:50 ias:20 frw:20 ra:20 life:40'),
  St("Magnetha's Second Act", 24, [['staff2', "Second Act Baton", 'sk_mag:1 fcr:25 mana:40'], ['armor2', "Second Act Gown", 'edef:80 mana:40 rc:25'], ['helm4', "Second Act Mask", 'ene:12 fcr:10 rl:25'], ['amulet', "Second Act Pendant", 'sk_mag:1 rf:25']], ['fcr:20', 'mana:60'], 'sk_mag:2 epierce:10 ra:20 manareg:80'),
  St("Bearon's Northern Kit", 24, [['axe2', "Northern Chopper", 'ed:90 ias:20'], ['armor5', "Northern Pelt", 'edef:90 life:40'], ['helm2', "Northern Horns", 'str:12 sk_bea:1'], ['shield2', "Northern Boss", 'block:20 rc:30'], ['boots2', "Northern Treads", 'frw:20 vit:10']], ['ll:5', 'str:15', 'cb:15'], 'sk_bea:2 ed:80 ll:6 ra:25 lifep:10'),
  St("Bengrave's Night Shift", 24, [['wand2', "Night Shift Baton", 'sk_ben:1 fcr:20'], ['shield3', "Night Shift Lid", 'ra:12 block:15'], ['armor2', "Night Shift Tails", 'edef:80 mana:40'], ['gloves1', "Night Shift Gloves", 'mindmg:15 life:20']], ['mindmg:30', 'life:50'], 'sk_ben:2 mindmg:50 minhp:40 pdp:25 ra:20'),
  St("Valfrida's Overture", 24, [['bow2', "Overture String", 'ed:90 ias:20 pierce:20'], ['armor3', "Overture Mail", 'edef:80 dex:12'], ['helm1', "Overture Wings", 'sk_val:1 rl:25'], ['boots1', "Overture Steps", 'frw:20 stam:40'], ['belt1', "Overture Sash", 'life:30 fhr:15']], ['dex:15', 'ias:20', 'ar:200'], 'sk_val:2 ed:80 pierce:30 ll:5 ra:25'),
  St("House Band", 50, [['sword3x', "House Bass", 'ed:160 ias:25 str:15'], ['shield4x', "House Cymbal", 'edef:120 ra:25 block:20'], ['armor5x', "House Vest", 'edef:120 life:60 pdr:8'], ['helm3x', "House Lights", 'allsk:1 light:4 ra:12']], ['allsk:1', 'll:7'], 'allsk:2 ra:40 ias:30 cb:25 mf:50'),
  St("Eternal Matinee", 70, [['helm4e', "Matinee Idol", 'allsk:1 lifep:8 ra:15'], ['armor6e', "Matinee Jacket", 'edef:160 all:12 frw:15'], ['gloves3e', "Matinee Gloves", 'ias:20 fcr:15 ll:4'], ['boots3e', "Matinee Soles", 'frw:35 ra:15'], ['belt3e', "Matinee Buckle", 'life:70 fhr:25'], ['amulet', "Matinee Ticket", 'allsk:2 mf:25']], ['ra:20', 'life:100', 'allsk:1', 'maxres:4'], 'allsk:3 all:25 pdr:15 epierce:15 mf:77 xp:7'),
];

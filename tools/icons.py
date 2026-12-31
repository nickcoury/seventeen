"""Pull only the icons we use out of @iconify-json/game-icons (CC BY 3.0)."""
import json,re,sys
d=json.load(open(sys.argv[1]))['icons']; s=open('src/data/skills.js').read()
use=set(re.findall(r"S\('[a-z0-9]+', (?:'[^']+'|\"[^\"]+\"), \d, \d+, \d, \[[^\]]*\], '[a-z]+', '([a-z0-9-]+)'",s))
ui=dict(attack='sword-brandish',bag='knapsack',skills='spell-book',char='person',quest='scroll-unfurled',map='treasure-map',menu='cog',run='sprint',walk='walk',swap='crossed-swords',grab='grab',stats='muscle-up',sound='sound-on',mute='sound-off',portal='magic-portal',close='cancel',merc='swords-emblem',star='round-star',sort='card-pickup',full='expand',lock='padlock')
out={k:d[k]['body'] for k in use}
for k,v in ui.items():
    if v not in d: print('missing ui',k,v,[x for x in d if v.split('-')[0] in x][:8]); continue
    out['ui-'+k]=d[v]['body']
miss=[u for u in use if u not in d]; assert not miss,miss
paths={}
for k,b in out.items(): paths[k]=' '.join(re.findall(r'd="([^"]+)"',b))
json.dump(paths,open('assets/glyphs.json','w'),separators=(',',':')); print(len(paths))

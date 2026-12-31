# 17

A glam-pop isometric action RPG for phones, tablets and desktops, in the spirit of the turn-of-the-millennium classics. Runs in the browser with no build step and no server. Saves stay on your device.

![The Last Encore](docs/screenshot.jpg)

**Four heroes** · **5 acts, 44 areas** · **17 quests** · **3 difficulties** · **120 skills** · **288 item bases, 104 uniques, 8 sets** · one secret level

| Act | |
|---|---|
| I | The Last Discotheque |
| II | The Grand Continental Song Contest |
| III | The Longest Christmas |
| IV | The White Void |
| V | The Reunion |

## Play locally

```sh
npx http-server -c-1 .     # or: python3 -m http.server
```

Any static host works. For GitHub Pages: Settings → Pages → Deploy from a branch → `main` / root.

## Controls

**Touch:** drag on the left half to move (or tap the ground). Hold a skill button to fight; it aims for you. Tap loot names to pick up. Hold a button in a quiet spot to change its skill.

**Desktop:** click or WASD to move, left click to attack, right click for your main skill, `Q E R F F5-F8` hotbar, `1-4` potions, `Space` attack nearest, `Shift` stand still, `X` swap weapons, `T` town portal, `Alt` loot labels, `I C K J` panels, `Tab` map.

## Code

| Path | What it does |
|---|---|
| `src/data/` | Skills, items and world, all plain data |
| `src/game.js` | World state, player, combat resolution, quests |
| `src/cast.js`, `src/ai.js` | Skill execution; monsters, bosses, companions |
| `src/map.js` | Seeded area generation, collision, pathfinding |
| `src/loot.js`, `src/hero.js` | Item generation, sockets, mixing; character sheet |
| `src/gfx.js`, `src/render.js` | WebGL2 renderer; scene, lighting, automap |
| `src/ui.js`, `src/main.js` | HUD, panels, title; input, saves |
| `tools/art/` | Blender (`pip install bpy`) scripts that model and render every sprite |
| `tools/ground.py`, `tools/audio.py` | Floor textures; all music and effects, synthesised |
| `tests/check.js` | Validates data and assets, and that every generated map is completable |
| `tests/bot.js` | A bot that plays the campaign headlessly: `node tests/bot.js mag 1` |

## Credits

Original characters, art, music and sound. Not affiliated with or endorsed by any band, musician, broadcaster or game studio.
Skill icons from [game-icons.net](https://game-icons.net) by Lorc, Delapouite and contributors, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Fonts under the SIL Open Font License (`assets/fonts/LICENSES.txt`).

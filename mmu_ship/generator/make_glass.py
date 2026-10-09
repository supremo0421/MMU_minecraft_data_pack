"""Seamless canopy glass, curved (quarter-arc) glass and 45-degree slope glass: textures, models, blockstates.
Canonical model orientation: facing=north, half=bottom -> the glass bulges toward the north-bottom edge.
Arc: centre on the top-south edge (y=16, z=16), outer radius 16, so it meets a full glass block above at its north
face and a horizontal glass/hull surface to the south at the bottom face."""
import json, math, os, random
import numpy as np
from PIL import Image

RES = '/home/claude/RampDoor/src/main/resources'
TEX = f'{RES}/assets/rampdoor/textures/block'
MODELS = f'{RES}/assets/rampdoor/models/block'
STATES = f'{RES}/assets/rampdoor/blockstates'
ITEMS = f'{RES}/assets/rampdoor/items'
LOOT = f'{RES}/data/rampdoor/loot_table/blocks'
RECIPES = f'{RES}/data/rampdoor/recipe'


def wj(path, obj):
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(obj, fh, indent=2, ensure_ascii=False); fh.write('\n')


# ---- texture: frameless, evenly tinted blue so neighbouring panes read as one sheet (no per-block streaks or
# gradients, which would repeat every block and show the grid)
r = random.Random(5)
a = np.zeros((16, 16, 4), np.uint8)
for y in range(16):
    for x in range(16):
        n = r.randint(-3, 3)
        a[y, x] = [120 + n, 186 + n, 232, 112 + r.randint(-2, 2)]
Image.fromarray(a, 'RGBA').save(f'{TEX}/sf_canopy_glass.png')
GLASS_TEX = {'sprite': 'rampdoor:block/sf_canopy_glass', 'force_translucent': True}

# ---- full block
wj(f'{MODELS}/sf_canopy_glass.json', {'parent': 'minecraft:block/cube_all', 'textures': {'all': GLASS_TEX, 'particle': 'rampdoor:block/sf_canopy_glass'}})
wj(f'{STATES}/sf_canopy_glass.json', {'variants': {'': {'model': 'rampdoor:block/sf_canopy_glass'}}})


def pane_faces():
    f = {k: {'texture': '#glass', 'uv': [0, 0, 16, 16]} for k in ('north', 'south')}
    for k in ('east', 'west', 'up', 'down'):
        f[k] = {'texture': '#glass', 'uv': [0, 0, 1, 16]}
    return f


T = 1.2   # pane thickness (pixels)
# ---- curved glass: 6 segments of 15 degrees
elements = []
SEG = 6
R = 16.0
for k in range(SEG):
    phi = (k + 0.5) * 90.0 / SEG
    chord = 2 * R * math.sin(math.radians(90.0 / SEG / 2)) * 1.08
    elements.append({'from': [0, 16 - chord / 2, 0], 'to': [16, 16 + chord / 2, T],
                     'rotation': {'origin': [8, 16, 16], 'axis': 'x', 'angle': -phi},
                     'faces': pane_faces()})
wj(f'{MODELS}/sf_canopy_glass_curve.json', {'textures': {'glass': GLASS_TEX, 'particle': 'rampdoor:block/sf_canopy_glass'},
                                            'ambientocclusion': False, 'elements': elements})
# ---- slope glass: one 45-degree pane through the block centre
L = 16 * math.sqrt(2) + 0.6
wj(f'{MODELS}/sf_canopy_glass_slope.json', {'textures': {'glass': GLASS_TEX, 'particle': 'rampdoor:block/sf_canopy_glass'},
                                            'ambientocclusion': False,
                                            'elements': [{'from': [0, 8 - L / 2, 8 - T / 2], 'to': [16, 8 + L / 2, 8 + T / 2],
                                                          'rotation': {'origin': [8, 8, 8], 'axis': 'x', 'angle': -45},
                                                          'faces': pane_faces()}]})
YROT = {'north': 0, 'east': 90, 'south': 180, 'west': 270}
for name in ('sf_canopy_glass_curve', 'sf_canopy_glass_slope'):
    variants = {}
    for f, ry in YROT.items():
        variants[f'facing={f},half=bottom'] = {'model': f'rampdoor:block/{name}'} | ({'y': ry} if ry else {})
        variants[f'facing={f},half=top'] = {'model': f'rampdoor:block/{name}', 'x': 180, 'y': (ry + 180) % 360}
    wj(f'{STATES}/{name}.json', {'variants': variants})
for name in ('sf_canopy_glass', 'sf_canopy_glass_curve', 'sf_canopy_glass_slope'):
    wj(f'{ITEMS}/{name}.json', {'model': {'type': 'minecraft:model', 'model': f'rampdoor:block/{name}'}})
    wj(f'{LOOT}/{name}.json', {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': f'rampdoor:{name}'}],
                                                                       'conditions': [{'condition': 'minecraft:survives_explosion'}]}]})
wj(f'{RECIPES}/sf_canopy_glass.json', {'type': 'minecraft:crafting_shaped', 'pattern': ['GGG', 'GDG', 'GGG'],
                                        'key': {'G': 'minecraft:glass', 'D': 'minecraft:light_blue_dye'},
                                        'result': {'id': 'rampdoor:sf_canopy_glass', 'count': 8}})
wj(f'{RECIPES}/sf_canopy_glass_curve_stonecutting.json', {'type': 'minecraft:stonecutting', 'ingredient': 'rampdoor:sf_canopy_glass',
                                                          'result': {'id': 'rampdoor:sf_canopy_glass_curve', 'count': 1}})
wj(f'{RECIPES}/sf_canopy_glass_slope_stonecutting.json', {'type': 'minecraft:stonecutting', 'ingredient': 'rampdoor:sf_canopy_glass',
                                                          'result': {'id': 'rampdoor:sf_canopy_glass_slope', 'count': 1}})
blocks = json.load(open('/home/claude/shipgen/sf_blocks.json'))
for n in ('sf_canopy_glass', 'sf_canopy_glass_curve', 'sf_canopy_glass_slope'):
    if n not in blocks:
        blocks.append(n)
json.dump(blocks, open('/home/claude/shipgen/sf_blocks.json', 'w'))
print('glass assets ok')

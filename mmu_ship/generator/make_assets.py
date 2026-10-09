"""Generates RampDoor SF block assets: 16x16 textures (+ emissive overlays), block/item models, blockstates,
loot tables, recipes and the mineable tag. Palette follows the user's concept sheets (dark metal floor tiles,
white bevelled wall modules with cyan light bars)."""
import json, os, random
import numpy as np
from PIL import Image

RES = '/home/claude/RampDoor/src/main/resources'
TEX = f'{RES}/assets/rampdoor/textures/block'
os.makedirs(TEX, exist_ok=True)

rng = random.Random(7)


def canvas(base, noise=6, seed=0):
    r = random.Random(seed)
    a = np.zeros((16, 16, 4), np.uint8)
    for y in range(16):
        for x in range(16):
            n = r.randint(-noise, noise)
            a[y, x] = [max(0, min(255, base[0] + n)), max(0, min(255, base[1] + n)), max(0, min(255, base[2] + n)), 255]
    return a


def px(a, x, y, c):
    if 0 <= x < 16 and 0 <= y < 16:
        a[y, x, :3] = c[:3]
        a[y, x, 3] = c[3] if len(c) > 3 else 255


def rect(a, x0, y0, x1, y1, c):
    for x in range(x0, x1 + 1):
        px(a, x, y0, c); px(a, x, y1, c)
    for y in range(y0, y1 + 1):
        px(a, x0, y, c); px(a, x1, y, c)


def fill(a, x0, y0, x1, y1, c, jitter=0, seed=1):
    r = random.Random(seed)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            j = r.randint(-jitter, jitter) if jitter else 0
            px(a, x, y, tuple(max(0, min(255, v + j)) for v in c[:3]))


def save(a, name):
    Image.fromarray(a, 'RGBA').save(f'{TEX}/{name}.png')


def glow_from(a, mask_pixels, name):
    g = np.zeros((16, 16, 4), np.uint8)
    for (x, y) in mask_pixels:
        g[y, x] = a[y, x]
        g[y, x, 3] = 255
    save(g, name)


# palette
M_BASE, M_FRAME, M_GROOVE, M_IN = (86, 80, 77), (122, 115, 110), (44, 40, 39), (92, 86, 83)
RIVET, RIVET_SH = (206, 206, 206), (58, 56, 55)
W_BASE, W_HI, W_SH, W_GROOVE, SCREW = (216, 216, 212), (238, 238, 236), (166, 166, 164), (146, 146, 146), (110, 110, 112)
D_BASE, D_HI, D_SH = (70, 72, 77), (98, 100, 106), (44, 45, 49)
CY, CY_EDGE, CY_HI = (96, 236, 248), (36, 178, 200), (196, 255, 255)


def rivets(a, pts):
    for (x, y) in pts:
        px(a, x, y, RIVET); px(a, x + 1, y + 1, RIVET_SH)


def metal_frame(seed):
    a = canvas(M_BASE, 5, seed)
    rect(a, 0, 0, 15, 15, M_GROOVE)
    rect(a, 1, 1, 14, 14, M_FRAME)
    rect(a, 2, 2, 13, 13, M_FRAME)
    rect(a, 3, 3, 12, 12, M_GROOVE)
    fill(a, 4, 4, 11, 11, M_IN, 5, seed + 3)
    return a


# ------------------------------------------------------------------ floor tiles
def floor_basic():
    a = metal_frame(11)
    rivets(a, [(1, 1), (13, 1), (1, 13), (13, 13)])
    return a


def floor_alt():
    a = metal_frame(12)
    for k in (5, 10):
        for t in (1, 2):
            px(a, k, t, M_GROOVE); px(a, k, 15 - t, M_GROOVE); px(a, t, k, M_GROOVE); px(a, 15 - t, k, M_GROOVE)
    for (x, y) in ((4, 4), (11, 4), (4, 11), (11, 11)):
        px(a, x, y, M_GROOVE)
    rivets(a, [(1, 1), (13, 1), (1, 13), (13, 13)])
    return a


def drain():
    a = metal_frame(13)
    for r0 in (4, 7, 10):
        fill(a, 4, r0, 11, r0 + 1, (30, 30, 34))
        for x in (6, 9):
            px(a, x, r0, (64, 74, 90)); px(a, x, r0 + 1, (52, 62, 78))
        for x in range(4, 12):
            px(a, x, r0 - 1 if r0 > 4 else 3, (112, 106, 102))
    rivets(a, [(1, 1), (13, 1), (1, 13), (13, 13)])
    return a


def light_strip():
    a = metal_frame(14)
    glow = []
    for i in range(4, 12):
        for (x, y) in ((i, 3), (i, 12), (3, i), (12, i)):
            px(a, x, y, CY if 5 <= i <= 10 else CY_EDGE); glow.append((x, y))
    for (x, y) in ((3, 3), (12, 3), (3, 12), (12, 12)):
        px(a, x, y, (60, 56, 54))
    rivets(a, [(1, 1), (13, 1), (1, 13), (13, 13)])
    return a, glow


def hatch():
    a = metal_frame(15)
    for (x0, y0, x1, y1) in ((6, 3, 9, 4), (6, 11, 9, 12), (3, 6, 4, 9), (11, 6, 12, 9)):
        rect(a, x0, y0, x1, y1, (150, 144, 140))
        fill(a, x0 + 1 if x1 - x0 > 1 else x0, y0 + 1 if y1 - y0 > 1 else y0, x1 - 1 if x1 - x0 > 1 else x1, y1 - 1 if y1 - y0 > 1 else y1, (36, 34, 34))
    rivets(a, [(1, 1), (13, 1), (1, 13), (13, 13)])
    return a


def pipe_tile():
    a = metal_frame(16)
    fill(a, 6, 2, 9, 13, (108, 102, 98), 3, 5)
    rect(a, 6, 2, 9, 13, (70, 66, 63))
    glow = []
    for cx in (3, 11):
        for y in range(1, 15):
            px(a, cx, y, (64, 168, 190)); px(a, cx + 1, y, (120, 214, 232))
            if y not in (4, 11):
                glow.append((cx + 1, y))
        for y in (4, 11):
            for x in range(cx - 1, cx + 3):
                px(a, x, y, (176, 172, 168))
    return a, glow


def floor_side():
    a = canvas((72, 68, 66), 4, 21)
    for x in range(16):
        px(a, x, 0, M_FRAME); px(a, x, 15, M_GROOVE)
    rect(a, 2, 3, 13, 12, M_GROOVE)
    fill(a, 3, 4, 12, 11, (64, 60, 58), 3, 22)
    rivets(a, [(1, 6), (13, 6)])
    return a


def ceiling():
    a = canvas((182, 184, 188), 3, 31)
    for i in range(16):
        px(a, i, 0, (154, 156, 160)); px(a, 0, i, (154, 156, 160))
        px(a, i, 1, (200, 202, 206))
    fill(a, 5, 6, 10, 9, (214, 220, 224))
    rect(a, 4, 5, 11, 10, (160, 162, 166))
    return a


# ------------------------------------------------------------------ wall modules
def white_panel(seed=41):
    a = canvas(W_BASE, 4, seed)
    for i in range(16):
        px(a, i, 0, W_HI); px(a, 0, i, W_HI); px(a, i, 15, W_SH); px(a, 15, i, W_SH)
    rect(a, 2, 2, 13, 13, W_GROOVE)
    for (x, y) in ((1, 1), (14, 1), (1, 14), (14, 14)):
        px(a, x, y, SCREW)
    return a


def dark_panel():
    a = canvas(D_BASE, 4, 42)
    for i in range(16):
        px(a, i, 0, D_HI); px(a, 0, i, D_HI); px(a, i, 15, D_SH); px(a, 15, i, D_SH)
    rect(a, 2, 2, 13, 13, D_SH)
    rect(a, 3, 3, 12, 12, (82, 84, 90))
    for y in (6, 9):
        for x in range(4, 12):
            px(a, x, y, D_SH)
    return a


def vent():
    a = white_panel(43)
    fill(a, 3, 3, 12, 12, (36, 36, 38))
    for y in (4, 6, 8, 10, 12):
        for x in range(3, 13):
            px(a, x, y, (78, 78, 82))
    rect(a, 2, 2, 13, 13, (120, 120, 122))
    return a


def light_panel():
    a = white_panel(44)
    rect(a, 2, 6, 13, 9, (60, 62, 66))
    glow = []
    for y in (7, 8):
        for x in range(3, 13):
            px(a, x, y, CY_HI if y == 7 and 5 <= x <= 10 else CY); glow.append((x, y))
    return a, glow


def xbrace():
    a = canvas((190, 190, 188), 3, 45)
    rect(a, 0, 0, 15, 15, (150, 150, 150))
    fill(a, 2, 2, 13, 13, (58, 58, 62))
    rect(a, 2, 2, 13, 13, (40, 40, 44))
    for i in range(3, 13):
        for (x, y) in ((i, i), (i, 15 - i)):
            px(a, x, y, (172, 172, 170))
        px(a, i, i + 1 if i < 12 else i, (120, 120, 120)); px(a, i, 14 - i, (120, 120, 120))
    fill(a, 7, 7, 8, 8, (200, 200, 198))
    return a


def tech_side():
    a = canvas((58, 60, 64), 3, 46)
    for y in range(16):
        px(a, 0, y, (40, 41, 44)); px(a, 15, y, (40, 41, 44))
        px(a, 6, y, (34, 35, 38)); px(a, 9, y, (34, 35, 38))
    glow = []
    for y in range(2, 14):
        px(a, 7, y, CY); px(a, 8, y, CY_EDGE if y in (2, 13) else CY_HI if 5 <= y <= 10 else CY)
        glow += [(7, y), (8, y)]
    for y in (0, 1, 14, 15):
        for x in range(1, 15):
            px(a, x, y, (112, 112, 116) if y in (0, 15) else (88, 88, 92))
    return a, glow


def tech_end():
    a = canvas((58, 60, 64), 3, 47)
    rect(a, 0, 0, 15, 15, (40, 41, 44))
    rect(a, 5, 5, 10, 10, (100, 100, 104))
    fill(a, 6, 6, 9, 9, (36, 178, 200))
    return a


def door_leaf(part):
    a = canvas((218, 218, 214), 3, 48 + part)
    for y in range(16):
        px(a, 0, y, (150, 150, 150)); px(a, 15, y, (176, 176, 174)); px(a, 1, y, W_HI)
    glow = []
    if part == 0:      # bottom: kick plate with vents
        fill(a, 2, 11, 13, 15, (120, 120, 122))
        for y in (12, 14):
            for x in range(3, 13):
                px(a, x, y, (60, 60, 64))
        rect(a, 4, 3, 11, 8, W_GROOVE)
    elif part == 1:    # middle: handle slot and cyan indicator
        rect(a, 4, 1, 11, 14, W_GROOVE)
        fill(a, 6, 5, 9, 6, (40, 42, 46))
        for x in range(6, 10):
            px(a, x, 9, CY); px(a, x, 10, CY_EDGE); glow += [(x, 9), (x, 10)]
    else:              # top: window slot
        fill(a, 4, 3, 11, 10, (36, 44, 52))
        rect(a, 3, 2, 12, 11, (120, 120, 122))
        for (x, y) in ((5, 4), (6, 4), (5, 5)):
            px(a, x, y, (90, 120, 140))
        for x in range(2, 14):
            px(a, x, 14, W_GROOVE)
    return a, glow


def hull(dark=False, seed=60):
    base = (150, 154, 160) if dark else (228, 230, 232)
    seam = (132, 136, 142) if dark else (210, 213, 217)
    a = canvas(base, 2, seed)
    for i in range(16):
        px(a, i, 15, seam); px(a, 15, i, seam)
    for (x, y) in ((2, 2), (12, 2), (2, 12), (12, 12)):
        px(a, x, y, tuple(c - 22 for c in base))
    for x in range(5, 10):
        px(a, x, 8, tuple(c - 10 for c in base))
    return a


def console_top():
    a = canvas((40, 44, 50), 3, 70)
    rect(a, 0, 0, 15, 15, (28, 30, 34))
    fill(a, 2, 2, 13, 9, (16, 52, 70))
    rect(a, 1, 1, 14, 10, (70, 74, 80))
    glow = []
    for x in range(3, 13):
        px(a, x, 3, CY); glow.append((x, 3))
    for (x, y) in ((3, 5), (4, 6), (5, 5), (6, 7), (7, 6), (8, 5), (9, 6), (10, 7), (11, 6), (12, 5)):
        px(a, x, y, (120, 230, 250)); glow.append((x, y))
    for x in range(3, 8):
        px(a, x, 8, (60, 150, 190)); glow.append((x, 8))
    for i, c in enumerate([(230, 70, 60), (240, 180, 60), (90, 220, 120), CY, (240, 180, 60), (90, 220, 120)]):
        x = 2 + i * 2
        px(a, x, 12, c); px(a, x, 13, tuple(v // 2 for v in c)); glow.append((x, 12))
    return a, glow


def console_front():
    a = canvas((46, 50, 56), 3, 71)
    rect(a, 0, 0, 15, 15, (28, 30, 34))
    for x in range(2, 14):
        px(a, x, 2, (70, 74, 80))
    glow = []
    for x in range(3, 13):
        px(a, x, 4, CY_EDGE); glow.append((x, 4))
    rect(a, 3, 7, 12, 13, (34, 36, 40))
    return a, glow


def dark_side(seed=72):
    a = canvas((46, 50, 56), 3, seed)
    rect(a, 0, 0, 15, 15, (28, 30, 34))
    rect(a, 2, 2, 13, 13, (36, 38, 42))
    return a


def screen_front():
    a = canvas((20, 22, 26), 2, 80)
    fill(a, 1, 1, 14, 14, (10, 30, 44))
    glow = []
    for x in range(2, 14):
        px(a, x, 2, CY); glow.append((x, 2))
    for (x, y) in ((2, 11), (3, 10), (4, 10), (5, 8), (6, 9), (7, 7), (8, 6), (9, 7), (10, 5), (11, 6), (12, 4), (13, 5)):
        px(a, x, y, (130, 240, 255)); glow.append((x, y))
    for x in (2, 4, 6):
        for y in (13,):
            px(a, x, y, (80, 200, 230)); px(a, x + 1, y, (80, 200, 230)); glow += [(x, y), (x + 1, y)]
    for (x, y, c) in ((11, 12, (240, 180, 60)), (13, 12, (90, 220, 120))):
        px(a, x, y, c); glow.append((x, y))
    return a, glow


# ------------------------------------------------------------------ write textures
save(floor_basic(), 'sf_floor_tile')
save(floor_alt(), 'sf_floor_tile_alt')
save(drain(), 'sf_drain_grate')
t, g = light_strip(); save(t, 'sf_light_strip_tile'); glow_from(t, g, 'sf_light_strip_tile_glow')
save(hatch(), 'sf_maintenance_hatch')
t, g = pipe_tile(); save(t, 'sf_pipe_service_tile'); glow_from(t, g, 'sf_pipe_service_tile_glow')
save(floor_side(), 'sf_floor_side')
save(ceiling(), 'sf_ceiling_panel')
save(white_panel(), 'sf_wall_panel')
save(dark_panel(), 'sf_wall_panel_dark')
save(vent(), 'sf_vent_panel')
t, g = light_panel(); save(t, 'sf_light_panel'); glow_from(t, g, 'sf_light_panel_glow')
save(xbrace(), 'sf_xbrace_panel')
t, g = tech_side(); save(t, 'sf_tech_column'); glow_from(t, g, 'sf_tech_column_glow')
save(tech_end(), 'sf_tech_column_end')
for i, part in enumerate(('bottom', 'middle', 'top')):
    t, g = door_leaf(i); save(t, f'sf_door_leaf_{part}')
    if g:
        glow_from(t, g, f'sf_door_leaf_{part}_glow')
save(hull(False), 'sf_hull_plating')
save(hull(True, 61), 'sf_hull_plating_dark')
t, g = console_top(); save(t, 'sf_console_top'); glow_from(t, g, 'sf_console_top_glow')
t, g = console_front(); save(t, 'sf_console_front'); glow_from(t, g, 'sf_console_front_glow')
save(dark_side(), 'sf_console_side')
t, g = screen_front(); save(t, 'sf_screen_front'); glow_from(t, g, 'sf_screen_front_glow')
save(dark_side(73), 'sf_screen_side')

# ------------------------------------------------------------------ models / blockstates / items / loot / recipes
MODELS = f'{RES}/assets/rampdoor/models/block'
STATES = f'{RES}/assets/rampdoor/blockstates'
ITEMS = f'{RES}/assets/rampdoor/items'
LOOT = f'{RES}/data/rampdoor/loot_table/blocks'
RECIPES = f'{RES}/data/rampdoor/recipe'
for d in (MODELS, STATES, ITEMS, LOOT, RECIPES):
    os.makedirs(d, exist_ok=True)


def wj(path, obj):
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(obj, fh, indent=2, ensure_ascii=False)
        fh.write('\n')


def face_map(tex):
    return {f: {'texture': f'#{tex[f]}', 'cullface': f} for f in ('north', 'south', 'east', 'west', 'up', 'down') if tex.get(f)}


def cube_model(name, faces, glow_faces=None, textures=None):
    """faces: {face: texture key}; glow_faces: {face: glow key}"""
    elements = [{'from': [0, 0, 0], 'to': [16, 16, 16], 'faces': face_map(faces)}]
    if glow_faces:
        elements.append({'from': [0, 0, 0], 'to': [16, 16, 16], 'light_emission': 15, 'shade': False,
                         'faces': face_map(glow_faces)})
    wj(f'{MODELS}/{name}.json', {'parent': 'minecraft:block/block', 'textures': textures, 'elements': elements})


def simple_state(name, model=None):
    wj(f'{STATES}/{name}.json', {'variants': {'': {'model': f'rampdoor:block/{model or name}'}}})


def item(name, model=None):
    wj(f'{ITEMS}/{name}.json', {'model': {'type': 'minecraft:model', 'model': f'rampdoor:block/{model or name}'}})


def loot(name):
    wj(f'{LOOT}/{name}.json', {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': f'rampdoor:{name}'}],
                                                                       'conditions': [{'condition': 'minecraft:survives_explosion'}]}]})


ALL6 = ('north', 'south', 'east', 'west', 'up', 'down')
BLOCKS = []

# floor tiles: top texture, shared side, ceiling panel underneath
for name, glow in (('sf_floor_tile', False), ('sf_floor_tile_alt', False), ('sf_drain_grate', False),
                   ('sf_light_strip_tile', True), ('sf_maintenance_hatch', False), ('sf_pipe_service_tile', True)):
    tex = {'top': f'rampdoor:block/{name}', 'side': 'rampdoor:block/sf_floor_side', 'bottom': 'rampdoor:block/sf_ceiling_panel',
           'particle': f'rampdoor:block/{name}'}
    faces = {'up': 'top', 'down': 'bottom', 'north': 'side', 'south': 'side', 'east': 'side', 'west': 'side'}
    if glow:
        tex['glow'] = f'rampdoor:block/{name}_glow'
    cube_model(name, faces, {'up': 'glow'} if glow else None, tex)
    simple_state(name); item(name); loot(name); BLOCKS.append(name)

# wall modules (all faces)
for name, glow in (('sf_wall_panel', False), ('sf_wall_panel_dark', False), ('sf_vent_panel', False), ('sf_light_panel', True),
                   ('sf_xbrace_panel', False), ('sf_hull_plating', False), ('sf_hull_plating_dark', False)):
    tex = {'all': f'rampdoor:block/{name}', 'particle': f'rampdoor:block/{name}'}
    if glow:
        tex['glow'] = f'rampdoor:block/{name}_glow'
    cube_model(name, {f: 'all' for f in ALL6}, {f: 'glow' for f in ALL6} if glow else None, tex)
    simple_state(name); item(name); loot(name); BLOCKS.append(name)

# tech column (axis)
tex = {'side': 'rampdoor:block/sf_tech_column', 'end': 'rampdoor:block/sf_tech_column_end', 'glow': 'rampdoor:block/sf_tech_column_glow',
       'particle': 'rampdoor:block/sf_tech_column'}
cube_model('sf_tech_column', {'up': 'end', 'down': 'end', 'north': 'side', 'south': 'side', 'east': 'side', 'west': 'side'},
           {f: 'glow' for f in ('north', 'south', 'east', 'west')}, tex)
wj(f'{STATES}/sf_tech_column.json', {'variants': {'axis=y': {'model': 'rampdoor:block/sf_tech_column'},
                                                   'axis=z': {'model': 'rampdoor:block/sf_tech_column', 'x': 90},
                                                   'axis=x': {'model': 'rampdoor:block/sf_tech_column', 'x': 90, 'y': 90}}})
item('sf_tech_column'); loot('sf_tech_column'); BLOCKS.append('sf_tech_column')

# door leaf (part = bottom/middle/top)
for part in ('bottom', 'middle', 'top'):
    t = {'all': f'rampdoor:block/sf_door_leaf_{part}', 'particle': f'rampdoor:block/sf_door_leaf_{part}'}
    gl = None
    if os.path.exists(f'{TEX}/sf_door_leaf_{part}_glow.png'):
        t['glow'] = f'rampdoor:block/sf_door_leaf_{part}_glow'
        gl = {f: 'glow' for f in ('north', 'south', 'east', 'west')}
    faces = {f: 'all' for f in ALL6}
    cube_model(f'sf_door_leaf_{part}', faces, gl, t)
wj(f'{STATES}/sf_door_leaf.json', {'variants': {f'part={p}': {'model': f'rampdoor:block/sf_door_leaf_{p}'} for p in ('bottom', 'middle', 'top')}})
item('sf_door_leaf', 'sf_door_leaf_middle'); loot('sf_door_leaf'); BLOCKS.append('sf_door_leaf')

# console and screen (horizontal facing: model front = north)
for name, front, top_, side, gfaces in (
        ('sf_console', 'sf_console_front', 'sf_console_top', 'sf_console_side', {'north': 'glow_front', 'up': 'glow_top'}),
        ('sf_screen', 'sf_screen_front', 'sf_screen_side', 'sf_screen_side', {'north': 'glow_front'})):
    t = {'front': f'rampdoor:block/{front}', 'top': f'rampdoor:block/{top_}', 'side': f'rampdoor:block/{side}',
         'particle': f'rampdoor:block/{side}', 'glow_front': f'rampdoor:block/{front}_glow'}
    if 'up' in gfaces:
        t['glow_top'] = f'rampdoor:block/{top_}_glow'
    cube_model(name, {'north': 'front', 'south': 'side', 'east': 'side', 'west': 'side', 'up': 'top', 'down': 'side'}, gfaces, t)
    wj(f'{STATES}/{name}.json', {'variants': {f'facing={f}': ({'model': f'rampdoor:block/{name}'} | ({'y': r} if r else {}))
                                               for f, r in (('north', 0), ('east', 90), ('south', 180), ('west', 270))}})
    item(name); loot(name); BLOCKS.append(name)

# recipes: stonecutter families + a few crafted light blocks
def stonecut(src, result, count=1):
    wj(f'{RECIPES}/{result}_stonecutting.json', {'type': 'minecraft:stonecutting', 'ingredient': src,
                                                   'result': {'id': f'rampdoor:{result}', 'count': count}})


for n in ('sf_floor_tile', 'sf_floor_tile_alt', 'sf_drain_grate', 'sf_maintenance_hatch', 'sf_wall_panel_dark', 'sf_xbrace_panel'):
    stonecut('minecraft:polished_deepslate', n, 2)
for n in ('sf_wall_panel', 'sf_vent_panel', 'sf_hull_plating', 'sf_door_leaf'):
    stonecut('minecraft:white_concrete', n, 2)
stonecut('minecraft:light_gray_concrete', 'sf_hull_plating_dark', 2)


def shaped(result, pattern, key, count):
    wj(f'{RECIPES}/{result}.json', {'type': 'minecraft:crafting_shaped', 'pattern': pattern, 'key': key,
                                     'result': {'id': f'rampdoor:{result}', 'count': count}})


shaped('sf_light_strip_tile', ['TGT'], {'T': 'rampdoor:sf_floor_tile', 'G': 'minecraft:glowstone_dust'}, 2)
shaped('sf_pipe_service_tile', ['TCT'], {'T': 'rampdoor:sf_floor_tile', 'C': 'minecraft:copper_ingot'}, 2)
shaped('sf_light_panel', ['PGP'], {'P': 'rampdoor:sf_wall_panel', 'G': 'minecraft:glowstone_dust'}, 2)
shaped('sf_tech_column', ['D', 'G', 'D'], {'D': 'rampdoor:sf_wall_panel_dark', 'G': 'minecraft:glowstone_dust'}, 2)
shaped('sf_console', ['GGG', 'DRD'], {'G': 'minecraft:glass_pane', 'D': 'rampdoor:sf_wall_panel_dark', 'R': 'minecraft:redstone'}, 2)
shaped('sf_screen', ['DGD'], {'G': 'minecraft:glass_pane', 'D': 'rampdoor:sf_wall_panel_dark'}, 2)

json.dump(BLOCKS, open('/home/claude/shipgen/sf_blocks.json', 'w'))
print(len(BLOCKS), 'blocks')

"""MMU exploration ship — interior-first blueprint for RampDoor's ship deployer (104 x 46 x 41 interior base; 112 long after exterior finish).

Local frame: x = stern(0) -> bow(103), y = up (0 = ground layer), z = port(0) -> starboard(40); centreline z = 20.

Decks (floor block y / clear rows):
  G   boarding pad        y=0
  C   cargo/engineering   floor 7,  clear 8..12
  B   life/common         floor 13, clear 14..17
  A   command/research    floor 18, clear 19..23   (upper hull: observation canopy + bridge)
  T1  tower / sky lounge  floor 25, clear 26..29
  T2  command deck        floor 30, clear 31..33
"""
from pathlib import Path
import os
GEN = Path(__file__).resolve().parent

import sys, math
import numpy as np
from scipy import ndimage
sys.path.insert(0, str(GEN))
from core import Ship, AIR
from shipdefs import lamp_cells

L, H, W, ZC = 104, 46, 41, 20
S = Ship(L, H, W)
WARN = []

# ---------------------------------------------------------------------------------------------
# palette
HULL, HULLD = 'rampdoor:sf_hull_plating', 'rampdoor:sf_hull_plating_dark'
WHITE, QUARTZ, LGRAY, GRAY, BLACK = ('minecraft:white_concrete', 'minecraft:smooth_quartz', 'minecraft:light_gray_concrete',
                                     'minecraft:gray_concrete', 'minecraft:black_concrete')
DARK, DTILE, IRON = 'minecraft:polished_deepslate', 'minecraft:deepslate_tiles', 'minecraft:iron_block'
GLASS = 'minecraft:light_blue_stained_glass'
CGLASS = 'rampdoor:sf_canopy_glass'
CURVE = 'rampdoor:sf_canopy_glass_curve'
WP, WPD, VENT, LPAN, XB = ('rampdoor:sf_wall_panel', 'rampdoor:sf_wall_panel_dark', 'rampdoor:sf_vent_panel',
                           'rampdoor:sf_light_panel', 'rampdoor:sf_xbrace_panel')
COL = 'rampdoor:sf_tech_column[axis=y]'
LEAF = 'rampdoor:sf_door_leaf'
FT, FTA, GRATE, FLS, HATCH, PIPE = ('rampdoor:sf_floor_tile', 'rampdoor:sf_floor_tile_alt', 'rampdoor:sf_drain_grate',
                                    'rampdoor:sf_light_strip_tile', 'rampdoor:sf_maintenance_hatch', 'rampdoor:sf_pipe_service_tile')
CONSOLE, SCREEN = 'rampdoor:sf_console', 'rampdoor:sf_screen'
CALL = 'rampdoor:lift_call_button'
ROD = 'minecraft:waxed_lightning_rod'
BARS = 'minecraft:iron_bars'

DECKS = {'G': (0, 3), 'C': (7, 5), 'B': (13, 4), 'A': (18, 5), 'T1': (25, 4), 'T2': (30, 3)}
DECK_LABEL = {'G': '지상', 'C': 'C 화물·기관', 'B': 'B 생활·공용', 'A': 'A 함교·연구', 'T1': 'T1 통신·전망', 'T2': 'T2 지휘실'}


def fy(deck):
    return DECKS[deck][0]


def top(deck):
    return DECKS[deck][0] + DECKS[deck][1]


# =============================================================================================
# 1. HULL
def lower_dims(x):
    if x < 8 or x > 96:
        return None
    A, B, Y = 13.5, 7.0, 12.0
    if x > 84:
        t = (x - 84) / 12.0
        A *= 1 - 0.50 * t * t
        B *= 1 - 0.22 * t * t
    if x < 14:
        t = (14 - x) / 6.0
        A *= 1 - 0.20 * t * t
        B *= 1 - 0.16 * t * t
    return A, B, Y


def upper_half(x):
    if x < 22 or x > 103:
        return None
    if x <= 70:
        a = 13.5
    elif x <= 84:
        a = 13.5 + 2.0 * (x - 70) / 14.0
    else:
        t = (x - 84) / 20.0
        a = 15.5 * math.sqrt(max(0.0, 1 - t ** 2.4))
    if x < 25:
        a -= (25 - x) * 1.2
    return a


zs = np.arange(W) - ZC
lower = np.zeros((L, H, W), bool)
upper = np.zeros((L, H, W), bool)
for x in range(L):
    d = lower_dims(x)
    if d:
        A, B, Y = d
        for y in range(H):
            dy = (y + 0.5) - Y
            lower[x, y, :] = (np.abs(zs) / A) ** 4 + (abs(dy) / B) ** 4 <= 1.0
    a = upper_half(x)
    if a:
        for y in range(18, 26):
            aa = a - 0.5
            if y in (18, 25):
                aa -= 1.0
            upper[x, y, :] = np.abs(zs) <= aa
hull = lower | upper
inner = ndimage.binary_erosion(hull, structure=np.ones((3, 3, 3), bool), border_value=0)
shell = hull & ~inner
INTERIOR = inner.copy()
for x, y, z in zip(*np.nonzero(shell)):
    m = HULL
    if y <= 7:
        m = HULLD
    elif y == 13 and lower[x, y, z] and not upper[x, y, z]:
        m = LGRAY
    elif y == 18 and upper[x, y, z] and abs(z - ZC) >= 11:
        m = GRAY
    elif y == 25 and (x % 12 == 0 or abs(z - ZC) % 8 == 0):
        m = QUARTZ
    elif y >= 19 and x % 16 == 8 and y != 25:
        m = WHITE
    S.set(x, y, z, m)
S.grid[INTERIOR] = 1


def interior(x, y, z):
    return 0 <= x < L and 0 <= y < H and 0 <= z < W and bool(INTERIOR[x, y, z])


# =============================================================================================
# 2. HELPERS
KEEP = set()


def free(x, y, z):
    return S.inside(x, y, z) and S.get(x, y, z) == AIR and (x, y, z) not in S.reserved and (x, y, z) not in KEEP


def furn(x, y, z, block):
    if free(x, y, z) and (interior(x, y, z) or not hull[x, y, z]):
        S.set(x, y, z, block)
        return True
    return False


def box(x0, y0, z0, x1, y1, z1, block, only_interior=True):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                if not only_interior or interior(x, y, z):
                    S.set(x, y, z, block)


def lamp(kind, x, y, z, facing='south', ceiling=False, **settings):
    try:
        S.lamp(kind, x, y, z, facing, ceiling, **settings)
        return True
    except (ValueError, IndexError) as e:
        WARN.append(f'lamp skipped: {e}')
        return False


def ceiling_panel(x, z, deck, zone, facing='south', **kw):
    y = top(deck)
    cells = lamp_cells('main_panel_light', (x, y, z), facing, True)
    if any(not S.solid(cx, cy + 1, cz) for cx, cy, cz in cells):
        WARN.append(f'ceiling panel at {(x, y, z)} lacks a ceiling')
        return False
    kw.setdefault('floor', deck)
    return lamp('main_panel_light', x, y, z, facing, True, zone=zone, **kw)


def label(deck, x, z, text):
    S.labels.append((deck, x, z, text))


ENTRANCES = []


def door(axis, plane, covers, u0, y0, name, height=3, lift=None, lift_stop=None, sensor='both'):
    """Sliding double door; leaves at (u0, plane) and (u0+1, plane) slide along `axis` into pockets."""
    def c(u, y, p):
        return (u, y, p) if axis == 'x' else (p, y, u)
    left, right = [], []
    for y in range(y0, y0 + height):
        for p in covers:
            S.set(*c(u0, y, p), AIR); S.set(*c(u0 + 1, y, p), AIR)
            S.set(*c(u0 - 1, y, p), COL)
            S.set(*c(u0 + 2, y, p), COL)
        part = 'bottom' if y == y0 else ('top' if y == y0 + height - 1 else 'middle')
        S.set(*c(u0, y, plane), f'{LEAF}[part={part}]'); left.append(list(c(u0, y, plane)))
        S.set(*c(u0 + 1, y, plane), f'{LEAF}[part={part}]'); right.append(list(c(u0 + 1, y, plane)))
        S.set(*c(u0 - 1, y, plane), AIR); S.set(*c(u0 + 2, y, plane), AIR)
        for u in (u0 - 1, u0 + 2):
            S.reserved.add(c(u, y, plane))
    for p in list(covers) + [plane]:
        for u in range(u0 - 1, u0 + 3):
            S.set(*c(u, y0 + height, p), LPAN if p != plane and u in (u0, u0 + 1) else WPD)
    for p in covers:
        side = 1 if p > plane else -1
        for k in range(0, 3):
            for u in (u0, u0 + 1):
                for y in range(y0, y0 + 2):
                    KEEP.add(c(u, y, p + side * k))
    ENTRANCES.append(dict(id=name, left=left, right=right, duration=8, auto=True, lift=lift, liftStop=lift_stop, sensor=sensor))


def door_long(x0, deck, side, name):
    planes = (16, 17, 18) if side == 'P' else (24, 23, 22)
    door('x', planes[1], (planes[0], planes[2]), x0, fy(deck) + 1, name)


def door_trans(xa, xm, xb, z0, deck, name):
    door('z', xm, (xa, xb), z0, fy(deck) + 1, name)


def wall3(x0, x1, side, deck):
    planes = (16, 17, 18) if side == 'P' else (24, 23, 22)
    y0, y1 = fy(deck) + 1, top(deck)
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            rel = y - y0
            f = WP
            if x % 6 == 0:
                f = COL
            elif x % 6 == 3 and rel == 2:
                f = LPAN
            elif x % 6 in (2, 4) and rel == 0:
                f = VENT
            for z, m in ((planes[0], WP), (planes[1], GRAY), (planes[2], f)):
                if interior(x, y, z):
                    S.set(x, y, z, m)


def twall(x, z0, z1, deck, m=WP):
    for z in range(z0, z1 + 1):
        for y in range(fy(deck) + 1, top(deck) + 1):
            if interior(x, y, z):
                S.set(x, y, z, m)


def lwall(x0, x1, z, deck, m=WP, y0=None, y1=None):
    for x in range(x0, x1 + 1):
        for y in range(fy(deck) + 1 if y0 is None else y0, (top(deck) if y1 is None else y1) + 1):
            if interior(x, y, z):
                S.set(x, y, z, m)


def floor(x0, x1, z0, z1, deck, block):
    y = fy(deck)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if S.solid(x, y, z) and interior(x, y, z):
                S.set(x, y, z, block)


def stairs(lane, x_from, direction, y_first, n):
    facing = 'east' if direction > 0 else 'west'
    for i in range(n):
        x = x_from + i * direction
        y = y_first + i
        for z in lane:
            S.set(x, y, z, f'minecraft:polished_deepslate_stairs[facing={facing}]')
            for h in range(1, 4):
                S.set(x, y + h, z, AIR)
                KEEP.add((x, y + h, z))


def side_cells(x, y):
    """Outermost hull shell cells at (x, y) facing port and starboard, if they are vertical side walls."""
    out = []
    for z in range(W):
        if shell[x, y, z]:
            if z == 0 or not hull[x, y, z - 1]:
                out.append(z)
            break
    for z in range(W - 1, -1, -1):
        if shell[x, y, z]:
            if z == W - 1 or not hull[x, y, z + 1]:
                out.append(z)
            break
    return out


def windows(x0, x1, y0, y1, every=4, width=2, phase=0):
    for x in range(x0, x1 + 1):
        if (x - phase) % every >= width:
            continue
        for y in range(y0, y1 + 1):
            for z in side_cells(x, y):
                S.set(x, y, z, GLASS)


def sign_on(x, y, z, facing, lines):
    S.sign(x, y, z, facing, lines)


# =============================================================================================
# 3. FLOORS, BILGE, CORRIDOR FLOOR LINES
for deck, (x0, x1) in {'C': (9, 95), 'B': (9, 94), 'A': (23, 102)}.items():
    y = fy(deck)
    for x in range(x0, x1 + 1):
        for z in range(W):
            if INTERIOR[x, y, z]:
                S.set(x, y, z, FT)
for x in range(9, 96):
    for z in range(W):
        for y in range(5, 7):
            if INTERIOR[x, y, z]:
                S.set(x, y, z, DTILE)
for deck, (x0, x1) in {'C': (43, 89), 'B': (43, 93), 'A': (24, 74)}.items():
    for x in range(x0, x1 + 1):
        S.set(x, fy(deck), 20, FLS if x % 3 == 0 else FTA)

exec((GEN / 'part_core.py').read_text(encoding='utf-8'))
exec((GEN / 'part_c.py').read_text(encoding='utf-8'))
exec((GEN / 'part_b.py').read_text(encoding='utf-8'))
exec((GEN / 'part_a.py').read_text(encoding='utf-8'))
exec((GEN / 'part_top.py').read_text(encoding='utf-8'))
exec((GEN / 'part_ext.py').read_text(encoding='utf-8'))
exec((GEN / 'part_finish.py').read_text(encoding='utf-8'))

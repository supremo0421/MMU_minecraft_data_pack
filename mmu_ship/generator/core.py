"""Voxel canvas for the MMU ship blueprint.

Local frame: x = stern(0) -> bow, y = up (0 = ground the landing feet stand on), z = port(0) -> starboard.
Every block string is validated against the Minecraft 26.2 block report and the RampDoor custom block list.
"""
import json, re, os
import numpy as np

BLOCK_REPORT = os.environ['MMU_BLOCK_REPORT']

# Custom RampDoor blocks used by the blueprint: name -> {property: [values]} (first value is the default).
CUSTOM = {
    'rampdoor:sf_floor_tile': {}, 'rampdoor:sf_floor_tile_alt': {}, 'rampdoor:sf_drain_grate': {},
    'rampdoor:sf_light_strip_tile': {}, 'rampdoor:sf_maintenance_hatch': {}, 'rampdoor:sf_pipe_service_tile': {},
    'rampdoor:sf_wall_panel': {}, 'rampdoor:sf_wall_panel_dark': {}, 'rampdoor:sf_vent_panel': {},
    'rampdoor:sf_light_panel': {}, 'rampdoor:sf_xbrace_panel': {},
    'rampdoor:sf_tech_column': {'axis': ['y', 'x', 'z']},
    'rampdoor:sf_door_leaf': {'part': ['middle', 'bottom', 'top']},
    'rampdoor:sf_hull_plating': {}, 'rampdoor:sf_hull_plating_dark': {},
    'rampdoor:sf_console': {'facing': ['north', 'south', 'west', 'east']},
    'rampdoor:sf_screen': {'facing': ['north', 'south', 'west', 'east']},
    'rampdoor:sf_canopy_glass': {},
    'rampdoor:sf_canopy_glass_curve': {'facing': ['north', 'south', 'west', 'east'], 'half': ['bottom', 'top']},
    'rampdoor:sf_canopy_glass_slope': {'facing': ['north', 'south', 'west', 'east'], 'half': ['bottom', 'top']},
    'rampdoor:lift_call_button': {'face': ['wall', 'floor', 'ceiling'], 'facing': ['north', 'south', 'west', 'east'],
                                  'powered': ['false', 'true'], 'waterlogged': ['false', 'true']},
    'rampdoor:ramp_controller': {'powered': ['false', 'true']},
}

_report = json.load(open(BLOCK_REPORT))
DEFS = {}
for name, d in _report.items():
    props = d.get('properties', {})
    default = next(s for s in d['states'] if s.get('default')).get('properties', {})
    DEFS[name] = (props, default)
for name, props in CUSTOM.items():
    DEFS[name] = (props, {k: v[0] for k, v in props.items()})

_STATE = re.compile(r'^([a-z0-9_:]+)(?:\[(.*)\])?$')
_cache = {}


def canon(block):
    """Returns the canonical 'name[k=v,...]' with every property spelled out, or raises."""
    if block in _cache:
        return _cache[block]
    m = _STATE.match(block)
    if not m:
        raise ValueError('Bad block string ' + block)
    name = m.group(1)
    if ':' not in name:
        name = 'minecraft:' + name
    if name not in DEFS:
        raise ValueError('Unknown block ' + name)
    props, default = DEFS[name]
    values = dict(default)
    if m.group(2):
        for kv in m.group(2).split(','):
            k, v = kv.split('=')
            if k not in props:
                raise ValueError(f'{name} has no property {k}')
            if v not in props[k]:
                raise ValueError(f'{name}[{k}] cannot be {v}')
            values[k] = v
    out = name + ('[' + ','.join(f'{k}={values[k]}' for k in sorted(values)) + ']' if values else '')
    _cache[block] = out
    return out


def split(state):
    m = _STATE.match(state)
    props = {}
    if m.group(2):
        for kv in m.group(2).split(','):
            k, v = kv.split('=')
            props[k] = v
    return m.group(1), props


AIR = 'minecraft:air'
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east', 'up': 'down', 'down': 'up'}
# Direction vectors in the local frame (x = east, z = south).
DIRS = {'east': (1, 0, 0), 'west': (-1, 0, 0), 'south': (0, 0, 1), 'north': (0, 0, -1), 'up': (0, 1, 0), 'down': (0, -1, 0)}


class Ship:
    def __init__(self, L, H, W):
        self.L, self.H, self.W = L, H, W
        self.palette = [None, AIR]          # 0 = untouched (placed as air), 1 = explicit air
        self.pindex = {AIR: 1}
        self.grid = np.zeros((L, H, W), dtype=np.int32)
        self.tag = np.zeros((L, H, W), dtype=np.int16)   # room id for previews
        self.rooms = {0: None}
        self.block_entities = {}            # (x, y, z) -> nbt dict
        self.lamps, self.panels, self.entrances, self.signs = [], [], [], []
        self.lift = None
        self.ramp = None
        self.reserved = set()               # cells that must stay air at placement (lamp footprints)
        self.labels = []                    # (deck, x, z, text) for plan previews

    # -- palette ------------------------------------------------------------------------------
    def pid(self, block):
        c = canon(block)
        i = self.pindex.get(c)
        if i is None:
            i = len(self.palette)
            self.palette.append(c)
            self.pindex[c] = i
        return i

    def inside(self, x, y, z):
        return 0 <= x < self.L and 0 <= y < self.H and 0 <= z < self.W

    def set(self, x, y, z, block, tag=None):
        if not self.inside(x, y, z):
            raise IndexError((x, y, z, block))
        self.grid[x, y, z] = self.pid(block)
        self.block_entities.pop((x, y, z), None)
        if tag is not None:
            self.tag[x, y, z] = tag

    def get(self, x, y, z):
        if not self.inside(x, y, z):
            return None
        i = self.grid[x, y, z]
        return AIR if i in (0, 1) else self.palette[i]

    def name(self, x, y, z):
        s = self.get(x, y, z)
        return None if s is None else s.split('[')[0]

    def solid(self, x, y, z):
        s = self.get(x, y, z)
        return s is not None and s != AIR

    def fill(self, x0, y0, z0, x1, y1, z1, block, tag=None):
        xa, xb = sorted((x0, x1)); ya, yb = sorted((y0, y1)); za, zb = sorted((z0, z1))
        i = self.pid(block)
        self.grid[xa:xb + 1, ya:yb + 1, za:zb + 1] = i
        for k in [k for k in self.block_entities if xa <= k[0] <= xb and ya <= k[1] <= yb and za <= k[2] <= zb]:
            del self.block_entities[k]
        if tag is not None:
            self.tag[xa:xb + 1, ya:yb + 1, za:zb + 1] = tag

    def clear(self, x0, y0, z0, x1, y1, z1):
        self.fill(x0, y0, z0, x1, y1, z1, AIR)

    def room(self, name, deck, x0, z0, x1, z1, y0, y1):
        rid = len(self.rooms)
        self.rooms[rid] = dict(name=name, deck=deck, box=(x0, y0, z0, x1, y1, z1))
        self.tag[x0:x1 + 1, y0:y1 + 1, z0:z1 + 1] = rid
        return rid

    def be(self, x, y, z, nbt):
        self.block_entities[(x, y, z)] = nbt

    # -- RampDoor devices (local coordinates; the deployer rotates them) ------------------------
    def lamp(self, kind, x, y, z, facing='south', ceiling=False, **settings):
        from shipdefs import lamp_cells
        cells = lamp_cells(kind, (x, y, z), facing, ceiling)
        for c in cells:
            if not self.inside(*c):
                raise IndexError(('lamp', kind, c))
            if self.solid(*c):
                raise ValueError(f'Lamp {kind} at {(x, y, z)} overlaps {self.get(*c)} at {c}')
            if c in self.reserved:
                raise ValueError(f'Lamp {kind} at {(x, y, z)} overlaps another fixture at {c}')
        for c in cells:
            self.grid[c] = 1
            self.reserved.add(c)
        self.lamps.append(dict(kind=kind, pos=[x, y, z], facing=facing, ceiling=ceiling, settings=settings))

    def panel(self, form, x, y, z, facing, floor):
        from shipdefs import panel_cells
        cells = panel_cells(form, (x, y, z), facing)
        for c in cells:
            if self.solid(*c) or c in self.reserved:
                raise ValueError(f'Distribution panel at {(x, y, z)} blocked at {c}: {self.get(*c)}')
        for c in cells:
            self.grid[c] = 1
            self.reserved.add(c)
        self.panels.append(dict(form=form, pos=[x, y, z], facing=facing, floor=floor))

    def sign(self, x, y, z, facing, lines, block='minecraft:dark_oak_wall_sign', glow=True, color='light_blue'):
        self.set(x, y, z, f'{block}[facing={facing}]')
        lines = (list(lines) + ['', '', '', ''])[:4]
        text = {'messages': lines, 'color': color, 'has_glowing_text': 1 if glow else 0}
        self.be(x, y, z, {'id': 'minecraft:sign', 'front_text': text,
                          'back_text': {'messages': ['', '', '', ''], 'color': 'black', 'has_glowing_text': 0},
                          'is_waxed': 1})

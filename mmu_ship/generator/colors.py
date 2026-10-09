"""Average top/side colours per block state, resolved from the 26.2 client assets (and RampDoor textures)."""
import json, os
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image

ASSETS = os.environ.get('MMU_VANILLA_ASSETS', '')
RD_ASSETS = os.environ.get('MMU_MOD_ASSETS', str(Path(__file__).resolve().parents[2] / 'RampDoor/src/main/resources/assets'))

FALLBACK = {
    'rampdoor:lift_call_button': (60, 200, 90), 'rampdoor:ramp_controller': (90, 90, 100),
    'rampdoor:sf_floor_tile': (82, 76, 74), 'rampdoor:sf_floor_tile_alt': (88, 82, 79), 'rampdoor:sf_drain_grate': (60, 58, 60),
    'rampdoor:sf_light_strip_tile': (120, 190, 210), 'rampdoor:sf_maintenance_hatch': (80, 74, 72),
    'rampdoor:sf_pipe_service_tile': (80, 100, 110), 'rampdoor:sf_wall_panel': (214, 214, 212),
    'rampdoor:sf_wall_panel_dark': (70, 72, 76), 'rampdoor:sf_vent_panel': (170, 170, 170), 'rampdoor:sf_light_panel': (170, 225, 230),
    'rampdoor:sf_xbrace_panel': (120, 120, 122), 'rampdoor:sf_tech_column': (60, 110, 120), 'rampdoor:sf_door_leaf': (200, 200, 198),
    'rampdoor:sf_hull_plating': (226, 228, 230), 'rampdoor:sf_hull_plating_dark': (150, 154, 160), 'rampdoor:sf_console': (50, 70, 90),
    'rampdoor:sf_screen': (40, 120, 150),
}
USE_FALLBACK_FOR_CUSTOM = False
TINT = {'grass_block': (124, 189, 107), 'oak_leaves': (90, 150, 60), 'azalea_leaves': (100, 150, 60),
        'water': (60, 90, 200), 'lily_pad': (60, 130, 40), 'vine': (80, 140, 50), 'fern': (90, 150, 70),
        'short_grass': (100, 160, 70), 'tall_grass': (100, 160, 70)}


def _path(ns_id, kind):
    ns, p = ns_id.split(':') if ':' in ns_id else ('minecraft', ns_id)
    root = ASSETS if ns == 'minecraft' else RD_ASSETS
    return os.path.join(root, ns, kind, p)


@lru_cache(None)
def _model(ref):
    path = _path(ref, 'models') + '.json'
    if not os.path.exists(path):
        return {}
    m = json.load(open(path))
    tex = {}
    if 'parent' in m and not m['parent'].startswith('builtin'):
        parent = _model(m['parent'])
        tex.update(parent.get('textures', {}))
        if 'elements' not in m and 'elements' in parent:
            m = dict(m, elements=parent['elements'])
    tex.update(m.get('textures', {}))
    return dict(m, textures=tex)


def _resolve(tex, key, depth=0):
    v = tex.get(key)
    while depth < 10:
        if isinstance(v, dict):
            v = v.get('sprite')
        if v and isinstance(v, str) and v.startswith('#'):
            v = tex.get(v[1:]); depth += 1
            continue
        break
    return v


@lru_cache(None)
def _texcolor(ref):
    path = _path(ref, 'textures') + '.png'
    if not os.path.exists(path):
        return None
    im = np.asarray(Image.open(path).convert('RGBA')).astype(float)
    im = im[:im.shape[1]] if im.shape[0] > im.shape[1] else im   # animated strips: first frame
    a = im[..., 3:4] / 255.0
    if a.sum() < 1:
        return None
    rgb = (im[..., :3] * a).sum(axis=(0, 1)) / a.sum()
    return tuple(int(c) for c in rgb), float(a.mean())


@lru_cache(None)
def block_color(state):
    """Returns ((top rgb), (side rgb), alpha) for a canonical block state string."""
    name = state.split('[')[0]
    short = name.split(':')[1]
    if name in FALLBACK and (USE_FALLBACK_FOR_CUSTOM or not name.startswith('rampdoor:sf_')):
        c = FALLBACK[name]; return c, c, 1.0
    bs_path = _path(name, 'blockstates') + '.json'
    model_ref = None
    if os.path.exists(bs_path):
        bs = json.load(open(bs_path))
        if 'variants' in bs:
            props = dict(kv.split('=') for kv in state[len(name) + 1:-1].split(',')) if '[' in state else {}
            best = None
            for key, v in bs['variants'].items():
                cond = dict(kv.split('=') for kv in key.split(',')) if key else {}
                if all(props.get(k) == val for k, val in cond.items()):
                    best = v; break
            if best is None:
                best = next(iter(bs['variants'].values()))
            model_ref = (best[0] if isinstance(best, list) else best)['model']
        elif 'multipart' in bs:
            part = bs['multipart'][0]['apply']
            model_ref = (part[0] if isinstance(part, list) else part)['model']
    tex = _model(model_ref).get('textures', {}) if model_ref else {}
    top = side = None
    for key in ('top', 'end', 'all', 'texture', 'pane', 'cross', 'plant', 'particle', 'side'):
        r = _resolve(tex, key)
        if r and _texcolor(r):
            top = _texcolor(r); break
    for key in ('side', 'all', 'texture', 'edge', 'pane', 'cross', 'plant', 'particle', 'front', 'top'):
        r = _resolve(tex, key)
        if r and _texcolor(r):
            side = _texcolor(r); break
    if top is None and side is None:
        guess = _texcolor('minecraft:block/' + short) or _texcolor('rampdoor:block/' + short)
        if guess is None:
            return (255, 0, 255), (255, 0, 255), 1.0
        top = side = guess
    top = top or side; side = side or top
    alpha = min(top[1], side[1])
    tc, sc = top[0], side[0]
    for k, t in TINT.items():
        if short == k:
            tc = sc = t
    if 'glass' in short and 'pane' not in short:
        alpha = min(alpha, 0.55)
    return tc, sc, alpha

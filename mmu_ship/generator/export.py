"""Writes the blueprint consumed by RampDoor's ship deployer:
  data/rampdoor/ships/<id>.nbt  : gzip NBT {DataVersion, size[L,H,W], palette[{Name,Properties}], blocks IntArray, block_entities[]}
                                  blocks index = (y * W + z) * L + x, palette 0 = air (every other cell in the box is cleared)
  data/rampdoor/ships/<id>.json : devices (lamps, panels, entrances, lift, ramp) in local coordinates
"""
import gzip, io, json, struct, sys
sys.path.insert(0, '/home/claude/shipgen')
from core import split

DATA_VERSION = 4903


class Byte(int): pass
class Short(int): pass
class Long(int): pass
class Float(float): pass
class IntArray(list): pass


def _mutf8(s):
    out = bytearray()
    for ch in s:
        c = ord(ch)
        if c == 0:
            out += b'\xc0\x80'
        elif c < 0x80:
            out.append(c)
        elif c < 0x800:
            out += bytes((0xC0 | (c >> 6), 0x80 | (c & 0x3F)))
        elif c < 0x10000:
            out += bytes((0xE0 | (c >> 12), 0x80 | ((c >> 6) & 0x3F), 0x80 | (c & 0x3F)))
        else:
            c -= 0x10000
            for u in (0xD800 | (c >> 10), 0xDC00 | (c & 0x3FF)):
                out += bytes((0xE0 | (u >> 12), 0x80 | ((u >> 6) & 0x3F), 0x80 | (u & 0x3F)))
    return bytes(out)


def _tid(v):
    if isinstance(v, bool) or isinstance(v, Byte): return 1
    if isinstance(v, Short): return 2
    if isinstance(v, Long): return 4
    if isinstance(v, int): return 3
    if isinstance(v, Float): return 5
    if isinstance(v, float): return 6
    if isinstance(v, str): return 8
    if isinstance(v, IntArray): return 11
    if isinstance(v, list): return 9
    if isinstance(v, dict): return 10
    raise TypeError(type(v))


def _payload(buf, v):
    t = _tid(v)
    if t == 1: buf.write(struct.pack('>b', int(v)))
    elif t == 2: buf.write(struct.pack('>h', v))
    elif t == 3: buf.write(struct.pack('>i', v))
    elif t == 4: buf.write(struct.pack('>q', v))
    elif t == 5: buf.write(struct.pack('>f', v))
    elif t == 6: buf.write(struct.pack('>d', v))
    elif t == 8:
        b = _mutf8(v); buf.write(struct.pack('>H', len(b))); buf.write(b)
    elif t == 11:
        buf.write(struct.pack('>i', len(v))); buf.write(struct.pack(f'>{len(v)}i', *v))
    elif t == 9:
        et = _tid(v[0]) if v else 0
        buf.write(struct.pack('>bi', et, len(v)))
        for e in v:
            if _tid(e) != et:
                raise TypeError('mixed list')
            _payload(buf, e)
    elif t == 10:
        for k, e in v.items():
            buf.write(struct.pack('>b', _tid(e)))
            kb = _mutf8(k); buf.write(struct.pack('>H', len(kb))); buf.write(kb)
            _payload(buf, e)
        buf.write(b'\x00')


def write_nbt(path, root):
    buf = io.BytesIO()
    buf.write(b'\x0a\x00\x00')
    _payload(buf, root)
    with gzip.open(path, 'wb') as fh:
        fh.write(buf.getvalue())


def typed(v):
    """Converts generator block-entity dicts: small flags -> Byte."""
    if isinstance(v, dict):
        return {k: (Byte(x) if k in ('has_glowing_text', 'is_waxed') else typed(x)) for k, x in v.items()}
    if isinstance(v, list):
        return [typed(x) for x in v]
    return v


def export(S, blueprint_id, out_dir, manifest):
    import numpy as np
    pal = ['minecraft:air']
    remap = np.zeros(len(S.palette), np.int32)
    for i, s in enumerate(S.palette):
        if i < 2:
            continue
        remap[i] = len(pal); pal.append(s)
    idx = remap[S.grid]                                    # (L, H, W)
    flat = np.transpose(idx, (1, 2, 0)).reshape(-1)        # (y, z, x) -> x fastest
    palette = []
    for s in pal:
        name, props = split(s)
        e = {'Name': name}
        if props:
            e['Properties'] = props
        palette.append(e)
    bes = []
    for (x, y, z), nbt in sorted(S.block_entities.items()):
        bes.append({'pos': IntArray([x, y, z]), 'nbt': typed(nbt)})
    root = {'DataVersion': DATA_VERSION, 'size': IntArray([S.L, S.H, S.W]), 'palette': palette,
            'blocks': IntArray(flat.tolist()), 'block_entities': bes}
    write_nbt(f'{out_dir}/{blueprint_id}.nbt', root)
    with open(f'{out_dir}/{blueprint_id}.json', 'w', encoding='utf-8') as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=1)
    return len(pal), int((flat > 0).sum())

"""Mirrors of RampDoor footprints (LampKind.offsets, PanelForm.offsets) so the generator reserves exact cells."""
STEP = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
CCW = {'north': 'west', 'west': 'south', 'south': 'east', 'east': 'north'}
CW = {v: k for k, v in CCW.items()}

KINDS = {'main_panel_light', 'column_strip_light', 'hangar_floodlight', 'shaft_ring_emitter',
         'floor_guidance_strip', 'emergency_light'}


def lamp_local(kind):
    if kind == 'main_panel_light':
        return [(x, 0, z) for z in range(2) for x in range(3)]
    if kind == 'column_strip_light':
        return [(0, 0, 0), (0, 1, 0)]
    if kind == 'hangar_floodlight':
        return [(x, y, z) for y in range(2) for z in range(2) for x in range(2)]
    if kind == 'shaft_ring_emitter':
        return [(x, 0, z) for z in range(5) for x in range(5) if x in (0, 4) or z in (0, 4)]
    return [(0, 0, 0)]


def lamp_cells(kind, root, facing, ceiling):
    assert kind in KINDS, kind
    fx, fz = STEP[facing]
    rx, rz = STEP[CCW[facing]]
    out = []
    for (x, y, z) in lamp_local(kind):
        wy = -y if (kind == 'hangar_floodlight' and ceiling) else y
        out.append((root[0] + x * rx + z * fx, root[1] + wy, root[2] + x * rz + z * fz))
    return out


FORMS = {'wall': (2, 3, 1), 'slim': (2, 3, 1), 'console': (3, 3, 2)}


def panel_cells(form, root, facing):
    w, h, d = FORMS[form]
    fx, fz = STEP[facing]
    rx, rz = STEP[CCW[facing]]
    return [(root[0] + rx * x + fx * z, root[1] + y, root[2] + rz * x + fz * z)
            for z in range(d) for y in range(h) for x in range(w)]

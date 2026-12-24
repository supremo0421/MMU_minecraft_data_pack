"""Build three furnished decks and an underside boarding ladder; retain source."""
from pathlib import Path
import gzip
import json
from collections import deque
import numpy as np
from PIL import Image, ImageDraw
import apply_materials_to_approved_geometry as base
from export_white_surface_schem import NbtReader, decode_varints

ROOT = Path(__file__).resolve().parent
PREFIX = 'spacecraft_240_interior'


def main():
    source = np.load(ROOT / 'spacecraft_material_map_240.approved.npz')['material_ids']
    a = source.copy()
    names = list(base.BLOCK_NAMES)
    colors = list(base.BLOCK_COLORS.tolist())

    def block(name, color):
        names.append('minecraft:' + name)
        colors.append(color)
        return len(names) - 1

    lamp = block('sea_lantern', [174, 246, 231])
    ladder = block('ladder[facing=east,waterlogged=false]', [220, 166, 76])
    blue = block('blue_concrete', [53, 78, 162])
    cyan = block('cyan_concrete', [28, 145, 157])
    orange = block('orange_concrete', [230, 134, 44])
    glass = block('glass', [153, 213, 227])
    chair = block('quartz_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]', [230, 224, 209])
    work = block('crafting_table', [151, 111, 68])

    def box(x0, x1, y0, y1, z0, z1, material):
        a[x0:x1+1, y0:y1+1, z0:z1+1] = material

    floors = [32, 42, 52]
    labels = [
        ['CARGO A', 'WORKSHOP', 'SUPPLIES', 'ENGINEERING', 'CARGO B', 'MAINTENANCE', 'EQUIPMENT', 'POWER CONTROL'],
        ['CREW A', 'CREW B', 'MESS', 'LOUNGE', 'CREW C', 'CREW D', 'MEDICAL', 'HYGIENE'],
        ['NAVIGATION', 'OPERATIONS', 'SCIENCE', 'COMMS', 'BRIEFING', 'OBSERVATION', 'SYSTEMS', 'COMMAND'],
    ]
    spans = [(36, 72), (73, 111), (112, 151), (152, 192)]
    rooms = []
    # Sealed interior modules, kept within the broad central hull.
    for deck, floor in enumerate(floors):
        ceiling = floor + (7 if deck < 2 else 4)
        box(35, 193, floor, ceiling, 42, 70, 1)
        box(36, 192, floor+1, ceiling-1, 43, 69, 0)
        box(36, 192, floor, floor, 43, 69, 3)
        box(36, 192, floor, floor, 54, 58, [orange, cyan, blue][deck])
        for z in [52, 60]:
            box(36, 192, floor+1, ceiling-1, z, z, 1)
        for x in [73, 112, 152]:
            for z0, z1 in [(43, 51), (61, 69)]:
                box(x, x, floor+1, ceiling-1, z0, z1, 1)
        for side, (z0, z1, wall) in enumerate([(43, 51, 52), (61, 69, 60)]):
            for i, (x0, x1) in enumerate(spans):
                door = (x0+x1)//2
                box(door-1, door+1, floor+1, floor+3, wall, wall, 0)
                # Light panels and windows facing the central passage.
                box(x0+3, x0+9, floor+2, floor+3, wall, wall, glass)
                box(door-2, door+2, ceiling, ceiling, z0+3, z0+5, lamp)
                name = labels[deck][side*4+i]
                rooms.append(dict(name=name, deck=deck+1, floor_y=floor,
                                  target=[door, floor+1, (z0+z1)//2]))
                back = z0+1 if side == 0 else z1-1
                if deck == 0:
                    for x in range(x0+4, x1-3, 7):
                        box(x, x+2, floor+1, floor+2, back, back+1, 7)
                    a[x0+3, floor+1, (z0+z1)//2] = work
                elif deck == 1:
                    for x in range(x0+4, x1-3, 8):
                        # Low padded bunks / lounge benches, with a clear center aisle.
                        box(x, x+3, floor+1, floor+1, back, back+1, cyan)
                        box(x, x, floor+1, floor+1, back, back+1, 2)
                else:
                    box(x0+3, x1-3, floor+1, floor+1, back, back, 5)
                    for x in range(x0+5, x1-3, 7):
                        a[x, floor+2, back] = cyan
                        a[x, floor+1, back+2 if side == 0 else back-2] = chair
        for x in range(40, 191, 12):
            box(x, x+2, ceiling, ceiling, 55, 57, lamp)

    # Underside entry: a reinforced tube open at its bottom and onto each deck.
    box(88, 92, 0, 55, 54, 58, 7)
    box(89, 91, 0, 55, 55, 57, 0)
    box(89, 89, 0, 55, 55, 57, ladder)
    for floor in floors:
        box(90, 94, floor+1, floor+3, 55, 57, 0)
        box(90, 94, floor, floor, 55, 57, 2)
    # Luminous underside collar; its center stays open for boarding from below.
    for x, z in [(88, 54), (88, 58), (92, 54), (92, 58)]:
        a[x, 1, z] = lamp

    # Check two-block player clearance and actual walk/climb connectivity.
    passable = (a == 0) | (a == ladder)
    headroom = passable[:, :-1, :] & passable[:, 1:, :]
    def valid(p):
        x, y, z = p
        return 0 <= x < 240 and 0 <= y < 84 and 0 <= z < 114 and headroom[x,y,z]
    def supported(p):
        x,y,z=p
        return a[x,y,z] == ladder or (y > 0 and not passable[x,y-1,z])
    start=(89,0,56)
    seen={start}
    q=deque([start])
    while q:
        x,y,z=q.popleft()
        for dx,dy,dz in [(1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,1,0),(0,-1,0)]:
            p=(x+dx,y+dy,z+dz)
            if p in seen or not valid(p) or not supported(p):
                continue
            if dy and a[x,y,z] != ladder and a[p] != ladder:
                continue
            seen.add(p)
            q.append(p)
    for room in rooms:
        room['reachable_from_underside'] = tuple(room['target']) in seen
    assert all(r['reachable_from_underside'] for r in rooms), rooms
    assert np.all(a[88,0:56,55:58] != 0)

    base.BLOCK_NAMES = names
    raw, _ = base.make_material_schematic(a)
    path = ROOT / (PREFIX + '.schem')
    path.write_bytes(gzip.compress(raw, compresslevel=9, mtime=0))
    _, root = NbtReader(gzip.decompress(path.read_bytes())).root()
    s = root['Schematic']
    decoded = decode_varints(s['Blocks']['Data'], a.size).reshape(85,114,240).transpose(2,0,1)
    assert np.array_equal(a, decoded)
    assert s['Blocks']['Palette'] == dict(zip(names, range(len(names))))
    np.savez_compressed(ROOT / (PREFIX + '.npz'), material_ids=a, block_names=names)
    report = dict(dimensions_xyz=list(a.shape), entry_bottom=[89,0,56],
                  entry_type='Three-wide fixed ladder, ascending from underside',
                  floors_y=floors, rooms=rooms, occupied_blocks=int(np.count_nonzero(a)),
                  changed_blocks=int(np.count_nonzero(a != source)),
                  source_shell_blocks_changed=int(np.count_nonzero((source != 0) & (a != source))),
                  validations=dict(schematic_round_trip=True, all_24_rooms_reachable=True,
                                   two_block_player_clearance=True, ladder_backing=True),
                  game_tested=False)
    (ROOT / (PREFIX + '_manifest.json')).write_text(json.dumps(report, indent=2), encoding='utf-8')

    palette = np.asarray(colors, dtype=np.uint8)
    canvas=Image.new('RGB',(1440,1080),(11,16,22))
    draw=ImageDraw.Draw(canvas)
    font=base.get_font(20)
    draw.text((24,16),'SPACECRAFT / UNDERSIDE BOARDING + THREE DECKS', font=base.get_font(28),fill='white')
    for deck, floor in enumerate(floors):
        top=70+deck*270
        draw.text((24,top),f'DECK {deck+1} / FLOOR Y={floor} / '+['CARGO + ENGINEERING','CREW + LIVING','OPERATIONS + COMMAND'][deck],font=font,fill=(174,246,231))
        # Plan slice at body height reveals rooms, furniture, doors and corridor.
        plan=Image.fromarray(palette[a[33:196,floor+1,40:73].T]).resize((1304,198),Image.Resampling.NEAREST)
        canvas.paste(plan,(40,top+34))
        for side in range(2):
            for i,(x0,x1) in enumerate(spans):
                draw.text((40+(x0-33)*8+12,top+42+side*113), labels[deck][side*4+i],font=base.get_font(15),fill='white',stroke_width=1,stroke_fill='black')
        draw.text((40+(89-33)*8,top+116),'UP',font=base.get_font(14),fill=(255,210,87))
    draw.text((24,891),'CENTER SECTION / ORANGE LADDER CONNECTS ALL DECKS',font=font,fill=(174,246,231))
    section=Image.fromarray(palette[a[:,:,56].T[::-1]]).resize((960,136),Image.Resampling.NEAREST)
    canvas.paste(section,(40,927))
    canvas.save(ROOT / (PREFIX + '_plans.png'))
    print(json.dumps({k:v for k,v in report.items() if k!='rooms'},indent=2))


if __name__ == '__main__':
    main()

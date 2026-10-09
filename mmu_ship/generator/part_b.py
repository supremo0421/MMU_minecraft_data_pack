# =============================================================================================
# 6. B DECK  (floor 13, clear 14..17, ceiling = A floor 18)
f = fy('B')
label('B', 15, 20, '반응로 상부 (캣워크)')
label('B', 31, 9, '화물칸 상부 갤러리')
label('B', 31, 31, '화물칸 상부 갤러리')
lamp('column_strip_light', 24, 14, 9, 'east', False, floor='B', zone='GALLERY')
lamp('column_strip_light', 24, 14, 31, 'east', False, floor='B', zone='GALLERY')
lamp('column_strip_light', 39, 14, 9, 'west', False, floor='B', zone='GALLERY')
lamp('column_strip_light', 39, 14, 31, 'west', False, floor='B', zone='GALLERY')

# corridor walls and room partitions
wall3(53, 61, 'P', 'B'); wall3(53, 61, 'S', 'B')
wall3(78, 93, 'P', 'B'); wall3(78, 93, 'S', 'B')
twall(53, 8, 15, 'B', WPD); twall(53, 25, 32, 'B', WPD)
twall(62, 8, 18, 'B'); twall(62, 22, 32, 'B')
twall(77, 8, 18, 'B'); twall(77, 22, 32, 'B')
twall(87, 8, 15, 'B'); twall(87, 25, 32, 'B')
door_long(57, 'B', 'P', 'b_lifesupport')
door_long(57, 'B', 'S', 'b_systems')
door_long(81, 'B', 'P', 'b_hygiene')
door_long(81, 'B', 'S', 'b_cabin1')
door_long(89, 'B', 'P', 'b_cabin2')
door_long(89, 'B', 'S', 'b_cabin3')
for x in (54, 80, 88):
    ceiling_panel(x, 21, 'B', 'CORRIDOR', facing='east')
windows(63, 76, 15, 16, every=3, width=2, phase=0)
windows(78, 93, 15, 16, every=4, width=2, phase=2)
windows(54, 61, 15, 16, every=4, width=2, phase=1)
label('B', 57, 20, '통로')

# life support x54..61 z8..15
S.room('생명 유지실', 'B', 54, 8, 61, 15, 14, 17)
floor(54, 61, 8, 15, 'B', PIPE)
for cx in (56, 59):
    for y in range(14, 18):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                x, z = cx + dx, 11 + dz
                if (dx, dz) == (0, 0):
                    S.set(x, y, z, 'minecraft:water')
                elif interior(x, y, z):
                    S.set(x, y, z, GLASS if y < 17 else IRON)
for x in range(54, 62):
    furn(x, 17, 9, f'{ROD}[facing=east]')
for x in (54, 61):
    furn(x, 14, 9, 'minecraft:waxed_copper_bulb[lit=true]'); furn(x, 14, 14, 'minecraft:cauldron')
for z in (9, 10, 12, 13):
    furn(54, 15, z, VENT)
ceiling_panel(56, 13, 'B', 'LIFE_SUPPORT', facing='south')
label('B', 57, 9, '생명 유지실')

# systems control x54..61 z25..32
S.room('시스템 제어실', 'B', 54, 25, 61, 32, 14, 17)
for x in range(55, 61):
    for y in (15, 16):
        for z in (32, 31):
            if interior(x, y, z) and (z == 31 and not interior(x, y, 32) or z == 32):
                S.set(x, y, z, f'{SCREEN}[facing=north]'); break
for x in range(55, 61):
    furn(x, 14, 29, f'{CONSOLE}[facing=south]')
    furn(x, 14, 28, 'minecraft:quartz_stairs[facing=north]') if x % 2 == 0 else None
for z in range(26, 32):
    furn(54, 14, z, WPD); furn(54, 15, z, 'minecraft:waxed_copper_bulb[lit=true]' if z % 2 else WPD)
ceiling_panel(56, 27, 'B', 'SYSTEMS')
label('B', 57, 30, '시스템 제어실')

# common hall x63..76 (mess + galley port, lounge starboard)
S.room('중앙 홀', 'B', 63, 8, 76, 32, 14, 17)
floor(63, 76, 8, 18, 'B', FTA)
floor(63, 76, 22, 32, 'B', FTA)
for z in range(8, 18):
    furn(63, 14, z, ['minecraft:smoker[facing=east]', 'minecraft:furnace[facing=east]', 'minecraft:barrel[facing=east]',
                     'minecraft:water_cauldron[level=3]', 'minecraft:smooth_quartz', 'minecraft:barrel[facing=east]'][z % 6])
    furn(63, 16, z, 'minecraft:spruce_trapdoor[facing=east,half=top,open=true]') if z % 3 == 0 else None
for tz, (c1, c2) in ((10, (9, 12)), (15, (14, 17))):
    for x in range(66, 74):
        furn(x, 14, tz, 'minecraft:smooth_quartz_slab[type=top]')
        furn(x, 14, tz + 1 if tz + 1 not in (c2,) else tz, 'minecraft:smooth_quartz_slab[type=top]')
    for x in range(66, 74, 2):
        furn(x, 14, c1, 'minecraft:quartz_stairs[facing=north]')
        furn(x, 14, c2, 'minecraft:quartz_stairs[facing=south]')
for x in (65, 74):
    for z in (18, 22):
        for y in range(14, 18):
            S.set(x, y, z, COL)
# lounge
for x in range(66, 74):
    furn(x, 14, 30, 'minecraft:light_gray_wool' if x in (66, 73) else 'minecraft:white_wool')
    furn(x, 15, 31, 'minecraft:light_gray_wool') if False else None
for x in range(67, 73):
    furn(x, 14, 29, 'minecraft:quartz_stairs[facing=south]')
for z in range(25, 29):
    furn(66, 14, z, 'minecraft:quartz_stairs[facing=west]'); furn(73, 14, z, 'minecraft:quartz_stairs[facing=east]')
for x in range(68, 72):
    for z in (26, 27):
        furn(x, 14, z, 'minecraft:smooth_stone_slab[type=bottom]')
for x in range(64, 77):
    for z in range(23, 32):
        if free(x, 14, z) and interior(x, 14, z) and S.solid(x, 13, z):
            S.set(x, 14, z, 'minecraft:cyan_carpet' if (66 <= x <= 73 and 24 <= z <= 31) else 'minecraft:light_gray_carpet')
for (x, z) in ((64, 23), (76, 23), (64, 31), (76, 31), (64, 9), (76, 9)):
    furn(x, 14, z, 'minecraft:potted_flowering_azalea_bush')
furn(70, 15, 32, f'{SCREEN}[facing=north]') if False else None
for x in range(68, 72):
    for y in (15, 16):
        for z in (32, 31):
            if interior(x, y, z) and S.get(x, y, z) in (AIR,) and not interior(x, y, z + 1):
                S.set(x, y, z, f'{SCREEN}[facing=north]'); break
ceiling_panel(66, 11, 'B', 'MESS'); ceiling_panel(71, 11, 'B', 'MESS')
ceiling_panel(66, 26, 'B', 'LOUNGE'); ceiling_panel(71, 26, 'B', 'LOUNGE')
label('B', 69, 12, '식당·주방')
label('B', 69, 28, '라운지')

# hygiene x78..86 z8..15
S.room('위생실', 'B', 78, 8, 86, 15, 14, 17)
floor(78, 86, 8, 15, 'B', GRATE)
for x0 in (79, 82, 85):
    for z in (8, 9, 10):
        for y in range(14, 17):
            if interior(x0 - 1, y, z) and free(x0 - 1, y, z):
                S.set(x0 - 1, y, z, 'minecraft:white_stained_glass_pane')
    furn(x0, 17, 9, 'minecraft:iron_trapdoor[facing=south,half=top]')
for x in (80, 83, 86):
    furn(x, 14, 13, 'minecraft:water_cauldron[level=3]')
    furn(x, 15, 14, 'minecraft:glass_pane') if False else None
ceiling_panel(80, 11, 'B', 'HYGIENE')
label('B', 82, 12, '위생실')


def cabin(x0, x1, z0, z1, side, name, deck='B', bed='light_blue'):
    """Two beds against the hull, desk with chair, wardrobe, plant, carpet."""
    fl = fy(deck); y = fl + 1
    outer = z0 if side == 'P' else z1
    inner = z1 if side == 'P' else z0
    step = 1 if side == 'P' else -1
    head = 'north' if side == 'P' else 'south'          # bed head toward the hull
    placed = 0
    for bx in (x0 + 1, x0 + 3):
        hz = outer + (0 if interior(bx, y, outer) else step)
        fz = hz + step
        if free(bx, y, hz) and free(bx, y, fz) and interior(bx, y, hz) and interior(bx, y, fz):
            S.set(bx, y, hz, f'minecraft:{bed}_bed[facing={head},part=head]')
            S.set(bx, y, fz, f'minecraft:{bed}_bed[facing={head},part=foot]')
            placed += 1
    dx = x1 - 1
    furn(dx, y, outer + step, 'minecraft:smooth_quartz_slab[type=top]') or furn(dx, y, outer + 2 * step, 'minecraft:smooth_quartz_slab[type=top]')
    furn(dx - 1, y, outer + step, f'minecraft:quartz_stairs[facing={"east"}]')
    furn(x1, y, outer + step * 3, 'minecraft:barrel[facing=west]')
    furn(x1, y + 1, outer + step * 3, 'minecraft:barrel[facing=west]')
    furn(x0, y, inner - step, 'minecraft:potted_azalea_bush')
    for x in range(x0, x1 + 1):
        for z in range(min(z0, z1), max(z0, z1) + 1):
            if free(x, y, z) and interior(x, y, z) and S.solid(x, fl, z):
                S.set(x, y, z, 'minecraft:light_gray_carpet' if (x + z) % 2 else 'minecraft:white_carpet')
    return placed


S.room('객실 1', 'B', 78, 25, 86, 32, 14, 17); cabin(78, 86, 25, 32, 'S', '객실 1')
ceiling_panel(80, 27, 'B', 'CABINS', brightness=30)
S.room('객실 2', 'B', 88, 9, 93, 15, 14, 17)
lamp('column_strip_light', 88, 15, 13, 'east', False, floor='B', zone='CABINS', brightness=26)
cabin(88, 93, 9, 15, 'P', '객실 2')
S.room('객실 3', 'B', 88, 25, 93, 31, 14, 17)
lamp('column_strip_light', 88, 15, 27, 'east', False, floor='B', zone='CABINS', brightness=26)
cabin(88, 93, 25, 31, 'S', '객실 3')
label('B', 82, 29, '객실 1'); label('B', 90, 12, '객실 2'); label('B', 90, 28, '객실 3')

# =============================================================================================
# 7. A DECK  (floor 18, clear 19..23, ceiling 24 aft of the canopy; canopy rooms clear 19..24)
f = fy('A')
for x in range(23, 75):
    for z in range(W):
        if INTERIOR[x, 24, z] and not (SX[0] <= x <= SX[1] and SZ[0] <= z <= SZ[1]):
            if not (46 <= x <= 51 and z in LANE1):
                S.set(x, 24, z, FT)
for x in range(43, 48):
    for z in range(11, 16):
        if not (SX[0] <= x <= SX[1] and SZ[0] <= z <= SZ[1]):
            S.set(x, 24, z, WPD)

ceiling_panel(49, 22, 'A', 'CORE', facing='east')

# crew quarters x24..42
wall3(24, 42, 'P', 'A'); wall3(24, 42, 'S', 'A')
twall(33, 8, 15, 'A'); twall(33, 25, 32, 'A')
twall(42, 8, 15, 'A', WPD); twall(42, 25, 32, 'A', WPD)
door_long(28, 'A', 'P', 'a_crew1'); door_long(37, 'A', 'P', 'a_crew2')
door_long(28, 'A', 'S', 'a_crew3'); door_long(37, 'A', 'S', 'a_crew4')
for i, (x0, x1, z0, z1, side) in enumerate(((24, 32, 8, 15, 'P'), (34, 41, 8, 15, 'P'), (24, 32, 25, 32, 'S'), (34, 41, 25, 32, 'S'))):
    S.room(f'승무원실 {i + 1}', 'A', x0, z0, x1, z1, 19, 23)
    cabin(x0, x1, z0, z1, side, f'승무원실 {i + 1}', deck='A', bed=['cyan', 'blue', 'light_gray', 'gray'][i])
    ceiling_panel(x0 + 2, (z0 + 2) if side == 'P' else (z0 + 2), 'A', 'CREW', brightness=30)
    label('A', (x0 + x1) // 2, (z0 + z1) // 2, f'승무원실 {i + 1}')
for x in (26, 35):
    ceiling_panel(x, 21, 'A', 'CORRIDOR', facing='east')
windows(24, 41, 20, 21, every=4, width=2, phase=2)

# forward corridor x53..71
wall3(53, 71, 'P', 'A'); wall3(53, 71, 'S', 'A')
twall(53, 8, 15, 'A', WPD); twall(53, 25, 32, 'A', WPD)
twall(63, 8, 15, 'A'); twall(63, 25, 32, 'A')
door_long(57, 'A', 'P', 'a_medical'); door_long(67, 'A', 'P', 'a_captain')
door_long(57, 'A', 'S', 'a_research'); door_long(67, 'A', 'S', 'a_briefing')
for x in (55, 63):
    ceiling_panel(x, 21, 'A', 'CORRIDOR', facing='east')
windows(54, 71, 20, 21, every=4, width=2, phase=0)
label('A', 62, 20, '통로')

# medical bay x54..62 z8..15
S.room('의무실', 'A', 54, 8, 62, 15, 19, 23)
floor(54, 62, 8, 15, 'A', FTA)
for bx in (55, 58, 61):
    hz = 9 if interior(bx, 19, 9) else 10
    furn(bx, 19, hz, 'minecraft:white_bed[facing=north,part=head]')
    furn(bx, 19, hz + 1, 'minecraft:white_bed[facing=north,part=foot]')
    for z in (hz, hz + 1, hz + 2):
        for y in (19, 20, 21):
            furn(bx + 1, y, z, 'minecraft:white_stained_glass_pane') if bx < 61 else None
    furn(bx, 20, hz - 1, f'{SCREEN}[facing=south]') if interior(bx, 20, hz - 1) else None
for x, blk in ((54, 'minecraft:brewing_stand'), (56, 'minecraft:water_cauldron[level=3]'), (58, 'minecraft:chest[facing=north]'),
               (60, 'minecraft:barrel[facing=north]')):
    furn(x, 19, 14, 'minecraft:smooth_quartz')
    furn(x, 20, 14, blk)
furn(59, 19, 13, IRON); furn(59, 20, 13, 'minecraft:smooth_quartz_slab[type=bottom]')
ceiling_panel(55, 11, 'A', 'MEDICAL', color=0xe8ffff); ceiling_panel(59, 11, 'A', 'MEDICAL', color=0xe8ffff)
label('A', 58, 12, '의무실')

# research lab x54..62 z25..32
S.room('연구실', 'A', 54, 25, 62, 32, 19, 23)
floor(54, 62, 25, 32, 'A', FTA)
for x in range(55, 62):
    furn(x, 19, 28, 'minecraft:smooth_stone_slab[type=top]')
for x, blk in ((55, 'minecraft:brewing_stand'), (57, 'minecraft:enchanting_table'), (59, 'minecraft:brewing_stand'), (61, 'minecraft:lectern[facing=north]')):
    furn(x, 20, 28, blk) if blk != 'minecraft:lectern[facing=north]' else furn(x, 19, 27, blk)
for tx in (55, 59):
    for y in (19, 20, 21):
        for dx in (0, 1):
            for dz in (0, 1):
                x, z = tx + dx, 31 + dz
                if not interior(x, y, z):
                    continue
                if y == 21:
                    S.set(x, y, z, 'minecraft:smooth_quartz_slab[type=bottom]')
                else:
                    S.set(x, y, z, 'minecraft:sea_pickle[pickles=4,waterlogged=true]' if y == 19 else 'minecraft:water')
for x in range(54, 63):
    for z in (30,):
        pass
for x in range(56, 62, 2):
    for y in (20, 21):
        for z in (32, 31):
            if interior(x, y, z) and not interior(x, y, z + 1) and S.get(x, y, z) == AIR:
                S.set(x, y, z, f'{SCREEN}[facing=north]'); break
ceiling_panel(55, 26, 'A', 'RESEARCH'); ceiling_panel(59, 26, 'A', 'RESEARCH')
label('A', 58, 29, '연구실')

# captain's quarters x64..71 z8..15
S.room('함장실', 'A', 64, 8, 71, 15, 19, 23)
floor(64, 71, 8, 15, 'A', FTA)
for bx in (65, 66):
    hz = 9 if interior(bx, 19, 9) else 10
    S.set(bx, 19, hz, 'minecraft:red_bed[facing=north,part=head]'); S.set(bx, 19, hz + 1, 'minecraft:red_bed[facing=north,part=foot]')
for x in range(68, 72):
    furn(x, 19, 9, 'minecraft:bookshelf') or furn(x, 19, 10, 'minecraft:bookshelf')
furn(70, 19, 12, 'minecraft:dark_oak_slab[type=top]'); furn(69, 19, 12, 'minecraft:dark_oak_slab[type=top]')
furn(70, 20, 12, 'minecraft:lectern[facing=west]') if False else None
furn(69, 19, 13, 'minecraft:dark_oak_stairs[facing=south]')
furn(71, 19, 13, 'minecraft:jukebox'); furn(64, 19, 14, 'minecraft:potted_flowering_azalea_bush')
for x in range(64, 72):
    for z in range(8, 16):
        if free(x, 19, z) and interior(x, 19, z) and S.solid(x, 18, z):
            S.set(x, 19, z, 'minecraft:red_carpet' if 1 <= (z - 8) <= 5 and 65 <= x <= 70 else 'minecraft:gray_carpet')
ceiling_panel(66, 11, 'A', 'CAPTAIN', brightness=34, color=0xffe6c0)
label('A', 68, 12, '함장실')

# briefing room x64..71 z25..32
S.room('브리핑실', 'A', 64, 25, 71, 32, 19, 23)
for x in range(65, 70):
    for z in (28, 29):
        furn(x, 19, z, 'minecraft:smooth_quartz_slab[type=top]')
for x in range(65, 70):
    furn(x, 19, 27, 'minecraft:quartz_stairs[facing=north]'); furn(x, 19, 30, 'minecraft:quartz_stairs[facing=south]')
for z in range(27, 31):
    for y in (20, 21):
        S.set(71, y, z, f'{SCREEN}[facing=west]')
furn(67, 20, 28, 'minecraft:end_rod[facing=up]')
ceiling_panel(66, 27, 'A', 'BRIEFING')
label('A', 67, 29, '브리핑실')

# bulkhead E x72..74 (3 thick) with door into the observation lounge
for x in (72, 73, 74):
    for y in range(19, 25):
        for z in range(W):
            if INTERIOR[x, y, z]:
                S.set(x, y, z, GRAY if x == 73 else WP)
door_trans(72, 73, 74, 19, 'A', 'a_observation')

# observation lounge x75..88 and bridge x89..102 under the canopy
# every hull-skin cell between the floor ring and the roof plate becomes glass, including the diagonal step
# corners where the hull narrows, so the window reads as one seamless sheet from inside and outside
CANOPY = set()
SKIN = {HULL, HULLD, WHITE, QUARTZ, GRAY, LGRAY}
for x in range(75, 104):
    for y in range(19, 25):
        for z in range(W):
            if shell[x, y, z] and S.name(x, y, z) in SKIN:
                S.set(x, y, z, CGLASS); CANOPY.add((x, y, z))
# curved glass wraps the bottom edge of the frameless canopy (port, starboard and the nose)
STEP4 = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
for x in range(75, 104):
    for z in range(W):
        if hull[x, 18, z] or (x, 19, z) not in CANOPY:
            continue
        outs = [d for d, (dx, dz) in STEP4.items() if not (0 <= x + dx < L and 0 <= z + dz < W and hull[x + dx, 19, z + dz])]
        if not outs:
            continue
        d = 'east' if 'east' in outs and (len(outs) == 1 or x >= 99) else next(o for o in outs if o != 'east') if any(o != 'east' for o in outs) else 'east'
        dx, dz = STEP4[d]
        if hull[x - dx, 18, z - dz]:
            S.set(x, 18, z, f'{CURVE}[facing={d},half=bottom]')
# dark band under the lower edge of the glass: one row of dark plating below every lowest glass cell
for x in range(75, 104):
    for z in range(W):
        low = next((y for y in range(17, 25) if str(S.get(x, y, z)).startswith('rampdoor:sf_canopy_glass')), None)
        if low is None:
            continue
        y = low - 1
        if shell[x, y, z] and not interior(x, y, z):
            S.set(x, y, z, DARK)
        st = S.get(x, low, z)
        if '_curve[' in st:
            # the curve hangs past the hull: darken the plating it sweeps into and the row under it
            d = st.split('facing=')[1].split(',')[0]
            dx, dz = STEP4[d]
            for yy in (low, low - 1):
                if shell[x - dx, yy, z - dz] and not interior(x - dx, yy, z - dz) and S.name(x - dx, yy, z - dz) != AIR:
                    S.set(x - dx, yy, z - dz, DARK)
S.room('전망 라운지', 'A', 75, 6, 88, 34, 19, 24)
floor(75, 88, 0, 40, 'A', FTA)
for x in range(77, 87):
    for side, (zz, facing) in (('P', (None, 'south')), ('S', (None, 'north'))):
        rng = range(0, ZC) if side == 'P' else range(W - 1, ZC, -1)
        edge = next((z for z in rng if interior(x, 19, z)), None)
        if edge is None:
            continue
        step = 1 if side == 'P' else -1
        if x % 4 != 0:
            furn(x, 19, edge + step, f'minecraft:quartz_stairs[facing={facing}]')
        else:
            furn(x, 19, edge + step, 'minecraft:potted_flowering_azalea_bush')
for x in range(78, 86, 3):
    for z in (13, 27):
        furn(x, 19, z, 'minecraft:smooth_stone_slab[type=bottom]')
for z in range(16, 25):
    furn(76, 19, z, 'minecraft:smooth_quartz' if z not in (19, 20, 21) else AIR) if z not in (19, 20, 21) else None
    if z not in (19, 20, 21):
        furn(76, 20, z, 'minecraft:smooth_quartz_slab[type=bottom]')
for x in range(75, 89):
    for z in range(W):
        if free(x, 19, z) and interior(x, 19, z) and S.solid(x, 18, z) and 10 <= z <= 30 and not (19 <= z <= 21):
            S.set(x, 19, z, 'minecraft:light_blue_carpet' if (x + z) % 7 else 'minecraft:white_carpet')
for x in (78, 84):
    for z in (12, 26):
        lamp('main_panel_light', x, 24, z, 'south', True, floor='A', zone='OBSERVATION', brightness=36)
label('A', 81, 20, '전망 라운지')

S.room('함교', 'A', 89, 6, 102, 34, 19, 24)
for x in range(92, 97):
    for z in range(16, 25):
        if interior(x, 19, z):
            S.set(x, 19, z, 'minecraft:smooth_quartz_slab[type=bottom]')
S.set(94, 19, 20, 'minecraft:smooth_quartz'); S.set(94, 20, 20, 'minecraft:quartz_stairs[facing=west]')
S.set(94, 20, 19, 'minecraft:iron_trapdoor[facing=south,half=bottom,open=true]')
S.set(94, 20, 21, 'minecraft:iron_trapdoor[facing=north,half=bottom,open=true]')
for z in range(14, 27):
    for x in (99, 100):
        if interior(x, 19, z):
            furn(x, 19, z, f'{CONSOLE}[facing=west]') if x == 99 and z % 3 != 0 else None
    furn(98, 19, z, 'minecraft:quartz_stairs[facing=west]') if z % 3 == 1 else None
for z in range(9, 32):
    for x in (90, 91):
        pass
for x in range(90, 97, 2):
    for z, fc in ((10, 'south'), (30, 'north')):
        edge = z
        while not interior(x, 19, edge) and 0 < edge < W - 1:
            edge += 1 if fc == 'south' else -1
        furn(x, 19, edge, f'{CONSOLE}[facing={fc}]')
for z in range(18, 23):
    furn(90, 19, z, 'minecraft:smooth_quartz_slab[type=top]')
furn(90, 20, 20, 'minecraft:light_blue_stained_glass'); furn(90, 21, 20, 'minecraft:end_rod[facing=up]')
lamp('main_panel_light', 92, 24, 12, 'south', True, floor='A', zone='BRIDGE', brightness=40)
lamp('main_panel_light', 92, 24, 26, 'south', True, floor='A', zone='BRIDGE', brightness=40)
lamp('main_panel_light', 97, 24, 19, 'south', True, floor='A', zone='BRIDGE', brightness=40)
lamp('emergency_light', 89, 23, 20, 'east', False, floor='A', zone='BRIDGE', power=False) if False else None
label('A', 95, 14, '함교')
label('A', 94, 20, '함장석')

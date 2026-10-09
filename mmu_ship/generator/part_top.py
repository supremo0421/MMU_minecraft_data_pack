# =============================================================================================
# 8. TOWER (T1 comms, T2 command deck) and SKY LOUNGE on the roof (roof y=25)
TX0, TX1, TZ0, TZ1 = 40, 55, 10, 30
for x in range(TX0, TX1 + 1):
    for z in range(TZ0, TZ1 + 1):
        edge = x in (TX0, TX1) or z in (TZ0, TZ1)
        for y in range(26, 30):
            if edge:
                win = (y in (27, 28)) and ((x - TX0) % 4 in (1, 2) if z in (TZ0, TZ1) else (z - TZ0) % 4 in (1, 2))
                S.set(x, y, z, GLASS if win else (COL if (x in (TX0, TX1) and z in (TZ0, TZ1)) else HULL))
            elif not (43 <= x <= 47 and 11 <= z <= 15) and (x, y, z) not in S.reserved:
                if S.get(x, y, z) is None or True:
                    if not (46 <= x <= 51 and z in LANE1 and y <= 27):
                        S.set(x, y, z, AIR) if S.name(x, y, z) not in ('rampdoor:lift_call_button', 'minecraft:dark_oak_wall_sign',
                                                                         'rampdoor:sf_door_leaf', 'rampdoor:sf_tech_column',
                                                                         'rampdoor:sf_light_panel', 'rampdoor:sf_wall_panel_dark') else None
        S.set(x, 30, z, HULL if edge else FT)
        if x != TX0 and x != TX1 and z != TZ0 and z != TZ1:
            S.set(x, 25, z, FTA if S.get(x, 25, z) not in (AIR,) else AIR)
S.room('통신·센서실', 'T1', TX0 + 1, TZ0 + 1, TX1 - 1, TZ1 - 1, 26, 29)
for x in range(43, 48):          # lift landing frame on the lobby side (z=16) at T1
    for y in range(26, 30):
        if S.get(x, y, 16) == AIR and (x, y, 16) not in KEEP:
            S.set(x, y, 16, WP)
for x in range(46, 52):          # rail around the stair hole
    furn(x, 26, 25, BARS); furn(x, 26, 28, BARS)
for z in LANE1:
    furn(45, 26, z, BARS)
# T1 -> T2 stairs along the port wall: x49..52 z11..12 (y26..29), arrive x53
for i in range(4):
    x, y = 49 + i, 26 + i
    for z in (11, 12):
        S.set(x, y, z, 'minecraft:polished_deepslate_stairs[facing=east]')
        for h in range(1, 4):
            if S.inside(x, y + h, z):
                S.set(x, y + h, z, AIR)
                KEEP.add((x, y + h, z))
for x in range(49, 53):
    furn(x, 26, 13, BARS) if x < 52 else None
# comms room furniture
for x in range(41, 55, 2):
    furn(x, 26, 29, f'{CONSOLE}[facing=north]') if not (46 <= x <= 52) else None
for x in range(41, 55):
    for y in (27, 28):
        if S.get(x, y, 30) == HULL:
            S.set(x, y, 30, f'{SCREEN}[facing=north]') if x % 3 == 0 else None
for z in range(17, 25):
    furn(41, 26, z, WPD); furn(41, 27, z, 'minecraft:waxed_copper_bulb[lit=true]' if z % 2 else WPD)
for x in range(49, 53):
    for z in (19, 20, 21):
        furn(x, 26, z, 'minecraft:smooth_quartz_slab[type=top]')
furn(50, 27, 20, 'minecraft:light_blue_stained_glass'); furn(51, 27, 20, 'minecraft:end_rod[facing=up]')
for x, z in ((42, 18), (49, 23)):
    lamp('main_panel_light', x, 29, z, 'south', True, floor='T1', zone='COMMS')
label('T1', 47, 22, '통신·센서실')
label('T1', 45, 13, '승강기')
label('T1', 48, 27, '계단')

# sky lounge x56..68 z12..28 (glass walls + glass roof), opening from the tower
for x in range(56, 69):
    for z in range(12, 29):
        edge = x == 68 or z in (12, 28)
        for y in range(26, 29):
            S.set(x, y, z, (GLASS if (x + z) % 5 else WHITE) if edge else AIR)
        S.set(x, 29, z, WHITE if (edge or x % 4 == 0 or z % 4 == 0) else GLASS)
        S.set(x, 25, z, FTA)
for z in range(18, 23):
    for y in range(26, 29):
        S.set(TX1, y, z, AIR)
S.room('스카이 라운지', 'T1', 56, 13, 67, 27, 26, 28)
for z in range(14, 27):
    furn(66, 26, z, 'minecraft:quartz_stairs[facing=east]') if z not in (19, 20, 21) else None
for x in range(58, 66):
    furn(x, 26, 14, 'minecraft:quartz_stairs[facing=north]') if x % 3 else furn(x, 26, 14, 'minecraft:potted_flowering_azalea_bush')
    furn(x, 26, 26, 'minecraft:quartz_stairs[facing=south]') if x % 3 else furn(x, 26, 26, 'minecraft:potted_flowering_azalea_bush')
for x in range(60, 64):
    for z in (19, 20, 21):
        furn(x, 26, z, 'minecraft:smooth_stone_slab[type=bottom]')
lamp('column_strip_light', 56, 26, 15, 'east', False, floor='T1', zone='SKY')
lamp('column_strip_light', 56, 26, 25, 'east', False, floor='T1', zone='SKY')
for x in range(57, 68):
    for z in range(13, 28):
        if free(x, 26, z):
            S.set(x, 26, z, 'minecraft:cyan_carpet' if 15 <= z <= 25 and 59 <= x <= 65 else 'minecraft:light_gray_carpet')
label('T1', 62, 20, '스카이 라운지')

# T2 command deck x42..54 z10..30, glass band y31..33, roof y34
for x in range(42, 55):
    for z in range(TZ0, TZ1 + 1):
        edge = x in (42, 54) or z in (TZ0, TZ1)
        for y in range(31, 34):
            S.set(x, y, z, (GLASS if y < 33 else HULL) if edge else AIR)
        S.set(x, 34, z, HULL if (x + z) % 6 else QUARTZ)
    for z in (11, 12):
        if 49 <= x <= 52:
            S.set(x, 30, z, AIR)
for x in range(42, 55):
    for z in (TZ0, TZ1):
        if x % 4 == 0:
            for y in range(31, 33):
                S.set(x, y, z, WHITE)
S.room('지휘실', 'T2', 43, 11, 53, 29, 31, 33)
for x in range(47, 50):
    for z in range(19, 22):
        furn(x, 31, z, 'minecraft:smooth_quartz_slab[type=top]')
furn(48, 32, 20, 'minecraft:light_blue_stained_glass')
for x, z, fc in ((46, 20, 'east'), (50, 20, 'west'), (48, 18, 'south'), (48, 22, 'north')):
    furn(x, 31, z, f'minecraft:quartz_stairs[facing={ {"east": "west", "west": "east", "south": "north", "north": "south"}[fc] }]')
for x in range(44, 53, 2):
    furn(x, 31, 28, f'{CONSOLE}[facing=north]')
    furn(x, 31, 14, f'{CONSOLE}[facing=south]') if x < 49 else None
lamp('main_panel_light', 46, 33, 19, 'south', True, floor='T2', zone='COMMAND')
label('T2', 48, 24, '지휘실')

# top cap, sensor dish and antenna
for x in range(45, 52):
    for z in range(15, 26):
        S.set(x, 35, z, WHITE if x in (45, 51) or z in (15, 25) else HULL)
for x in range(46, 51):
    for z in range(17, 24):
        if (x - 48) ** 2 + (z - 20) ** 2 <= 6:
            S.set(x, 36, z, LGRAY)
for y in range(36, 45):
    S.set(48, y, 20, f'{ROD}[facing=up]' if y == 44 else ('minecraft:end_rod[facing=up]' if y >= 42 else IRON))
for z in (17, 23):
    S.set(48, 36, z, 'minecraft:end_rod[facing=up]')

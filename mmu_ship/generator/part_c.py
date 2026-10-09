# =============================================================================================
# 5. C DECK  (floor 7, clear 8..12)
f = fy('C')

# --- 5a engine room x9..20, double height (C+B, clear 8..17), reactor core ------------------------
S.room('기관실', 'C', 9, 8, 20, 32, 8, 17)
for x in range(9, 21):
    for z in range(W):
        if INTERIOR[x, 13, z]:
            S.set(x, 13, z, GRATE if (z <= 11 or z >= 29 or x <= 10) else AIR)
for x in range(11, 21):
    for z in (12, 28):
        if S.get(x, 13, z - (1 if z == 12 else -1)) != AIR:
            S.set(x, 14, z, BARS)
for z in range(12, 29):
    S.set(11, 14, z, BARS)
for y in range(8, 18):
    for x in range(13, 18):
        for z in range(18, 23):
            edge = x in (13, 17) or z in (18, 22)
            corner = x in (13, 17) and z in (18, 22)
            if corner:
                S.set(x, y, z, IRON if y % 3 else DARK)
            elif edge:
                S.set(x, y, z, 'minecraft:orange_stained_glass' if 9 <= y <= 16 else DARK)
            else:
                S.set(x, y, z, 'minecraft:shroomlight' if y % 2 else 'minecraft:magma_block')
for x in range(12, 19):
    for z in range(17, 24):
        S.set(x, 8, z, DARK if (x + z) % 2 else IRON)
for x, z in ((12, 17), (12, 23), (18, 17), (18, 23)):
    for y in range(9, 18):
        S.set(x, y, z, 'minecraft:iron_chain[axis=y]')
for z in (15, 25):
    for x in range(9, 13):
        S.set(x, 10, z, f'{ROD}[facing=east]')
        S.set(x, 15, z, f'{ROD}[facing=east]')
for x in range(13, 18):
    furn(x, 8, 13, f'{CONSOLE}[facing=south]')
    furn(x, 8, 27, f'{CONSOLE}[facing=north]')
for x in (13, 15, 17):
    furn(x, 9, 9, f'{SCREEN}[facing=south]') or furn(x, 9, 10, f'{SCREEN}[facing=south]')
    furn(x, 9, 31, f'{SCREEN}[facing=north]') or furn(x, 9, 30, f'{SCREEN}[facing=north]')
for x in (14, 16):
    furn(x, 14, 10, f'{CONSOLE}[facing=south]'); furn(x, 14, 30, f'{CONSOLE}[facing=north]')
# stairs from the C floor to the B-level catwalk (starboard wall, rising aft): x19..15, arrive x14
for i in range(5):
    x, y = 19 - i, 8 + i
    for z in (29, 30):
        S.set(x, y, z, 'minecraft:polished_deepslate_stairs[facing=west]')
        for h in range(1, 4):
            S.set(x, y + h, z, AIR)
for x in range(14, 21):
    S.set(x, 14, 28, BARS)
label('C', 15, 25, '기관실')
label('C', 15, 12, '반응로')
lamp('hangar_floodlight', 20, 15, 14, 'west', False, floor='C', zone='ENGINE', pitch=30)
lamp('hangar_floodlight', 20, 15, 25, 'west', False, floor='C', zone='ENGINE', pitch=30)
lamp('column_strip_light', 20, 9, 10, 'west', False, floor='C', zone='ENGINE')
lamp('column_strip_light', 20, 9, 30, 'west', False, floor='C', zone='ENGINE')
lamp('emergency_light', 20, 12, 16, 'west', False, floor='C', zone='ENGINE', power=False)

# --- 5b bulkhead A x21..23 (3 thick), door at C z19..20, catwalk doors at B z9..10 / z30..31 -------------
for x in (21, 22, 23):
    for y in range(8, 18):
        for z in range(W):
            if INTERIOR[x, y, z]:
                S.set(x, y, z, GRAY if x == 22 else (WP if (y + z) % 7 else LPAN))
    for z in range(W):
        if INTERIOR[x, 13, z]:
            S.set(x, 13, z, FT)
door_trans(21, 22, 23, 19, 'C', 'c_engine')
door_trans(21, 22, 23, 9, 'B', 'b_catwalk_port')
door_trans(21, 22, 23, 30, 'B', 'b_catwalk_stbd')

# --- 5c cargo hold x24..39 (double height, B-level side galleries), belly ramp ----------------------
S.room('화물칸', 'C', 24, 8, 39, 32, 8, 17)
for x in range(24, 40):
    for z in range(W):
        if INTERIOR[x, 13, z]:
            S.set(x, 13, z, AIR if 12 <= z <= 28 else GRATE)
for x in range(24, 40):
    S.set(x, 14, 12, BARS); S.set(x, 14, 28, BARS)
RAMP_BLOCKS = []
for x in range(24, 40):
    for z in range(17, 24):
        if z in (17, 23):
            t = FLS if x % 2 == 0 else 'minecraft:yellow_concrete'
        else:
            t = HATCH if x % 4 == 0 else FT
        S.set(x, 7, z, t); RAMP_BLOCKS.append([x, 7, z])
        if x <= 37:
            S.set(x, 6, z, HULLD); RAMP_BLOCKS.append([x, 6, z])
        else:
            S.set(x, 6, z, AIR)
        S.set(x, 5, z, AIR)
for x in range(22, 24):
    for z in range(17, 24):
        S.set(x, 5, z, AIR); S.set(x, 6, z, AIR)
for x in range(24, 40):
    for z in (16, 24):
        S.set(x, 7, z, BLACK if x % 2 else 'minecraft:yellow_concrete')
RAMP = dict(id='cargo', blocks=RAMP_BLOCKS, hinge=[24.0, 8.0, 20.5], angle=30, direction='down', duration=60,
            controller=[25, 8, 15])
S.set(25, 8, 15, 'rampdoor:ramp_controller')
S.set(25, 9, 15, 'minecraft:polished_blackstone_button[face=floor,facing=east]')
S.sign(24, 9, 15, 'east', ['화물 램프', '제어기 우클릭', '또는 버튼', '열기 / 닫기'])
S.set(24, 8, 15, WPD)


def crate(x, z, h, color):
    for y in range(8, 8 + h):
        furn(x, y, z, f'minecraft:{color}_shulker_box' if (x + y + z) % 3 else 'minecraft:barrel[facing=up]')


for x in range(27, 38, 3):
    for z, color in ((9, 'light_gray'), (10, 'white'), (30, 'cyan'), (31, 'gray')):
        if interior(x, 8, z):
            crate(x, z, 2 + (x % 2), color)
            crate(x + 1, z, 2, color)
for z in range(13, 28):
    S.set(31, 16, z, IRON if z in (13, 27) else 'minecraft:iron_trapdoor[facing=north,half=top]')
for y in range(11, 16):
    S.set(31, y, 20, 'minecraft:iron_chain[axis=y]')
S.set(31, 10, 20, 'minecraft:heavy_core')
for z, facing in ((10, 'west'), (30, 'west')):
    for y in range(8, 14):
        S.set(39, y, z, f'minecraft:ladder[facing={facing}]')
label('C', 31, 20, '화물칸')
label('C', 31, 13, '하부 램프 ↓')
lamp('hangar_floodlight', 26, 17, 14, 'south', True, floor='C', zone='CARGO', pitch=75)
lamp('hangar_floodlight', 36, 17, 14, 'south', True, floor='C', zone='CARGO', pitch=75)
lamp('hangar_floodlight', 26, 17, 27, 'north', True, floor='C', zone='CARGO', pitch=75)
lamp('hangar_floodlight', 36, 17, 27, 'north', True, floor='C', zone='CARGO', pitch=75)
lamp('emergency_light', 39, 12, 16, 'west', False, floor='C', zone='CARGO', power=False)

# --- 5d bulkhead B x40..42 (cargo | core), door z19..20 --------------------------------------------
for x in (40, 41, 42):
    for y in range(8, 18):
        for z in range(W):
            if INTERIOR[x, y, z]:
                S.set(x, y, z, GRAY if x == 41 else WP)
    for z in range(W):
        if INTERIOR[x, 13, z]:
            S.set(x, 13, z, FT)
door_trans(40, 41, 42, 19, 'C', 'c_cargo')

# --- 5e forward corridor x53..86 with rooms ----------------------------------------------------------
wall3(53, 86, 'P', 'C'); wall3(53, 86, 'S', 'C')
twall(63, 8, 15, 'C'); twall(77, 8, 15, 'C')
twall(62, 25, 32, 'C'); twall(72, 25, 32, 'C')
twall(53, 8, 15, 'C', WPD); twall(53, 25, 32, 'C', WPD)
door_long(57, 'C', 'P', 'c_workshop')
door_long(69, 'C', 'P', 'c_hydroponics')
door_long(81, 'C', 'P', 'c_maintenance')
door_long(56, 'C', 'S', 'c_equipment')
door_long(66, 'C', 'S', 'c_supplies')
door_long(79, 'C', 'S', 'c_dronebay')
for x in range(53, 84, 8):
    ceiling_panel(x + 1, 21, 'C', 'CORRIDOR', facing='east')
windows(54, 86, 9, 10, every=4, width=2, phase=1)
label('C', 70, 20, '중앙 통로')

# workshop x54..62 z8..15
S.room('작업장', 'C', 54, 8, 62, 15, 8, 12)
floor(54, 62, 8, 15, 'C', HATCH)
for x, blk in zip(range(54, 63), ['minecraft:crafting_table', 'minecraft:smithing_table', 'minecraft:anvil[facing=north]',
                                  'minecraft:grindstone[face=floor,facing=north]', 'minecraft:stonecutter[facing=north]',
                                  'minecraft:loom[facing=south]', 'minecraft:fletching_table', 'minecraft:cartography_table',
                                  'minecraft:barrel[facing=up]']):
    furn(x, 8, 9, blk)
for x in range(55, 61):
    furn(x, 8, 12, 'minecraft:smooth_stone_slab[type=top]')
for x in range(55, 61, 2):
    furn(x, 9, 9, f'{SCREEN}[facing=south]')
ceiling_panel(56, 10, 'C', 'WORKSHOP')
label('C', 58, 11, '작업장')

# hydroponics x64..76 z8..15
S.room('수경 재배실', 'C', 64, 8, 76, 15, 8, 12)
crops = ['minecraft:wheat[age=7]', 'minecraft:carrots[age=7]', 'minecraft:potatoes[age=7]', 'minecraft:beetroots[age=3]']
for x in range(65, 76):
    for z in range(9, 14):
        if not interior(x, 8, z) or not S.solid(x, 7, z):
            continue
        if z == 11:
            S.set(x, 7, z, 'minecraft:water')
        else:
            S.set(x, 7, z, 'minecraft:farmland[moisture=7]')
            furn(x, 8, z, crops[(x // 3 + z) % 4])
furn(64, 8, 9, 'minecraft:composter'); furn(64, 8, 13, 'minecraft:composter')
furn(76, 8, 9, 'minecraft:barrel[facing=up]'); furn(76, 8, 13, 'minecraft:composter')
ceiling_panel(66, 10, 'C', 'HYDROPONICS', color=0xffb0ff)
ceiling_panel(72, 10, 'C', 'HYDROPONICS', color=0xffb0ff)
label('C', 70, 11, '수경 재배실')

# maintenance x78..86 z8..15
S.room('정비실', 'C', 78, 8, 86, 15, 8, 12)
floor(78, 86, 8, 15, 'C', GRATE)
for x in range(78, 87, 2):
    furn(x, 8, 9, 'minecraft:barrel[facing=south]') or furn(x, 8, 10, 'minecraft:barrel[facing=south]')
    furn(x, 9, 9, 'minecraft:chiseled_bookshelf[facing=south]') or furn(x, 9, 10, 'minecraft:chiseled_bookshelf[facing=south]')
furn(80, 8, 12, 'minecraft:anvil[facing=east]'); furn(84, 8, 12, IRON); furn(84, 9, 12, 'minecraft:iron_trapdoor[facing=north,half=bottom]')
ceiling_panel(80, 10, 'C', 'MAINTENANCE')
label('C', 82, 11, '정비실')

# equipment storage x54..61 z25..32
S.room('장비 보관실', 'C', 54, 25, 61, 32, 8, 12)
for x in range(54, 62):
    for z in (31, 32):
        for y in (8, 9):
            furn(x, y, z, 'minecraft:barrel[facing=north]' if (x + y) % 2 else 'minecraft:chest[facing=north]')
for z in (26, 27, 28):
    furn(61, 8, z, 'minecraft:smithing_table') if z == 27 else furn(61, 8, z, 'minecraft:barrel[facing=west]')
ceiling_panel(56, 29, 'C', 'EQUIPMENT')
label('C', 57, 29, '장비 보관실')

# supplies x63..71 z25..32
S.room('보급품 창고', 'C', 63, 25, 71, 32, 8, 12)
for x in range(63, 72):
    for y in (8, 9, 10):
        furn(x, y, 31, 'minecraft:chest[facing=north]' if (x + y) % 2 else 'minecraft:barrel[facing=north]')
for x in range(64, 71):
    furn(x, 8, 27, 'minecraft:barrel[facing=up]' if x % 2 else 'minecraft:light_gray_shulker_box')
ceiling_panel(66, 29, 'C', 'SUPPLIES')
label('C', 67, 29, '보급품 창고')

# drone bay x73..86 z25..32
S.room('드론 격납고', 'C', 73, 25, 86, 32, 8, 12)
cx, cz = 79, 28
for x in range(74, 86):
    for z in range(26, 32):
        d = math.hypot(x - cx, z - cz)
        if S.solid(x, 7, z) and interior(x, 8, z):
            S.set(x, 7, z, 'minecraft:yellow_concrete' if 2.5 <= d < 3.4 else (FLS if d < 1 else (BLACK if d < 2.5 else FT)))
furn(79, 8, 28, IRON); furn(79, 9, 28, 'minecraft:heavy_core')
for (dx, dz, fc) in ((1, 0, 'east'), (-1, 0, 'west'), (0, 1, 'south'), (0, -1, 'north')):
    furn(79 + dx, 9, 28 + dz, f'minecraft:iron_trapdoor[facing={fc},half=top]')
furn(75, 8, 31, f'{CONSOLE}[facing=north]'); furn(84, 8, 31, f'{CONSOLE}[facing=north]')
ceiling_panel(77, 27, 'C', 'DRONE_BAY'); ceiling_panel(82, 27, 'C', 'DRONE_BAY')
label('C', 79, 30, '드론 격납고')

# --- 5f bulkhead D x87..89 and bow intake machinery x90..95 ------------------------------------------
for x in (87, 88, 89):
    for y in range(8, 13):
        for z in range(W):
            if INTERIOR[x, y, z]:
                S.set(x, y, z, GRAY if x == 88 else WP)
door_trans(87, 88, 89, 19, 'C', 'c_bow')
S.room('흡입 기관실', 'C', 90, 9, 95, 31, 8, 12)
for z in range(14, 27):
    for y in range(8, 13):
        if interior(94, y, z):
            S.set(94, y, z, DARK if (y + z) % 2 else 'minecraft:iron_block')
for z in (15, 25):
    for x in range(90, 94):
        furn(x, 9, z, f'{ROD}[facing=east]')
furn(91, 8, 16, f'{CONSOLE}[facing=east]'); furn(91, 8, 24, f'{CONSOLE}[facing=east]')
lamp('column_strip_light', 90, 9, 13, 'east', False, floor='C', zone='BOW')
lamp('column_strip_light', 90, 9, 27, 'east', False, floor='C', zone='BOW')
label('C', 92, 20, '흡입 기관실')

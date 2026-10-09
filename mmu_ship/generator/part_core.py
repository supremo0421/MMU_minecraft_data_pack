# =============================================================================================
# 4. VERTICAL CORE (x 43..52): lift shaft x44..46 z12..14, lobby z16..24, stairwell z25..31
SX, SZ = (44, 46), (12, 14)
LIFT_TOP = 29
STOPS = [('G', 0), ('C', 7), ('B', 13), ('A', 18), ('T1', 25)]
STOP_Y = dict(STOPS)
for y in range(5, LIFT_TOP + 1):
    for x in range(43, 48):
        for z in range(11, 16):
            if SX[0] <= x <= SX[1] and SZ[0] <= z <= SZ[1]:
                S.set(x, y, z, AIR)
            else:
                corner = x in (43, 47) and z in (11, 15)
                S.set(x, y, z, COL if corner else (WPD if y in (7, 13, 18, 25) else GLASS))
for x in range(SX[0], SX[1] + 1):
    for z in range(SZ[0], SZ[1] + 1):
        for y in range(0, 7):
            S.set(x, y, z, AIR)
        for y in range(0, LIFT_TOP + 1):
            S.reserved.add((x, y, z))
CABIN = []
for x in range(SX[0], SX[1] + 1):
    for z in range(SZ[0], SZ[1] + 1):
        S.set(x, 7, z, FLS if (x, z) == (45, 13) else FT)
        CABIN.append([x, 7, z])

# closet strip behind the shaft = solid backing for button niches; alcove wall at x=48
for deck in ('C', 'B', 'A'):
    box(43, fy(deck) + 1, 8, 52, top(deck), 10, WPD)
    box(48, fy(deck) + 1, 11, 48, top(deck), 15, WP)
    lwall(43, 52, 25, deck, WP)
    for x in range(43, 48):                 # lobby frame of the landing door
        for y in range(fy(deck) + 1, top(deck) + 1):
            S.set(x, y, 16, WP)

# --- stairwell x43..52, z26..30: lane1 z26..27 / lane2 z29..30 / divider z28 -----------------------
LANE1, LANE2 = (26, 27), (29, 30)
for y in range(8, 25):
    for x in range(43, 53):
        for z in range(26, 31):
            if interior(x, y, z):
                S.set(x, y, z, AIR)
        for z in (31, 32):
            if interior(x, y, z):
                S.set(x, y, z, WP if z == 31 else WPD)
for x in range(43, 53):
    for z in range(26, 31):
        S.set(x, 7, z, FT)
        S.set(x, 13, z, FT if x >= 50 else AIR)          # B landing x50..52
        S.set(x, 18, z, FT if x <= 45 or z in LANE1 else AIR)   # A landing x43..45, lane1 supports A->T1
for y in range(8, 25):                                    # divider between lanes
    xs = range(45, 50) if y <= 17 else range(46, 52)
    for x in xs:
        S.set(x, y, 28, LPAN if (x + y) % 5 == 0 and y not in (13, 18) else WP)
stairs(LANE1, 45, +1, 8, 5)       # C -> B   x45..49 y8..12, arrive x50 (B)
stairs(LANE2, 49, -1, 14, 4)      # B -> A   x49..46 y14..17, arrive x45 (A)
stairs(LANE1, 46, +1, 19, 6)      # A -> T1  x46..51 y19..24, arrive x52 (T1 roof)
for x in range(46, 52):
    for z in LANE1:
        for y in (24, 25):
            if 'stairs' not in (S.get(x, y, z) or ''):
                S.set(x, y, z, AIR)
for x in range(46, 49):
    for z in LANE2:
        S.set(x, 18, z, AIR)
for deck, xs in (('C', (43, 44)), ('B', (51, 52)), ('A', (43, 44))):
    for x in xs:
        for y in range(fy(deck) + 1, fy(deck) + 4):
            S.set(x, y, 25, AIR)
            KEEP.add((x, y, 24)); KEEP.add((x, y, 26))
lamp('column_strip_light', 43, 9, 30, 'east', False, floor='C', zone='STAIRS')
lamp('column_strip_light', 52, 15, 30, 'west', False, floor='B', zone='STAIRS')
lamp('column_strip_light', 43, 20, 30, 'east', False, floor='A', zone='STAIRS')

# --- landing doors (z=15 plane, opening x44..45, lobby cover z=16) + buttons ------------------------
BUTTONS = []
DEST_ORDER = ['G', 'C', 'B', 'A', 'T1']
for deck, ystop in STOPS[1:]:
    f = fy(deck)
    door('x', 15, (16,), 44, f + 1, f'lift_{deck.lower()}', lift='core', lift_stop=ystop, sensor='+z')
    S.set(46, f + 2, 17, f'{CALL}[face=wall,facing=south]'); BUTTONS.append(dict(pos=[46, f + 2, 17], targetY=ystop, stop=deck))
    sign_on(46, f + 3, 17, 'south', ['승강기 호출', DECK_LABEL[deck], '', ''])
    others = [d for d in DEST_ORDER if d != deck]
    slots = [((44, 11), 'south'), ((45, 11), 'south'), ((46, 11), 'south'), ((47, 13), 'west')]
    for dest, ((sx, sz), facing) in zip(others, slots):
        S.set(sx, f + 2, sz, f'{CALL}[face=wall,facing={facing}]')
        BUTTONS.append(dict(pos=[sx, f + 2, sz], targetY=STOP_Y[dest], stop=dest))
        sign_on(sx, f + 3, sz, facing, ['▶ 이동', DECK_LABEL[dest], '', ''])
    # niche backing behind the side slot (x=48 wall) and back slots (z=10 strip)
    if deck == 'T1':
        for sx in (44, 45, 46):
            for y in (f + 2, f + 3):
                S.set(sx, y, 10, WPD)
        for y in (f + 2, f + 3):
            S.set(48, y, 13, WPD)

# ground pad and boarding pillar (x=48, z12..14, y0..4)
for x in range(41, 51):
    for z in range(9, 18):
        if not (SX[0] <= x <= SX[1] and SZ[0] <= z <= SZ[1]):
            S.set(x, 0, z, FT if (x + z) % 2 else FTA)
for x in range(41, 51):
    for z in (9, 17):
        S.set(x, 0, z, 'minecraft:yellow_concrete' if (x + z) % 2 else BLACK)
for y in range(0, 5):
    for z in range(12, 15):
        S.set(48, y, z, COL if z == 13 else WPD)
for (bx, by, bz), dest in (((47, 1, 12), 'G'), ((47, 1, 13), 'C'), ((47, 1, 14), 'B'), ((47, 3, 12), 'A'), ((47, 3, 14), 'T1')):
    S.set(bx, by, bz, f'{CALL}[face=wall,facing=west]')
    BUTTONS.append(dict(pos=[bx, by, bz], targetY=STOP_Y[dest], stop=dest))
    sign_on(bx, by + 1, bz, 'west', ['호출' if dest == 'G' else '▶ 이동', DECK_LABEL[dest], '', ''])
sign_on(47, 3, 13, 'west', ['MMU', '탑승 승강기', '', ''])
for (x, z) in ((43, 11), (43, 15)):
    for y in range(1, 5):
        S.set(x, y, z, 'minecraft:iron_chain[axis=y]')
    S.set(x, 0, z, IRON)

# alcove: distribution panel (wall z=10, facing south) + emergency light + directory
for deck in ('C', 'B', 'A'):
    S.panel('wall', 49, fy(deck) + 1, 11, 'south', deck)
    lamp('emergency_light', 52, fy(deck) + 4, 11, 'south', False, floor=deck, zone='CORE', power=False)
    sign_on(51, fy(deck) + 2, 11, 'south', ['현재 데크', DECK_LABEL[deck], '', ''])
    if deck != 'A':
        ceiling_panel(49, 22, deck, 'CORE', facing='east')
    label(deck, 50, 20, '로비')
    label(deck, 47, 28, '계단')
    label(deck, 45, 13, '승강기')

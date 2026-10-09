# =============================================================================================
# 9. EXTERIOR: engines, bow intake, landing gear, belly ribs, ventral pod, aft fin, logo, accents
# re-seat niche backings that the tower walls overwrote
for sx in (44, 45, 46):
    for y in (27, 28):
        S.set(sx, y, 10, WPD)


def disk_cells(cy, cz, r):
    out = []
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for z in range(int(cz - r - 1), int(cz + r + 2)):
            d = math.hypot(y - cy, z - cz)
            if d <= r:
                out.append((y, z, d, math.atan2(y - cy, z - cz)))
    return out


def outside(x, y, z):
    return S.inside(x, y, z) and not hull[x, y, z]


ENGINES = [(8.0, 12.0), (8.0, 28.0), (19.0, 20.0)]
for cy, cz in ENGINES:
    for x in range(0, 16):
        r = 5.5 if x <= 1 else (6.0 if x <= 10 else 6.0 - (x - 10) * 0.45)
        for (y, z, d, ang) in disk_cells(cy, cz, r):
            if not S.inside(x, y, z) or hull[x, y, z]:
                continue
            if x == 0:
                m = AIR if d < 4.6 else IRON
            elif x == 1:
                if d < 1.6:
                    m = 'minecraft:sea_lantern'
                elif d < 3.6:
                    m = 'minecraft:light_blue_concrete' if int((ang + math.pi) / (math.pi / 6)) % 2 else 'minecraft:cyan_terracotta'
                elif d < 4.6:
                    m = BLACK
                else:
                    m = DARK
            else:
                if d < r - 1.1:
                    m = DARK          # solid core (not visible)
                elif x in (3, 9):
                    m = IRON
                elif x in (5, 6, 7) and d >= r - 1.1 and (int((ang + math.pi) / (math.pi / 8)) % 4 == 0):
                    m = 'minecraft:waxed_copper_grate'
                else:
                    m = LGRAY if x < 11 else HULL
            S.set(x, y, z, m)
# pylon fairing between the top engine and the upper hull
for x in range(12, 23):
    for y in range(19, 25):
        for z in range(17, 24):
            if outside(x, y, z) and S.get(x, y, z) == AIR:
                S.set(x, y, z, HULL if z in (17, 23) or y in (19, 24) else DARK)

# bow intake (front face of the lower hull, centre y=12 z=20)
for (y, z, d, ang) in disk_cells(12, 20, 4.2):
    for x in range(93, 97):
        if S.inside(x, y, z) and hull[x, y, z] and not interior(x, y, z):
            front = x == 96 or not hull[x + 1, y, z]
            if front:
                S.set(x, y, z, AIR)
                xb = x - 1
                if d < 1.3:
                    S.set(xb, y, z, DARK)
                elif d < 3.4:
                    S.set(xb, y, z, IRON if int((ang + math.pi) / (math.pi / 5)) % 2 else LGRAY)
                else:
                    S.set(xb, y, z, BLACK)
for (y, z, d, ang) in disk_cells(12, 20, 5.2):
    if 4.2 < d:
        for x in range(92, 97):
            if S.inside(x, y, z) and shell[x, y, z] and (x == 96 or not hull[x + 1, y, z]):
                S.set(x, y, z, LGRAY); break

# landing gear: 4 splayed legs
LEGS = [(24, 10, -1), (24, 30, +1), (82, 11, -1), (82, 29, +1)]
for lx, lz, out in LEGS:
    ytop = 6
    while ytop > 0 and not hull[lx, ytop - 1, lz]:
        ytop -= 1
    for y in range(1, 6):
        zz = lz + out * (5 - y) // 2
        for dx in (0, 1):
            for dz in (0, out):
                x, z = lx + dx, zz + dz
                if outside(x, y, z):
                    S.set(x, y, z, IRON if y in (3,) else (GRAY if y > 3 else LGRAY))
    fz = lz + out * 2
    for x in range(lx - 1, lx + 3):
        for z in range(fz - 1, fz + 3) if out > 0 else range(fz - 2, fz + 2):
            if outside(x, 0, z):
                S.set(x, 0, z, DARK if (x + z) % 2 else 'minecraft:polished_deepslate_slab[type=bottom]')
    for y in range(1, 5):
        z = lz - out
        if outside(lx, y, z):
            S.set(lx, y, z, 'minecraft:iron_chain[axis=y]')

# belly ribs (x 56, 61, 66) and pipe runs
for rx in (56, 61, 66):
    for z in range(8, 33):
        dz = (z - ZC) / 12.0
        yb = 6.0 - 3.2 * math.sqrt(max(0.0, 1 - dz * dz))
        for y in range(1, 7):
            if y >= yb - 0.5 and y <= yb + 1.2 and outside(rx, y, z):
                S.set(rx, y, z, LGRAY if abs(z - ZC) < 9 else IRON)
for z in (15, 25):
    for x in range(54, 70):
        if outside(x, 4, z) and S.get(x, 4, z) == AIR:
            S.set(x, 4, z, f'{ROD}[facing=east]')

# ventral sensor pod x70..80 z16..24 y3..5
for x in range(70, 81):
    taper = 1 if x in (70, 80) else 0
    for z in range(16 + taper, 25 - taper):
        for y in range(3 + taper, 6):
            if outside(x, y, z):
                S.set(x, y, z, BLACK if (y == 4 and z in (17, 23) and x % 2 == 0) else HULLD)

# aft fin with a long antenna spike
for x in range(22, 34):
    hgt = 26 + int((33 - x) * 0.7)
    for y in range(26, hgt + 1):
        for z in (19, 20, 21):
            if outside(x, y, z) and S.get(x, y, z) == AIR:
                S.set(x, y, z, WHITE if (z == 20 and y == hgt) else HULL)
for x in range(12, 23):
    S.set(x, 33, 20, BARS if x % 3 else IRON)
S.set(12, 33, 20, 'minecraft:end_rod[facing=west]')

# MMU lettering on the cargo hold sides (C level, y 8..12)
GLYPH = {'M': ['X...X', 'XX.XX', 'X.X.X', 'X...X', 'X...X'], 'U': ['X...X', 'X...X', 'X...X', 'X...X', '.XXX.']}
text = 'MMU'
for side in ('P', 'S'):
    for i, ch in enumerate(text):
        for row, bits in enumerate(GLYPH[ch]):
            for col, b in enumerate(bits):
                if b != 'X':
                    continue
                k = i * 6 + col
                x = 25 + k if side == 'S' else 41 - k
                y = 12 - row
                cells = side_cells(x, y)
                z = (cells[0] if side == 'P' else cells[-1]) if cells else None
                if z is not None:
                    S.set(x, y, z, 'minecraft:blue_concrete' if ch == 'U' else BLACK)
# a block shows the same face inside and out: line the hold wall behind the lettering so it stays a clean panel inside
for side in ('P', 'S'):
    for k in range(-1, 6 * len(text)):
        x = 25 + k if side == 'S' else 41 - k
        for y in range(7, 14):
            cells = side_cells(x, y)
            if not cells:
                continue
            z = cells[0] if side == 'P' else cells[-1]
            zi = z + (1 if side == 'P' else -1)
            if interior(x, y, zi) and S.get(x, y, zi) == AIR:
                S.set(x, y, zi, WP)

# running lights and accent stripes
for x in range(26, 95, 6):
    for z in side_cells(x, 13):
        S.set(x, 13, z, 'minecraft:cyan_concrete')

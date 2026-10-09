"""Exterior-only finish. Executed after part_ext.py; existing hull and inhabited space are immutable."""
import copy

# Extend the bow visor without shifting any interior or device coordinate.
old_length = L
S.grid = np.pad(S.grid, ((0, 8), (0, 0), (0, 0)))
S.tag = np.pad(S.tag, ((0, 8), (0, 0), (0, 0)))
hull = np.pad(hull, ((0, 8), (0, 0), (0, 0)))
INTERIOR = np.pad(INTERIOR, ((0, 8), (0, 0), (0, 0)))
shell = np.pad(shell, ((0, 8), (0, 0), (0, 0)))
L = S.L = old_length + 8
before_finish = S.grid.copy()
protected = hull.copy()
protected[40:70, 25:35, 9:32] = True  # tower, roof lounge, their walls and stair openings
protected[40:54, 0:8, 8:33] = True  # ground-level lift boarding approaches
protected[21:42, 0:9, 15:26] = True  # cargo ramp and its full downward sweep
for r in S.rooms.values():
    if r:
        x0, y0, z0, x1, y1, z1 = r['box']
        protected[x0:x1+1, y0:y1+1, z0:z1+1] = True
for c in S.reserved | KEEP:
    protected[c] = True
saved_devices = copy.deepcopy((S.lamps, S.panels, S.block_entities, ENTRANCES, CABIN, STOPS, BUTTONS, RAMP))


def skin(x, y, z, material):
    if S.inside(x, y, z) and not protected[x, y, z]:
        S.set(x, y, z, material)


QS = 'minecraft:smooth_quartz_slab[type=bottom]'
QT = 'minecraft:smooth_quartz_slab[type=top]'
DS = 'minecraft:polished_deepslate_slab[type=top]'
MS = 'minecraft:polished_andesite_slab[type=bottom]'
CU = 'minecraft:waxed_cut_copper'

# Long, layered canopy visor: a rounded prow extends beyond the original glass.
for x in range(23, 112):
    half = int(np.interp(x, [23, 29, 70, 84, 90, 99, 106, 111], [12, 14, 15, 17, 17, 14, 9, 2]))
    for z in range(ZC-half, ZC+half+1):
        edge = abs(z-ZC) >= half-1 or x == 111
        skin(x, 25, z, QS if edge else HULL)
        if x >= 72:
            skin(x, 26, z, QS if abs(z-ZC) < half-2 and x < 108 else AIR)
        if abs(z-ZC) == half and x >= 73:
            skin(x, 24, z, DS)
    if x >= 74:
        for z in (ZC-half+2, ZC+half-2):
            if 78 <= x <= 103:
                skin(x, 26, z, MS)
# Three raised segmented roof panels, with a continuous white spine between them.
for x0, x1 in ((76, 83), (85, 93), (95, 101)):
    for x in range(x0, x1+1):
        for z0, z1 in ((12, 17), (23, 28)):
            for z in range(z0,z1+1):
                skin(x,26,z,MS if x in (x0,x1) or z in (z0,z1) else QS)

# Recessed dark seams and white sheer rails follow the existing hull, preserving every window.
for x in range(23, 97):
    for y in (7, 13, 18):
        cells = np.flatnonzero(hull[x,y])
        if not len(cells):
            continue
        for z,sign in ((int(cells[0]),-1),(int(cells[-1]),1)):
            skin(x,y,z+sign,QS)
            if y == 18:
                skin(x,17,z+sign,DS)
# Slim framing beside the low windows; open apertures stay uncovered.
for x in (53,59,65,71,77,83,89):
    for sign in (-1,1):
        for y in (8,9,12):
            cells=np.flatnonzero(hull[x,y])
            if len(cells):
                wall_z=int(cells[0] if sign<0 else cells[-1])
                if 'glass' in S.name(x,y,wall_z):
                    continue
                skin(x,y,wall_z+sign,HULLD if y==9 else HULL)

# Twin swept aft buttresses tie the tower into the engineering hull without entering it.
for sign in (-1,1):
    for y in range(18,31):
        center=29+int((y-18)*0.48)
        z=ZC+sign*15
        for x in range(center,center+4):
            skin(x,y,z,HULL if x in (center,center+3) else HULLD)
        skin(center+3,y,z+sign, 'minecraft:smooth_quartz_stairs[facing=east,half=bottom]')
for x in range(18,38):
    half=int(np.interp(x,[18,24,31,37],[7,13,15,11]))
    for z in range(ZC-half,ZC+half+1):
        skin(x,30,z,QS)
        if abs(z-ZC)==half:
            skin(x,29,z,DS)
# Command tower brows, stepped roof fairing and sensor equipment.
for y,x0,x1,z0,z1 in ((30,38,56,8,32),(34,40,56,8,32)):
    for x in range(x0,x1+1):
        for z in range(z0,z1+1):
            if x in (x0,x1) or z in (z0,z1):
                skin(x,y,z,QT)
for x in range(43,54):
    for z in range(12,29):
        skin(x,35,z,QS if x in (43,53) or z in (12,28) else HULL)
for x in range(45,52):
    for z in range(16,25):
        if (x-48)**2+(z-20)**2<=15:
            skin(x,36,z,MS)
for x in (43,53):
    skin(x,36,20,'minecraft:daylight_detector')
    skin(x,37,20,'minecraft:end_rod[facing=up]')

# Three concentric engine bells; alternating axial rails and copper heat exchangers.
for cy,cz in ENGINES:
    for x in range(0,16):
        radius = 6.25 if x < 3 else (6.65 if x < 10 else 6.65-(x-10)*0.48)
        for y,z,d,ang in disk_cells(cy,cz,radius):
            if x == 0:
                m = AIR if d < 4.35 else (IRON if d > 5.35 else HULLD)
            elif x == 1:
                m = AIR if d < 4.2 else BLACK
            elif x == 2 and d < 4.3:
                if d < 1.6:
                    m='minecraft:sea_lantern'
                elif d < 2.4:
                    m='minecraft:light_blue_concrete'
                elif d < 3.5:
                    m=IRON if int((ang+math.pi)/(math.pi/6))%2 else 'minecraft:cyan_terracotta'
                else:
                    m=BLACK
            elif d < radius-1.2:
                m=DARK
            elif x in (3,10):
                m=IRON
            elif x in (5,6,7,8):
                m='minecraft:waxed_copper_grate' if int((ang+math.pi)/(math.pi/8))%4 else HULLD
            else:
                m=HULL if abs(math.sin(ang))<0.85 else HULLD
            skin(x,y,z,m)
    for sign in (-1,1):
        for x in range(3,14):
            skin(x,int(cy),int(cz)+sign*6,HULLD)
            if x in (4,9,13):
                skin(x,int(cy)+1,int(cz)+sign*6,IRON)

# External lower frame cradles and service conduits, clear of the boarding lift and ramp.
for x in (55,62,69):
    for z in range(6,35):
        dy=abs(z-ZC)
        y=2 if dy<7 else (3 if dy<11 else 4)
        for xx in (x,x+1):
            skin(xx,y,z,HULLD if xx==x else HULL)
        if dy>=11:
            skin(x+1,y+1,z,IRON)
    for sign in (-1,1):
        for y in range(5,8):
            skin(x+1,y,ZC+sign*14,HULL)
for sign in (-1,1):
    z=ZC+sign*9
    for x in range(53,76):
        skin(x,4,z,'minecraft:waxed_copper_bulb[lit=true]' if x in (58,66,73) else CU)
        skin(x,3,z,f'{ROD}[facing=east]')
# Fair the sensor pod with half-height edges.
for x in range(70,81):
    for sign in (-1,1):
        skin(x,3,20+sign*5,MS)
        skin(x,4,20+sign*5,BLACK if x in (73,77) else HULLD)
# Recessed gear covers and small navigation lights, attached to solid hull rails.
for lx,lz,sign in LEGS:
    for x in range(lx-1,lx+3):
        skin(x,5,lz+sign*3,QS)
        skin(x,4,lz+sign*3,'minecraft:smooth_quartz_stairs[facing='+('south' if sign>0 else 'north')+']')
for x in (30,58,88):
    for sign in (-1,1):
        cells=np.flatnonzero(hull[x,18])
        z=int(cells[0] if sign<0 else cells[-1])+sign
        skin(x,18,z,'minecraft:sea_lantern')

# Forward intake: projecting collar, recessed radial vanes and a dark central throat.
for x in range(97,101):
    radius=5.0 if x in (98,99) else 4.5
    for y,z,d,ang in disk_cells(12,20,radius):
        if d>radius-1.2:
            m=HULL if x in (97,98) else IRON
        elif x==97:
            m=BLACK if d<1.6 or d>3.5 else (HULLD if int((ang+math.pi)/(math.pi/6))%2 else IRON)
        else:
            m=AIR
        skin(x,y,z,m)
# Close the intake collar back to the existing nose along its outside shoulders.
for sign in (-1,1):
    for x in range(92,99):
        for y in (7,8,16):
            skin(x,y,20+sign*4,QS if y in (7,16) else HULL)

changed = S.grid != before_finish
assert not np.any(changed & protected), 'Exterior finish changed protected interior/clearance cells'
assert saved_devices == (S.lamps,S.panels,S.block_entities,ENTRANCES,CABIN,STOPS,BUTTONS,RAMP)
assert np.any(changed[old_length:]), 'Extended bow visor is missing'
EXTERIOR_REPORT = dict(changed_cells=int(changed.sum()), protected_cells=int(protected.sum()),
                       protected_changes=int((changed & protected).sum()), size=[L,H,W])

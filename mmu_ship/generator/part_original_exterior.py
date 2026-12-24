"""Fit the furnished interior into the saved white exterior, using existing blocks."""
import copy
ns = dict(globals())
old = S
old_rooms = copy.deepcopy(old.rooms)
# shortcut: cached approved exterior; regenerate the cache if the Blender silhouette changes.
with np.load(GEN / 'original_shell.npz', allow_pickle=False) as cached:
    grid = cached['grid']
    assert grid.shape == (320, 87, 73)
    assert int(grid.min()) >= 1 and int(grid.max()) < len(cached['palette'])
    S = Ship(*grid.shape)
    for state in cached['palette'][2:]:
        S.pid(str(state))
    S.grid = grid.astype(np.int32)
outer = S.grid.copy()
FLOORS={'G':0,'C':26,'B':32,'A':42,'T1':61,'T2':74}
def point(p):
    x,y,z=p
    if y>=30 and 40<=x<=55:
        return [x+38,y+44,z+16]
    if y>=25 and 40<=x<=68:
        return [x+(50 if x<=55 else 80),y+36,z+16]
    return [x+(50 if x<54 else 160),y+(0 if y<5 else 19 if y<18 else 24),z+16]
# Reuse whole furnished cells. The previous voxel exterior/engines and antenna are excluded.
keep=hull.copy()
keep[40:69,25:30,9:32]=True;keep[40:56,30:35,9:32]=True
keep[40:54,0:5,8:33]=True
copied=[]
for x,y,z in np.argwhere(keep):
    x,y,z=int(x),int(y),int(z)
    state=old.get(x,y,z)
    if state is None:continue
    p=point((x,y,z))
    S.set(*p,state,tag=int(old.tag[x,y,z]));copied.append((x,y,z,*p))
for rid,r in old_rooms.items():
    if not r:continue
    q=dict(r);a=point(r['box'][:3]);c=point(r['box'][3:]);q['box']=tuple(a+c);S.rooms[rid]=q
for p,v in old.block_entities.items():S.block_entities[tuple(point(p))]=copy.deepcopy(v)
S.lamps=copy.deepcopy(old.lamps);S.panels=copy.deepcopy(old.panels)
for l in S.lamps:l['pos']=point(l['pos'])
for p in S.panels:p['pos']=point(p['pos'])
S.reserved={tuple(point(p)) for p in old.reserved}
entrances=copy.deepcopy(ns['ENTRANCES'])
for e in entrances:
    e['left']=[point(p) for p in e['left']];e['right']=[point(p) for p in e['right']]
    if e.get('liftStop') is not None:e['liftStop']=FLOORS[next(d for d,f in ns['STOPS'] if f==e['liftStop'])]
buttons=copy.deepcopy(ns['BUTTONS'])
for b in buttons:b['pos']=point(b['pos']);b['targetY']=FLOORS[b['stop']]
FT=ns['FT'];WP=ns['WP'];WPD=ns['WPD'];GLASS=ns['CGLASS'];FLS=ns['FLS']
def box(a,b,material):
    x,y,z=a;xx,yy,zz=b
    S.grid[x:xx+1,y:yy+1,z:zz+1]=S.pid(material)
# Close the three deck ceilings at their original clear heights after vertical relocation.
for d,y,top in [('C',26,32),('B',32,37),('A',42,48)]:
    box((104,y,32),(213,y,40),FT)
    box((104,y+1,32),(213,top-1,40),AIR)
    box((104,y+1,31),(213,top,31),WP);box((104,y+1,41),(213,top,41),WP)
    box((104,top,32),(213,top,40),FT)
    for x in range(105,213,6):
        S.set(x,y,36,FLS)
        S.set(x,top,36,'minecraft:sea_lantern')
    # This is the existing central corridor, including the opening at each join.
    box((102,y+1,35),(215,y+3,37),AIR)
# Intermediate overhead panels retain support for Claude's ceiling lights.
for x0,x1 in [(59,103),(214,255)]:
    for y in (37,):
        box((x0,y,24),(x1,y,48),FT)
for x0,x1 in [(73,103),(214,263)]:box((x0,48,24),(x1,48,48),FT)
box((90,66,26),(105,66,46),FT)
# T1 sky lounge follows the approved raised roof, linked back to the tower.
box((106,61,34),(135,61,38),FT);box((106,62,34),(135,65,38),AIR)
box((106,62,33),(135,65,33),WP);box((106,62,39),(135,65,39),WP)
box((106,66,33),(135,66,39),FT)
for x in range(108,136,6):S.set(x,66,36,'minecraft:sea_lantern')
# Extend the original continuous lift through all six real floors.
for y in range(5,78):
    for x in range(93,98):
        for z in range(27,32):
            if 94<=x<=96 and 28<=z<=30:S.set(x,y,z,AIR)
            elif (x,z) not in ((94,31),(95,31)):S.set(x,y,z,ns['COL'] if x in (93,97) and z in (27,31) else GLASS)
for e in entrances:
    if e.get('lift'):
        for p in e['left']+e['right']:
            oldy=p[1]-FLOORS[next(d for d in ('C','B','A','T1') if e['id']=='lift_'+d.lower())]
            S.set(*p,f'rampdoor:sf_door_leaf[part={"bottom" if oldy==1 else "middle" if oldy==2 else "top"}]')
        y=e['liftStop'];box((93,y+1,32),(97,y+4,32),WP);box((94,y+1,32),(95,y+3,33),AIR)
        box((93,y+1,31),(93,y+3,31),AIR);box((96,y+1,31),(96,y+3,31),AIR)
# T2 uses the same lift and a short landing into the command room.
box((93,74,31),(100,74,40),FT);box((93,75,32),(100,77,40),AIR)
box((92,75,35),(94,77,37),AIR)
e=copy.deepcopy(next(e for e in entrances if e['id']=='lift_t1'));e['id']='lift_t2';e['liftStop']=74
for side in ('left','right'):
    for p in e[side]:p[1]+=13;S.set(*p,f'rampdoor:sf_door_leaf[part={"bottom" if p[1]==75 else "middle" if p[1]==76 else "top"}]')
entrances.append(e)
box((93,75,31),(93,77,31),AIR);box((96,75,31),(96,77,31),AIR)
for target,xx in [('G',94),('C',95),('B',96)]:
    p=[xx,76,27];S.set(*p,'rampdoor:lift_call_button[face=wall,facing=south]');buttons.append(dict(pos=p,targetY=FLOORS[target],stop=target))
p=[96,76,33];S.set(*p,'rampdoor:lift_call_button[face=wall,facing=south]');buttons.append(dict(pos=p,targetY=74,stop='T2'))
p=[97,3,31];S.set(*p,'rampdoor:lift_call_button[face=wall,facing=west]');buttons.append(dict(pos=p,targetY=74,stop='T2'))
for y in range(1,5): S.set(98,y,31,WPD)
for target,z in [('A',29),('T1',28)]:
    p=[97,76,z];S.set(*p,'rampdoor:lift_call_button[face=wall,facing=west]');buttons.append(dict(pos=p,targetY=FLOORS[target],stop=target))
# A second T2 destination button is accessible in the cabin at each landing.
for d in ('C','B','A','T1'):
    p=[97,FLOORS[d]+2,28];S.set(*p,'rampdoor:lift_call_button[face=wall,facing=west]');buttons.append(dict(pos=p,targetY=74,stop='T2'))
for p in ns['CABIN']:S.set(*point(p),old.get(*p))
# Walkable switchback stairs replace only the core stairs that no longer meet the relocated floors.
box((93,27,41),(102,78,47),AIR)
for low in (26,32,42,61,74):
    for x in range(93,103):
        for z in range(41,48):S.set(x,low,z,FT)
for low,high in zip((26,32,42,61),(32,42,61,74)):
    y=low;east=True
    while y<high:
        rise=min(7,high-y);lane=(42,43) if east else (45,46)
        start=94 if east else 100;step=1 if east else -1
        # The last tread shares the landing's block height; stopping one short creates a full-block riser.
        for i in range(rise):
            for z in lane:
                S.set(start+i*step,y+i+1,z,f'minecraft:polished_deepslate_stairs[facing={"east" if east else "west"}]')
                for h in range(1,4):S.set(start+i*step,y+i+1+h,z,AIR)
        end=start+rise*step
        for x in range(min(end,101 if east else 93),max(end,101 if east else 93)+1):
            for z in range(42,47):
                S.set(x,y+rise,z,FT)
                for h in range(1,4):S.set(x,y+rise+h,z,AIR)
        y+=rise;east=not east
for y in (26,32,42,61,74):
    for x in (93,102):
        box((x,y,40),(x,y,47),FT);box((x,y+1,40),(x,y+3,47),AIR)
# Restore all functional footprints and original buttons after making the circulation changes.
from shipdefs import lamp_cells,panel_cells
for l in S.lamps:
    for c in lamp_cells(l['kind'],tuple(l['pos']),l['facing'],l['ceiling']):S.set(*c,AIR)
for p in S.panels:
    for c in panel_cells(p['form'],tuple(p['pos']),p['facing']):S.set(*c,AIR)
for b in buttons:
    if S.name(*b['pos'])!='rampdoor:lift_call_button':
        facing='west' if b['pos'][0]==97 else 'south'
        S.set(*b['pos'],f'rampdoor:lift_call_button[face=wall,facing={facing}]')
ramp=copy.deepcopy(ns['RAMP']);ramp['blocks']=[point(p) for p in ramp['blocks']];ramp['hinge']=point(ramp['hinge']);ramp['controller']=point(ramp['controller'])
# The approved hull puts cargo higher: the stowed floor extends internally to retain a 30-degree ground ramp.
box((74,0,33),(128,25,39),AIR)
ramp['blocks']=[]
for x in range(74,128):
    for z in range(33,40):
        S.set(x,26,z,ns['FLS'] if z in (33,39) and x%2==0 else 'minecraft:yellow_concrete' if z in (33,39) else FT)
        ramp['blocks'].append([x,26,z])
        if x<88:
            S.set(x,25,z,ns['HULLD']);ramp['blocks'].append([x,25,z])
assert len(ramp['blocks'])<=512
# Open only the window lines requested by the furnished rooms. The approved shell remains the boundary.
window_cells=[]
for x,y,z in np.argwhere(shell):
    x,y,z=int(x),int(y),int(z)
    if old.name(x,y,z)!='minecraft:light_blue_stained_glass':continue
    xx,yy,zz=point((x,y,z));side=-1 if z<20 else 1
    candidates=np.flatnonzero(outer[xx,yy,:]>1)
    candidates=candidates[candidates<36] if side<0 else candidates[candidates>36]
    if not len(candidates):continue
    edge=int(candidates.min() if side<0 else candidates.max())
    if side<0 and edge>=zz or side>0 and edge<=zz:continue
    for k in range(min(edge,zz),max(edge,zz)+1):S.set(xx,yy,k,AIR)
    S.set(xx,yy,edge,GLASS);window_cells.append((xx,yy,edge,zz))
# The canopy belongs to the exterior, not a second enclosed box inside it.
for x,y,z in ns.get('CANOPY',set()):
    p=point((x,y,z))
    if S.name(*p) in ('rampdoor:sf_canopy_glass','rampdoor:sf_canopy_glass_curve','rampdoor:sf_canopy_glass_slope'):S.set(*p,AIR)
for x in range(235,320):
    for y in range(43,49):
        candidates=np.flatnonzero(outer[x,y,:]>1)
        if not len(candidates):continue
        lo,hi=int(candidates.min()),int(candidates.max())
        for z in range(lo+2,hi-1):
            if S.grid[x,y,z]==outer[x,y,z] and outer[x,y,z]>1 and 'glass' not in S.palette[outer[x,y,z]]:S.set(x,y,z,AIR)
        if y==43:
            for z in range(lo+2,hi-1):
                if S.get(x,42,z) in (None,AIR) or S.grid[x,42,z]==outer[x,42,z]:S.set(x,42,z,FT)
# Window reveals provide a continuous indoor floor under each new opening.
for x,y,edge,inside in window_cells:
    if (x,y-1,edge,inside) in window_cells:continue
    for z in range(min(edge,inside)+1,max(edge,inside)):
        # Window floors must not close the lift's path to the ground landing.
        if 94<=x<=96 and 28<=z<=30:continue
        if S.get(x,y-1,z)==AIR:S.set(x,y-1,z,FT)


# Keep the existing exporter and previews on the new deck coordinates.
L, H, W, ZC = S.L, S.H, S.W, 36
DECKS = {d: (y, ns['DECKS'][d][1]) for d, y in FLOORS.items()}
STOPS = list(FLOORS.items())
SX, SZ = (94, 96), (28, 30)
ENTRANCES, BUTTONS, RAMP = entrances, buttons, ramp
CABIN = [point(p) for p in ns['CABIN']]
S.labels = [(d, *point((x, ns['DECKS'][d][0], z))[::2], text) for d, x, z, text in old.labels]
assert len(S.rooms) - 1 == 29 and len(S.lamps) == 76 and len(S.panels) == 3
assert len(ENTRANCES) == 31 and len(BUTTONS) == 36
assert all(S.name(*p) == 'rampdoor:sf_door_leaf' for e in ENTRANCES for p in e['left'] + e['right'])
assert all(S.name(*b['pos']) == 'rampdoor:lift_call_button' for b in BUTTONS)
# Restore signs and controls after the shaft frame and stairs have been extended.
for p,value in old.block_entities.items():
    q=tuple(point(p));S.set(*q,old.get(*p));S.block_entities[q]=copy.deepcopy(value)
assert all(S.block_entities[tuple(point(p))] == value for p,value in old.block_entities.items())
for d in ('C','B','A','T1'):
    S.sign(97,FLOORS[d]+3,28,'west',['▶ 이동',ns['DECK_LABEL']['T2'],'',''])
S.sign(97,4,31,'west',['▶ 이동',ns['DECK_LABEL']['T2'],'',''])
for target,xx in [('G',94),('C',95),('B',96)]:
    S.sign(xx,77,27,'south',['▶ 이동',ns['DECK_LABEL'][target],'',''])
for target,z in [('A',29),('T1',28)]:
    S.sign(97,77,z,'west',['▶ 이동',ns['DECK_LABEL'][target],'',''])
S.sign(96,77,33,'south',['승강기 호출',ns['DECK_LABEL']['T2'],'',''])
# Furniture is translated as whole blocks; only the hull, windows and circulation change.
furniture = ('_bed', '_chest', ':chest', ':barrel', ':brewing_stand', ':furnace', ':blast_furnace', ':smoker', ':enchanting_table', ':bookshelf', ':lectern', ':crafting_table', ':shroomlight', ':sf_console', ':sf_screen')
for x, y, z, xx, yy, zz in copied:
    state = old.get(x, y, z)
    if any(key in state.split('[')[0] for key in furniture):
        if S.get(xx, yy, zz) != state:
            # These consoles and screens fit below the return flight of the extended stairs.
            assert (x, y, z) in {(43,26,29),(45,26,29),(48,27,30),(48,28,30),(51,27,30),(51,28,30)}
            S.set(xx, yy, zz, state)
        assert S.get(xx, yy, zz) == state

assert all(S.block_entities[tuple(point(p))] == value for p,value in old.block_entities.items())

# The original short T1 stair no longer reaches T2; the continuous stairwell now serves both decks.
for i in range(4):
    for z in (27,28):S.set(99+i,62+i,z,AIR)
for x in range(99,102):S.set(x,62,29,AIR)
# Mount upper-deck controls on the rear wall instead of floating backing cubes in the room.
for source,target in { (97,63,29):(93,63,27), (97,63,28):(97,63,27),
                       (97,76,29):(93,76,27), (97,76,28):(97,76,27) }.items():
    button=next(b for b in BUTTONS if tuple(b['pos'])==source)
    button['pos']=list(target)
    old_sign=(source[0],source[1]+1,source[2]);new_sign=(target[0],target[1]+1,target[2])
    sign_state=S.get(*old_sign).replace('facing=west','facing=south')
    S.block_entities[new_sign]=S.block_entities.pop(old_sign)
    S.set(*source,GLASS);S.set(*old_sign,GLASS)
    S.set(*target,'rampdoor:lift_call_button[face=wall,facing=south]');S.set(*new_sign,sign_state)
box((93,62,26),(97,65,26),WPD)
box((93,74,26),(97,78,26),WPD)
for x in (93,96,97):box((x,75,32),(x,78,32),WP)
box((94,78,32),(95,78,32),WP)
for y in (63,64):S.set(98,y,29,AIR)
assert all(S.name(*b['pos'])=='rampdoor:lift_call_button' for b in BUTTONS)
assert all(S.get(98,y,29)==AIR for y in (63,64))

# The entire moving platform and its passenger clearance must reach every stop.
assert all(S.get(x,y,z)==AIR or [x,y,z] in CABIN
           for x in range(94,97) for z in range(28,31) for y in range(78))

# The former render-only front cap must now seal the playable bridge.
for y in range(43,59):
    assert any(S.name(x,y,36).startswith('rampdoor:sf_canopy_glass') for x in range(275,315)), ('front glazing gap', y)

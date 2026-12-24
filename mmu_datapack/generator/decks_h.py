"""5F observation deck with the bridge, 6F look-out cockpit."""
from decks_a import *
f=HO
def seat(x,z,look,mat='dark_prismarine',h=1):cell(x,f+h,z,f'{mat}_stairs[facing={OP[look]},half=bottom]')
# =============================================================== hall ends
for z in (-3,-2,2,3):cell(103,f+1,z,'dark_prismarine_stairs[facing=east,half=bottom]') if I[103,f+1,z+C] else None
cell(102,f+1,0,'chiseled_quartz_block');cell(102,f+2,0,'potted_flowering_azalea_bush')
for x in (115,116,117,118):cell(x,f+1,-9,'dark_prismarine_stairs[facing=north,half=bottom]')
for x in (114,119):cell(x,f+1,-9,'chiseled_quartz_block');cell(x,f+2,-9,'potted_fern')
# =============================================================== observation cabin x121..166
R=Room('H','전망 객실',121,166,1,z0=-15,h=6,mark=(132,0))
for x in range(121,167):
    for z in range(-15,16):
        a=abs(z)
        if I[x,f,z+C]:A[x,f,z+C]=b('white_concrete' if a<=1 else 'light_gray_concrete' if a==2 else ('sea_lantern' if x%6==3 else 'gray_concrete') if a==3 else 'dark_oak_planks')
        cell(x,f+7,z,('polished_andesite' if x%6==0 else 'sea_lantern' if a in(0,7) and x%6 in(2,3,4) else 'white_concrete'))
for s in (1,-1):
    look='west'
    for x in range(124,137,3):              # travel seats, all facing the bow
        for z in (4,5,8,9):seat(x,z*s,look,'dark_prismarine' if z<6 else 'warped')
    for x0 in (139,145):                    # window lounges
        for z in (6,7,8,9):seat(x0,z*s,'east','quartz');seat(x0+4,z*s,'west','quartz')
        for z in (7,8,9):cell(x0+2,f+1,z*s,'smooth_quartz_slab[type=top]')
        cell(x0+2,f+2,8*s,'white_candle[candles=3,lit=true]')
    for x in (138,144,150):cell(x,f+1,9*s,'chiseled_quartz_block');cell(x,f+2,9*s,'potted_fern')
for x in range(152,159):                    # refreshment counter (starboard)
    cell(x,f+1,5,'smooth_quartz' if x%2 else 'waxed_copper_block');cell(x,f+2,5,'smooth_quartz_slab[type=bottom]')
    for y,t in((1,'polished_blackstone'),(2,'warped_shelf[facing=north]@cookie,golden_carrot,bread'),(3,'warped_shelf[facing=north]@honey_bottle,potion,milk_bucket'),(4,'smooth_quartz')):cell(x,f+y,9,t)
for z in (6,7,8):cell(158,f+1,z,'smooth_quartz');cell(158,f+2,z,'smoker[facing=west,lit=true]' if z==7 else 'smooth_quartz_slab[type=bottom]')
for x in range(152,159,2):cell(x,f+1,-9,'chiseled_quartz_block');cell(x,f+2,-9,'potted_flowering_azalea_bush')
for x in range(152,158):seat(x,-5,'north','quartz') if x%3!=1 else cell(x,f+1,-5,'smooth_quartz_slab[type=top]')
for s in (1,-1):                            # guard desks in front of the bridge
    for z in (3,4,5):cell(162,f+1,z*s,'polished_blackstone_stairs[facing=east,half=top]');cell(162,f+2,z*s,'light_blue_stained_glass_pane[north=true,south=true]')
    seat(163,4*s,'west')
# =============================================================== bridge x168..178
wallx(f,167,-20,20,HO+12,mat='white_concrete');wallx(f,179,-20,20,HO+12,mat='white_concrete')
B=Room('H','조종실',168,178,1,z0=-15,h=12,mark=(176,0))
for x in range(168,179):
    for z in range(-15,16):
        a=abs(z)
        if not I[x,f,z+C]:continue
        t='gray_concrete' if (x+z)%2 else 'polished_deepslate'
        if x in(168,) and a<=7:t='polished_blackstone'
        if a in(4,) and 169<=x<=177 or x==172 and a<=4:t='lime_concrete'
        if x>=176 and a<=1:t='light_gray_concrete'
        if a==10 and x%3==0:t='sea_lantern'
        A[x,f,z+C]=b(t)
for z in range(-7,8):                       # main viewer: black glass wall, frame and light strips
    for y in range(f+1,f+13):
        cell(167,y,z,'polished_blackstone' if y in(f+1,f+12) else 'black_concrete',over=True)
    cell(168,f+1,z,'polished_blackstone_stairs[facing=west,half=top]' if abs(z)%2 else 'sea_lantern')
for s in (1,-1):
    for y in range(f+1,f+13):cell(167,y,8*s,'sea_lantern' if y%4==3 else 'polished_blackstone',over=True)
    door('x',f,167,10*s,3,3,'cockpit')
    for x in (170,):                        # helm and operations
        for z in range(2,6):cell(x,f+1,z*s,'polished_blackstone_stairs[facing=west,half=top]');cell(x,f+2,z*s,'light_blue_stained_glass_pane[north=true,south=true]')
    for z in (2,4):seat(171,z*s,'west')
    for x in range(173,176):                # holo table (starboard) and radar table (port)
        for z in (7,8,9):cell(x,f+1,z*s,'polished_blackstone' if x!=174 or z!=8 else 'sea_lantern')
    for x in range(171,177):                # side stations below the wall monitors
        cell(x,f+1,15*s,'polished_blackstone');cell(x,f+2,15*s,'polished_blackstone_slab[type=bottom]')
    for x in (172,175):seat(x,13*s,'south' if s>0 else 'north')
    for z in range(8,14):                   # engineering wall aft
        for y in range(f+1,f+7):cell(179,y,z*s,'polished_blackstone' if y in(f+1,f+6) or z in(8,13) else 'black_concrete',over=True)
        cell(178,f+1,z*s,'polished_blackstone_stairs[facing=east,half=top]')
    for z in (9,12):seat(177,z*s,'east')
door('x',f,179,0,3,3,'cockpit')
for s in (1,-1):door('x',f,179,5*s,3,3,'room')
for x in range(173,176):                    # captain's dais
    for z in range(-2,3):cell(x,f+1,z,'polished_deepslate')
for z in range(-2,3):cell(172,f+1,z,'polished_deepslate_stairs[facing=east,half=bottom]');cell(176,f+1,z,'polished_deepslate_stairs[facing=west,half=bottom]')
for s in (1,-1):
    for x in range(173,176):cell(x,f+1,3*s,f'polished_deepslate_stairs[facing={"north" if s>0 else "south"},half=bottom]')
    cell(174,f+2,s,'polished_blackstone_slab[type=bottom]');cell(173,f+2,2*s,'end_rod[facing=up]')
cell(174,f+2,0,'quartz_stairs[facing=east,half=bottom]')
for x in range(168,179):                    # ceiling
    for z in range(-15,16):
        if I[x,f+12,z+C]:cell(x,f+12,z,'sea_lantern' if (x in(171,175) and abs(z)%3==0) else 'gray_concrete' if x in(168,178) or abs(z)%5==0 else 'light_gray_concrete')
# =============================================================== aft rooms and the cockpit lift
for z in (-2,2):wallz(f,180,184,z,HO+12)
pad(LIFTS[2],HO);shaft(LIFTS[2],HO,7)
for x in range(180,185):
    for z in (-2,2):cell(x,f+3,z,'sea_lantern' if x==182 else 'light_gray_concrete',over=True)
for y in range(f+1,f+13):
    for z in range(-1,2):cell(184,y,z,'black_concrete' if y<f+5 else 'white_concrete',over=True)
for z in range(-1,2):cell(180,f,z,'yellow_concrete' if z%2 else 'black_concrete',over=True)
R=Room('H','함장 집무실',180,184,1,z0=3,h=5,z1=10,mark=(182,6));Q=Room('H','통신 암호실',180,184,-1,z0=3,h=5,z1=10,mark=(182,-6))
for r,wd in((R,'dark_oak_planks'),(Q,'gray_concrete')):
    r.floor(wd);r.ceil(5,lamp='sea_lantern',du=3,dv=4,ou=2,ov=2)
R.C='dark_oak'
R.plan('''
...SS
....B
....B
.....
...DD
...D^
.....
SSSSS''',{'S':'dark_oak_planks|dark_oak_shelf[facing={i}]@book,filled_map,spyglass|bookshelf','B':'bookshelf|dark_oak_shelf[facing={f}]@clock,compass,writable_book|bookshelf','D':'dark_oak_slab[type=top]'})
R.p(3,4,2,'white_candle[candles=2,lit=true]')
Q.plan('''
...KK
....k
....k
.....
...v.
KkKkK
.....''',{'K':'black_concrete|observer[facing={i}]|waxed_oxidized_copper_bulb[lit=true]|black_concrete','k':'black_concrete|observer[facing={f}]|sea_lantern|black_concrete'})
# =============================================================== 6F look-out cockpit
f=BR
for x in range(170,186):
    for z in range(-6,7):
        if I[x,f,z+C]:A[x,f,z+C]=b('gray_concrete' if (x+z)%2 else 'polished_deepslate')
        if I[x,f-1,z+C]:A[x,f-1,z+C]=b('smooth_quartz')
pad(LIFTS[2],BR);shaft(LIFTS[2],BR,4)
for z in range(-4,5):cell(174 if abs(z)<4 else 175,f+1,z,'polished_blackstone_stairs[facing=west,half=top]')
for z in (-3,-1,1,3):cell(174,f+2,z,'light_blue_stained_glass_pane[north=true,south=true]')
for z in (-2,2):cell(176,f+1,z,'quartz_stairs[facing=east,half=bottom]')
cell(175,f+1,0,'polished_blackstone');cell(175,f+2,0,'lever[face=floor,facing=west]')
for s in (1,-1):
    for x in range(177,181):cell(x,f+1,5*s,'polished_blackstone');cell(x,f+2,5*s,'polished_blackstone_slab[type=bottom]')
    cell(178,f+1,3*s,'dark_prismarine_stairs[facing=%s,half=bottom]'%('north' if s>0 else 'south'))
for y in range(HO+1,BR+1):cell(183,y,-4,'ladder[facing=west]',over=True,force=True);cell(184,y,-4,'white_concrete',over=True,force=True)
cell(183,BR,-4,'oak_trapdoor[facing=west,half=top,open=false]',over=True,force=True)
ROOMS.append(('BR','전망 조종석',178,f+1,0))
# way-finding boards beside the lift on every deck
DIR={'D':('2F  기관 갑판',['◀ 통신·센서실, 정비실, 서버실','◀ 화물창 리프트, 우주복 보관실','연구실, 셔틀 격납고 ▶','동력·냉각, 보조 기관실 ▶']),'B':('3F  주 갑판',['◀ 캐노피 정원, 도서관, 수족관','함선 전시관은 계단 옆','식당, 의무실, 체력 단련실 ▶','승무원 생활관, 반응로 ▶']),
     'A':('4F  객실 갑판',['◀ 캐노피 라운지, 카페, 게임','대회의실은 계단 옆','천체 관측실, 온실, 극장 ▶','객실, 함장실, 반응로 ▶']),'H':('5F  조종실 갑판',['전망 객실 ▶','조종실 ▶','전망 조종석은 조종실 뒤 리프트'])}
for dk,(t,ls) in DIR.items():text(*((114,FL[dk]+1.9,-3.44,'south') if dk!='H' else (119.44,FL[dk]+1.9,-6,'west')),.62,[(t,'#ffd37f')]+[(l,'#ffffff') for l in ls],bg=-1610612736)
print('upper decks done',len(ROOMS),'rooms',len(DOORS),'doors',len(TEXTS),'texts')

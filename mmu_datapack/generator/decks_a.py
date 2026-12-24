"""4F passenger deck: balcony lounge, cafe, games, observatory, greenhouse, holo room, cinema, suites."""
from decks_b import *
f=Ak
corridor('A',84,103);corridor('A',121,152);corridor('A',154,185)
bulkhead('A',83);bulkhead('A',153);bulkhead('A',186,kind='blast');parts('A',138);parts('A',169)
wallz(f,HX0,HX1,-10,NEXT['A']-2)
# =============================================================== balcony round the garden
fl=I&(Y==f)&(X<=82)&(A>0)
for x,y,z in np.argwhere(fl):
    a=abs(z-C);inn=x<=30 or x>=77
    A[x,y,z]=b('sea_lantern' if (a==9 and x%6==0 and x<77) or (a==0 and x%6==0 and inn) else 'light_gray_concrete' if a==10 or a==3 and inn else 'dark_oak_planks' if a>=11 and x<77 else 'smooth_quartz')
fl=I[:,f]&(A[:,f]>0);hl=I[:,f]&(A[:,f]==0)&I[:,f+1];RIM=set()
for x in range(20,82):
    for z in range(W):
        if fl[x,z] and not A[x,f+1,z] and (hl[x+1,z] or hl[x-1,z] or hl[x,z+1] or hl[x,z-1]) and not (x==GX+9 and 7<=abs(z-C)<=9):RIM.add((x,z))
for x,z in list(RIM):                       # fill the inner corners so that the glass runs on
    for dx,dz in((1,1),(1,-1),(-1,1),(-1,-1)):
        if (x+dx,z+dz) in RIM and (x+dx,z) not in RIM and (x,z+dz) not in RIM:
            for q in((x+dx,z),(x,z+dz)):
                if fl[q] and not A[q[0],f+1,q[1]]:RIM.add(q);break
for x,z in RIM:
    con=[n_ for n_,dx,dz in(('east',1,0),('west',-1,0),('south',0,1),('north',0,-1)) if (x+dx,z+dz) in RIM]
    A[x,f,z]=b('gray_concrete');A[x,f+1,z]=b(pane('light_blue_stained_glass_pane',*con))
def sofa_set(x,z,s,mat='dark_prismarine',tbl='smooth_quartz_slab[type=top]'):
    """U-shaped sofa 6 long, open to the walkway; z = |z| of the open side"""
    o='south' if s>0 else 'north'
    for k in range(6):cell(x+k,f+1,(z+3)*s,f'{mat}_stairs[facing={o},half=bottom]')
    for q in (1,2):cell(x,f+1,(z+q)*s,f'{mat}_stairs[facing=west,half=bottom]');cell(x+5,f+1,(z+q)*s,f'{mat}_stairs[facing=east,half=bottom]')
    for k in (2,3):cell(x+k,f+1,(z+1)*s,tbl)
    cell(x+2,f+2,(z+1)*s,'white_candle[candles=3,lit=true]')
for s in (1,-1):
    o='south' if s>0 else 'north';i_=OP[o]
    sofa_set(33,11,s);planter(33,38,16*s,18*s,f,40+s)
    planter(40,43,12*s,17*s,f,50+s);tree_at(41,15*s,f,4,'cherry_log','cherry_leaves')
    planter(57,60,12*s,17*s,f,52+s);tree_at(58,15*s,f,4,'birch_log','birch_leaves')
    sofa_set(62,11,s,'warped');planter(62,67,16*s,18*s,f,42+s)
    planter(69,75,13*s,17*s,f,54+s);tree_at(72,15*s,f,4,'cherry_log','cherry_leaves')
    for x in (78,79,80,81):cell(x,f+1,16*s,'chiseled_quartz_block');cell(x,f+2,16*s,'potted_fern' if x%2 else 'potted_flowering_azalea_bush')
    for x in range(77,82):cell(x,f+1,13*s,f'dark_prismarine_stairs[facing={o},half=bottom]')
for x in range(46,55):                      # sky bar on the starboard side
    cell(x,f+1,12,'polished_blackstone' if x%2 else 'waxed_copper_block');cell(x,f+2,12,'smooth_quartz_slab[type=bottom]')
    if x%2==0:cell(x,f+1,10,'dark_oak_slab[type=bottom]')
    for y,t in((1,'polished_blackstone'),(2,'warped_shelf[facing=north]@potion,honey_bottle,dragon_breath'),(3,'warped_shelf[facing=north]@experience_bottle,potion,glass_bottle'),(4,'sea_lantern' if x%2 else 'polished_blackstone')):cell(x,f+y,16,t)
for z in (13,14):cell(46,f+1,z,'polished_blackstone');cell(46,f+2,z,'smooth_quartz_slab[type=bottom]')
for x in range(46,55):                      # music corner on the port side
    for z in range(12,17):cell(x,f+1,-z,'dark_oak_slab[type=bottom]')
for x,z,t in((48,14,'black_concrete|black_concrete_powder'),(49,14,'black_concrete|black_concrete'),(50,14,'black_concrete'),(49,15,'black_concrete'),(50,15,'black_concrete'),(48,15,'black_concrete')):
    cell(x,f+1,-z,t.split('|')[0],over=True)
for x in (48,49,50):cell(x,f+2,-14,'quartz_slab[type=bottom]');cell(x,f+2,-15,'polished_blackstone_slab[type=bottom]')
cell(49,f+1,-12,'dark_oak_stairs[facing=south,half=bottom]',over=True)
cell(52,f+1,-15,'jukebox',over=True);cell(53,f+1,-15,'note_block',over=True);cell(53,f+2,-15,'note_block');cell(46,f+1,-16,'note_block',over=True)
for x in range(46,55,2):cell(x,f+1,-10,'dark_oak_stairs[facing=north,half=bottom]')
# bow viewing deck
for z in (-8,-7,-6,-3,-2,-1,1,2,3,6,7,8):cell(26,f+1,z,'dark_prismarine_stairs[facing=east,half=bottom]')
for z in (-5,0,5):cell(26,f+1,z,'chiseled_quartz_block');cell(26,f+2,z,'white_candle[candles=3,lit=true]')
for z in (-6,0,6):                          # telescopes
    cell(22,f+1,z,'polished_blackstone_wall[up=true]');cell(22,f+2,z,'waxed_copper_block');cell(21,f+2,z,'waxed_lightning_rod[facing=west]')
for s in (1,-1):planter(27,30,12*s,15*s,f,60+s)
ROOMS.append(('A','캐노피 라운지',50,f+1,9))
# =============================================================== cafe with the sky lounge / games
R,Q=pair('A',84,103,'카페','게임 라운지',h=7)
for z in range(12,24):
    for y in range(f+1,f+8):cell(104,y,z,'polished_andesite' if z in(12,23) else 'sea_lantern' if y==f+7 and z in(15,20) else 'white_concrete' if y==f+7 else 'air',over=True)
N=Room('A','스카이 라운지',105,119,1,z0=11,h=7,mark=(112,18))
R.floor(lambda u,v:'stripped_cherry_log[axis=x]' if v%4==3 else 'cherry_planks');N.floor(lambda u,v:'stripped_cherry_log[axis=x]' if v%4==0 else 'cherry_planks')
R.ceil(7,rib='smooth_quartz',lamp='ochre_froglight',du=5,dv=5,ou=2,ov=2);N.ceil(7,rib='smooth_quartz',lamp='ochre_froglight',du=5,dv=5,ou=2,ov=2)
R.C='cherry'
R.plan('''
sSsSsS.............p
S...................
s....K........v.v...
S....K........TLT...
s....K........^.^...
S....K..............
s....K....v.v...v.v.
S....K....TLT...TLT.
s....K....^.^...^.^.
.....K..............
KKKKKK....v.v...v.v.
..........TLT...TLT.
....v.v...^.^...^.^.
....TLT.............
....^.^...v.v...v.v.
..........TLT...TLT.
..........^.^...^.^.''',{'S':'polished_blackstone|cherry_shelf[facing={a}]@cookie,cake,pumpkin_pie|cherry_shelf[facing={a}]@honey_bottle,milk_bucket,potion|smooth_quartz','s':'polished_blackstone|smoker[facing={a},lit=true]|cherry_shelf[facing={a}]@bread,cookie,glow_berries|smooth_quartz','K':'waxed_copper_block|smooth_quartz_slab[type=bottom]'})
R.text(5.6,4.5,3.2,'a',.8,[('오늘의 메뉴','#ffd37f'),('별빛 라떼  ·  달 쿠키','#ffffff')],bg=-1610612736)
N.C='cherry'
N.plan('''
p.............p
...............
...............
...............
.v.v.v...v.v.v.
.TLTLT...TLTLT.
.^.^.^...^.^.^.
...............
......vvv......
......TLT......
......^^^......
...............
.^^^.^^^.^^^.p.''',{})
Q.floor(lambda u,v:'black_concrete' if (u+v)%5 else 'purple_concrete' if u%2 else 'blue_concrete');Q.ceil(7,base='black_concrete',rib='gray_concrete',lamp='pearlescent_froglight',du=5,dv=4,ou=2,ov=2)
def arcade(col):return f'black_concrete|{col}_stained_glass|black_concrete|{col}_concrete'
Q.plan('''
aAbBcC........dDeE..
....................
....................
GGGGGG.....vvvvv....
GGGGGG..............
GGGGGG.....SSSSS....
...................X
...................Y
..v.v..............X
.>HHHH<....GGGG.....
.>HHHH<....GGGG.....
..^.^......GGGG.....
...........GGGG.....
fFgG................
.........^^^^^......''',{'a':arcade('red'),'A':arcade('orange'),'b':arcade('lime'),'B':arcade('cyan'),'c':arcade('blue'),'C':arcade('magenta'),'d':arcade('yellow'),'D':arcade('light_blue'),'e':arcade('pink'),'E':arcade('green'),'f':arcade('red'),'F':arcade('cyan'),'g':arcade('lime'),'G':arcade('purple'),
 'S':'black_concrete','H':'polished_blackstone','X':'black_concrete|target|black_concrete','Y':'black_concrete|black_concrete|black_concrete'}|{'G':'green_wool'})
for u0,v0,u1,v1 in((0,3,5,5),(11,9,14,12)):  # pool table and air hockey: felt with a wooden rim
    for u in range(u0,u1+1):
        for v in range(v0,v1+1):Q.p(u,v,1,'dark_oak_planks' if u in(u0,u1) or v in(v0,v1) else 'green_wool' if u0==0 else 'white_wool',over=True)
for u in (2,3,4,5):Q.p(u,9,2,['quartz_slab[type=bottom]','polished_blackstone_slab[type=bottom]'][u%2]);Q.p(u,10,2,['polished_blackstone_slab[type=bottom]','quartz_slab[type=bottom]'][u%2])
Q.text(13,5.45,1.75,'i',1.1,[('HOLO RACER','#ff7fe8'),('1P  98,400','#ffffff'),('2P  87,150','#7fe8ff')],bg=-1610612736)
# =============================================================== conference room off the stair lobby
door('z',f,117,-10);sign(115,f+4,-9,'south',['대회의실'])
M=Room('A','대회의실',105,119,-1,z0=11,h=7,mark=(108,-18))
M.floor(lambda u,v:'gray_wool' if 2<=u<=12 and 3<=v<=10 else 'dark_oak_planks');M.ceil(7,base='white_concrete',rib='dark_oak_planks',lamp='sea_lantern',du=5,dv=5,ou=2,ov=2)
M.C='dark_oak'
M.plan('''
WWWWWWWWW......
...............
...............
...v.v.v.v.v...
...TTLTTTLTT...
..>TBBBBBBBT<..
..>TBBBBBBBT<..
...TTLTTTLTT...
...^.^.^.^.^...
...............
...............
...............
p.SSSS...SSSS.p''',{'W':'black_concrete|black_concrete|black_concrete|black_concrete|black_concrete','B':'polished_blackstone','S':'dark_oak_planks|dark_oak_shelf[facing={i}]@book,filled_map,writable_book'})
M.text(4,.55,1.6,'o',1.25,[('MMU 함대 회의','#7fe8ff'),('1. 항로 점검','#ffffff'),('2. 연료·보급 현황','#ffffff'),('3. 승무원 교대','#ffffff')],kind='')
M.text(7,5.5,1.3,'i',.8,[('◇ 성계 지도 ◇','#7fe8ff')]);M.text(7,5.5,1.3,'o',.8,[('◇ 성계 지도 ◇','#7fe8ff')])
# =============================================================== observatory / greenhouse
R,Q=pair('A',121,137,'천체 관측실','온실',h=8)
rng=np.random.default_rng(11);cu,cv=8,10
def ring_(u,v):
    d=((u-cu)**2+(v-cv)**2)**.5
    return 'light_gray_concrete' if any(abs(d-q)<.36 for q in(4,6.2,8.2)) else 'sea_lantern' if rng.random()<.02 else 'black_concrete'
R.floor(ring_);R.ceil(8,base='black_concrete',rib=None,lamp='black_concrete')
for u in range(17):
    for v in range(20):
        if rng.random()<.10:R.p(u,v,9,'sea_lantern' if rng.random()<.6 else 'white_concrete',over=True)
        elif rng.random()<.05:R.p(u,v,8,'end_rod[facing=down]')
def ball(R,u,v,h,r,mats):
    for a in range(-int(r)-1,int(r)+2):
        for c in range(-int(r)-1,int(r)+2):
            for k in range(-int(r)-1,int(r)+2):
                if (a*a+c*c+k*k)**.5<=r:R.p(u+a,v+c,h+k,mats[(k+a+9)%len(mats)],over=True)
ball(R,cu,cv,5,1.8,['ochre_froglight']);R.p(cu,cv,1,'polished_blackstone');R.p(cu,cv,2,'iron_chain[axis=y]');R.p(cu,cv,3,'iron_chain[axis=y]',over=False)
for u,v,h,r,m in((4,10,6,.6,['polished_granite']),(8,16,4,1,['blue_concrete','light_blue_concrete','green_concrete']),(14,7,6,1,['red_terracotta','orange_terracotta']),(2,4,5,1.3,['smooth_sandstone','cut_sandstone','orange_terracotta'])):
    ball(R,u,v,h,r,m)
    for k in range(int(h+r)+1,9):R.p(u,v,k,'iron_chain[axis=y]')
for a,c in((2,0),(-2,0),(0,2),(0,-2),(2,1),(2,-1),(-2,1),(-2,-1),(1,2),(1,-2),(-1,2),(-1,-2)):R.p(2+a,4+c,5,'smooth_sandstone_slab[type=bottom]')
R.C='polished_blackstone'
R.plan('''
.................
.................
.................
............>...<
.................
................<
.................
................<
.................
>................
.................
>................
.................
>................
.................
.................
.................
.................
.vvv.........vvv.''',{})
for u,v,h,t in((12,15,1,'polished_deepslate'),(12,15,2,'polished_deepslate_wall[up=true]'),(12,14,3,'waxed_copper_block'),(12,15,3,'white_concrete'),(12,16,3,'white_concrete'),(12,16,4,'white_concrete'),(12,17,4,'white_concrete'),(12,17,5,'light_blue_stained_glass'),(12,13,1,'dark_oak_stairs[facing={i},half=bottom]')):R.p(u,v,h,t,over=True)
R.text(8,.45,3.6,'o',.8,[('현재 시각 {clock}','#7fe8ff'),('달 {moon}','#ffffff')],kind='sky',bg=-1610612736)
Q.floor(lambda u,v:'polished_andesite' if 7<=u<=9 or v<=1 or v==10 else 'grass_block[snowy=false]');Q.ceil(8,base='light_blue_stained_glass',rib='smooth_quartz',lamp='ochre_froglight',du=4,dv=4)
rng=np.random.default_rng(12)
CR=['wheat[age=7]','carrots[age=7]','potatoes[age=7]','beetroots[age=3]']
for j,(ua,ub) in enumerate(((0,6),(10,16))):
    for v in range(2,10):                   # vegetable plots, water channel in the middle
        for u in range(ua,ub+1):
            edge=u in(ua,ub) or v in(2,9)
            if edge:Q.p(u,v,1,'spruce_slab[type=bottom]');continue
            if u==(ua+ub)//2:Q.p(u,v,0,'water',over=True);continue
            Q.p(u,v,0,'farmland[moisture=7]',over=True);Q.p(u,v,1,CR[(v-3)//2+j if (v-3)//2+j<4 else 0])
    for u in range(ua,ub+1):
        for v in range(11,20):
            if rng.random()<.55:Q.p(u,v,1,['fern','short_grass','flowering_azalea','azalea','pink_tulip','cornflower','allium','oxeye_daisy','lily_of_the_valley','firefly_bush'][int(rng.integers(10))])
for u,v,h,lg_,lf in((3,14,5,'oak_log','flowering_azalea_leaves'),(13,14,5,'cherry_log','cherry_leaves')):
    for k in range(1,h+1):Q.p(u,v,k,lg_+'[axis=y]',over=True)
    for a in range(-3,4):
        for c in range(-3,4):
            for k in range(-2,3):
                if (a*a+c*c+(k*1.4)**2)**.5<=2.6:Q.p(u+a,v+c,h+k,lf+'[persistent=true,distance=1]')
Q.p(5,12,1,'bee_nest[facing={i},honey_level=5]',over=True);Q.p(0,12,1,'composter[level=6]',over=True);Q.p(16,12,1,'composter[level=3]',over=True)
for u in (7,9):Q.p(u,18,1,'oak_stairs[facing={o},half=bottom]')
Q.p(8,18,1,'oak_stairs[facing={o},half=bottom]')
# =============================================================== holo room / cinema
R,Q=pair('A',139,152,'홀로 시뮬레이션실','극장',h=8)
R.floor(lambda u,v:'yellow_concrete' if u%4==1 or v%4==1 else 'black_concrete');R.ceil(8,base='black_concrete',rib='yellow_concrete',lamp='sea_lantern',du=4,dv=4,ou=3,ov=3)
for v in range(8,20):                       # the running program: a small shore under cherry trees
    for u in range(14):
        if v<R.depth(u):
            w_=v-(12+2.2*np.sin(u*.6))
            R.p(u,v,0,'grass_block[snowy=false]' if w_<0 else 'sand' if w_<2 else 'light_blue_stained_glass',over=True)
            if w_>=2:R.p(u,v,0,'water',over=True);R.p(u,v,-1,'sand' if w_<4 else 'light_blue_stained_glass',over=True)   # one deep, level with the beach
            elif w_<0 and rng.random()<.4:R.p(u,v,1,['short_grass','oxeye_daisy','pink_tulip','fern'][int(rng.integers(4))])
for u,v,h in((3,9,4),(11,9,5)):
    for k in range(1,h+1):R.p(u,v,k,'cherry_log[axis=y]',over=True)
    for a in range(-3,4):
        for c in range(-3,4):
            for k in range(-1,3):
                if (a*a+c*c+(k*1.5)**2)**.5<=2.5:R.p(u+a,v+c,h+k,'cherry_leaves[persistent=true,distance=1]')
R.C='polished_blackstone'
R.plan('''
..............
..............
.QQ........QQ.
..............
......HHH.....
......HhH.....
......HHH.....''',{'H':'polished_blackstone','h':'polished_blackstone|sea_lantern','Q':'polished_blackstone|light_blue_stained_glass_pane[east=true,west=true]'})
R.text(7,5,3.1,'i',.8,[('홀로 프로그램 07','#7fe8ff'),('벚꽃 해변','#ffd9f0')],bg=-1610612736)
Q.floor(lambda u,v:'black_concrete' if v>14 else 'red_wool' if 6<=u<=7 else 'gray_wool');Q.ceil(8,base='black_concrete',rib='gray_concrete',lamp='sea_lantern',du=6,dv=6,ou=3,ov=2)
Q.C='crimson'
for r,v in enumerate((4,7,10,13)):          # rows step down to the screen
    lift_=[2,1,1,0][r]
    for u in range(14):
        if u in(6,7):continue
        for w_ in (0,1,2) if r<3 else (0,1):
            for h in range(1,lift_+1):Q.p(u,v+w_-1,h,'gray_concrete')
        Q.p(u,v,lift_+1,'crimson_stairs[facing={i},half=bottom]')
for u in (6,7):                             # aisle steps
    for v,h in((3,1),(4,2),(5,2),(6,1),(7,1),(8,1),(9,1),(10,1),(11,1)):
        for k in range(1,h+1):Q.p(u,v,k,'gray_concrete')
    Q.p(u,2,1,'quartz_stairs[facing={o},half=bottom]');Q.p(u,3,2,'quartz_stairs[facing={o},half=bottom]')
    Q.p(u,6,2,'quartz_stairs[facing={i},half=bottom]');Q.p(u,12,1,'quartz_stairs[facing={i},half=bottom]')
for u in range(14):
    for h in range(1,9):Q.p(u,18,h,'red_wool' if u in(0,1,12,13) else 'black_concrete' if h in(1,8) else 'white_concrete')
Q.text(6.5,17.45,3.2,'i',2.4,[('별을 향해','#1a1a2e'),('- 상영 중 -','#444466')]);Q.p(6,0,7,'black_concrete')
# =============================================================== suites
def suite(x0,x1,side,col,name,captain=False):
    w=x1-x0+1;R=Room('A',name,x0,x1,side,h=6,mark=(x0+3,side*9));c=x0+3
    door('z',f,c,3*side);nm=name.split(' ');sign(c+2,f+4,2*side,'west',nm if len(nm)>1 else [name],hang=True)
    for k in(-1,0,1):cell(c+k,f,2*side,'light_blue_concrete',over=True)
    wd='dark_oak' if captain else 'birch' if side>0 else 'cherry'
    R.floor(lambda u,v:'smooth_quartz' if 8<=v<=11 and u<=2 else f'{wd}_planks' if v<8 or v>=12 and not(2<=u<=5 and 14<=v<=18) and v>=8 else f'{col}_wool' if v>=12 else f'{wd}_planks')
    for u in range(w):
        for v in range(1,7):
            if 1<=u<=w-3 and 3<=v<=6:R.p(u,v,0,f'{col}_wool',over=True)
    R.ceil(6,base='white_concrete',rib=None,lamp='sea_lantern',du=4,dv=5,ou=3,ov=2);R.C=wd
    for v in range(7,13):                   # bathroom box with its own way in from the passage
        for h in range(1,7):
            if v in(7,12):
                for u in range(0,4):R.p(u,v,h,'white_concrete')
            elif not(v==10 and h<=2):R.p(3,v,h,'white_concrete')
    R.plan('''
W......
W......
.......
.vvv...
s......
s.TL...
s......''' if w==7 else '''
W......B
W......B
........
.vvvv..B
s.......
s.TLT...
s.......''',{'W':f'{wd}_planks|{wd}_planks|{wd}_shelf[facing={{a}}]@book,potion,compass','B':f'bookshelf|{wd}_shelf[facing={{f}}]@spyglass,filled_map,clock|bookshelf|{wd}_slab[type=bottom]','s':'black_concrete|black_concrete|black_concrete'})
    R.p(0,3,1,f'{wd}_planks');R.p(0,3,2,'potted_fern')
    for v,t in((8,'water_cauldron[level=3]'),(9,'smooth_quartz_slab[type=top]')):R.p(0,v,1,t);R.p(0,v,3,'light_blue_stained_glass_pane[north=true,south=true]')
    R.p(0,11,1,'quartz_stairs[facing={o},half=bottom]');R.p(2,8,4,'waxed_lightning_rod[facing=down]');R.p(2,8,0,'waxed_copper_grate',over=True);R.p(2,8,5,'waxed_copper_grate')
    bed(R,2,16,1,col,'o');bed(R,3,16,1,col,'o')
    for u in (1,4):R.p(u,17,1,f'{wd}_planks');R.p(u,17,2,'white_candle[candles=2,lit=true]')
    for u in range(1,5):R.p(u,18,1,f'{wd}_planks');R.p(u,18,2,f'{col}_wool');
    R.p(0,13,1,f'{wd}_planks');R.p(0,14,1,f'{wd}_planks');R.p(0,13,2,'barrel[facing=up]');R.p(0,14,2,'barrel[facing=up]')
    R.p(w-1,13,1,f'{wd}_slab[type=top]');R.p(w-1,14,1,f'{wd}_slab[type=top]');R.p(w-1,13,2,f'light_blue_stained_glass_pane[north=true,south=true]');R.p(w-2,14,1,f'{wd}_stairs[facing={{f}},half=bottom]')
    for u in range(1,w-1):R.p(u,20,1,f'{wd}_stairs[facing={{i}},half=bottom]')
    R.p(w-1,8,1,'chiseled_quartz_block');R.p(w-1,8,2,'potted_flowering_azalea_bush')
    if captain:
        for u in (4,5):
            for v in (5,):R.p(u,v,1,'cartography_table',over=True)
        R.p(w-1,17,1,'polished_blackstone');R.p(w-1,17,2,'dragon_egg');R.p(w-1,18,1,'lodestone')
    R.text(.58,5,2.0,'a',.6,[('MMU 객실 정보','#7fe8ff'),('{clock}','#ffffff')],kind='sky')
    return R
SX=((154,160),(162,168),(170,176),(178,185))
for (x0,x1) in SX[:-1]:
    if x1+1!=169:parts('A',x1+1)
SC=['cyan','light_blue','lime','blue'];SP=['magenta','orange','yellow','red']
for i,(x0,x1) in enumerate(SX):
    suite(x0,x1,1,SC[i],'함장실' if i==3 else f'객실 {i+1}',captain=i==3);suite(x0,x1,-1,SP[i],f'객실 {i+4}')
# =============================================================== reactor gallery
for s in (1,-1):
    for x in range(193,229,6):              # switchgear along the hull
        d=0
        while I[x,f+1,C+s*(13+d)]:d+=1
        z=13+d-1
        if d>=5:
            for k in range(4):
                for y,t in((1,'polished_blackstone'),(2,'waxed_copper_bulb[lit=true]' if k in(1,2) else 'waxed_copper_block'),(3,'observer[facing=%s]'%('north' if s>0 else 'south') if k in(1,2) else 'waxed_copper_block'),(4,'polished_blackstone')):cell(x+k,f+y,z*s,t)
    for z in (6,7,8):cell(190,f+1,z*s,'polished_blackstone_stairs[facing=west,half=top]');cell(190,f+2,z*s,'light_blue_stained_glass_pane[north=true,south=true]')
    cell(188,f+1,7*s,'dark_prismarine_stairs[facing=west,half=bottom]')
text(191.02,f+3.2,0,'west',1.2,[('반응로 출력 {rx}%','#7fe8ff')],kind='reactor',bg=-1610612736)
print('passenger deck done',len(ROOMS),'rooms',len(DOORS),'doors')

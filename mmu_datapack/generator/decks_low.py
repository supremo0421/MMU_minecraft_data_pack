"""1F cargo pod and 2F engineering deck."""
from frame import *
SH='polished_andesite_slab[type=top]'
def stripes(R,u0,u1,v0,v1):
    """hazard border painted into the floor"""
    for u in range(u0,u1+1):
        for v in range(v0,v1+1):
            if u in(u0,u1) or v in(v0,v1):R.p(u,v,0,'yellow_concrete' if (u+v)%2 else 'black_concrete',over=True)
# =============================================================== 1F  cargo pod, z -7..7 -> v 0..14
f=G
for x in range(18,105):
    for z in range(-12,13):
        cell(x,f,z,'gray_concrete' if abs(z)<=3 else 'smooth_stone',over=True)
        if abs(z)==4:cell(x,f,z,'yellow_concrete' if x%4<2 else 'gray_concrete',over=True)
        if (x%6==3 and z in(-3,3)):cell(x,D-1,z,'sea_lantern',over=True)
        if x%12==6 and abs(z)<=11:cell(x,D-2,z,'polished_andesite',over=True)          # ceiling ribs
for x in (34,60,86):bulkhead('G',x,D-2)
R=Room('G','선수 터빈실',18,33,z0=-7,h=7,mark=(29,3))
rad=[3.4,3.4,3.4,3.4,2.7,2.7,1.8,1.8,1.0]
for i,q in enumerate(rad):                  # intake turbine housing on the ship axis
    for y in range(G+1,G+8):
        for z in range(-4,5):
            r=((y-26)**2+z*z)**.5
            if r<=q:cell(18+i,y,z,'sea_lantern' if i==8 else 'waxed_copper_block' if i in(1,4,7) else 'iron_block' if i%2 else 'polished_deepslate')
for z in (-5,5):                            # coolant feeds
    for x in range(18,27):cell(x,G+5,z,'waxed_copper_grate' if x%3==0 else 'waxed_cut_copper')
    for x in (19,22,25):
        for y in range(G+1,G+5):cell(x,y,z,'waxed_lightning_rod[facing=up]')
stripes(R,0,10,2,12)
R.plan('''
MMOMMOMMO..CC...
................
................
................
................
...........[<...
...........[....
...........[<...
...........[....
...........[<...
................
................
................
................
mmommommo..cc...''',{'M':'polished_blackstone|blast_furnace[facing={o},lit=true]|polished_andesite_slab[type=bottom]','m':'polished_blackstone|blast_furnace[facing={i},lit=true]|polished_andesite_slab[type=bottom]',
 'O':'waxed_copper_block|waxed_copper_bulb[lit=true]|waxed_copper_block','o':'waxed_copper_block|waxed_copper_bulb[lit=true]|waxed_copper_block','C':'chest[facing={o}]','c':'chest[facing={i}]'})
R.text(11,7,3,'a',.9,[('선수 흡기 터빈','#7fe8ff'),('회전수 {rpm} rpm','#ffffff'),('흡기 압력 정상','#8dff9a')],kind='turbine',bg=-1610612736)
R=Room('G','화물창',35,59,z0=-7,h=7,mark=(47,0))
for i,x in enumerate((37,44,51)):
    for s in (1,-1):
        z=5 if s>0 else -7;c1=['cyan','orange','white'][(i+(s<0))%3];c2=['light_gray','lime','blue'][(i+2*(s<0))%3]
        container(x,G+1,z,c1,door='west' if i else 'east')
        if (i,s) in((0,1),(1,1),(1,-1),(2,-1)):container(x,G+4,z,c2,door='east')
for x in range(36,60):                      # gantry crane
    for s in (1,-1):cell(x,D-2,4*s,'polished_deepslate',over=True)
for z in range(-4,5):cell(47,D-2,z,'yellow_concrete' if abs(z)!=2 else 'black_concrete',over=True);cell(48,D-2,z,'yellow_concrete',over=True)
for y in (28,27):cell(47,y,0,'iron_chain[axis=y]')
for x in (46,47,48):
    for z in (-1,0,1):cell(x,26,z,'barrel[facing=up]' if (x+z)%2 else 'spruce_planks')
R=Room('G','탐사 로버 차고',61,85,z0=-7,h=7,mark=(76,0))
stripes(R,3,14,3,11)
for x in range(66,73):                      # six-wheeled rover, 7 long
    for z in (-1,0,1):cell(x,G+2,z,'white_concrete' if x<72 else 'light_gray_concrete')
    for z in (-2,2):
        if x in(66,69,72):cell(x,G+1,z,'black_concrete')
        cell(x,G+2,z,'polished_andesite_slab[type=bottom]')
for x in (66,67,68):
    for z in (-1,0,1):cell(x,G+3,z,'cyan_stained_glass' if x<68 or z else 'iron_block')
for z in (-1,0,1):cell(70,G+3,z,'barrel[facing=up]');cell(71,G+3,z,'waxed_copper_bulb[lit=true]' if z==0 else 'orange_concrete')
for z in (-1,0,1):cell(65,G+2,z,'sea_lantern' if z else 'iron_block')
for z in (-1,0,1):cell(67,G+4,z,'smooth_quartz_slab[type=bottom]')
cell(68,G+4,0,'smooth_quartz');cell(68,G+5,0,'waxed_lightning_rod[facing=up]')
R.plan('''
RrR.RrR..RrR...FFF.WWWWW.
RrR.RrR..RrR...FFF.......
...............FFF.......
.........................
.........................
.........................
.........................
.........................
.........................
.........................
.........................
.........................
...............KKK.......
SsSsSsSs..SsSs.KKK.......
SsSsSsSs..SsSs.KKK.CCCCC.''',{'R':'barrel[facing={o}]|'+SH+'|barrel[facing={o}]|'+SH,'r':'light_gray_concrete|'+SH+'|cyan_concrete|'+SH,'S':'barrel[facing={i}]|'+SH+'|orange_concrete|'+SH,'s':'spruce_planks|'+SH+'|barrel[facing={i}]|'+SH,
 'F':'waxed_copper_block|red_concrete|red_concrete|waxed_copper_block','K':'waxed_copper_block|light_blue_stained_glass|light_blue_stained_glass|waxed_copper_block','W':'crafting_table||pale_oak_shelf[facing={o}]@iron_pickaxe,spyglass,compass','C':'chest[facing={i}]@torch*32,bread*16,iron_ingot*8'})
R.text(17,3.2,2.0,'o',.8,[('연료','#ffb0a0')]);R.text(17,10.8,2.0,'i',.8,[('냉각수','#9fe8ff')])
R=Room('G','하역장',87,104,z0=-7,h=7,mark=(100,0))
L2=LIFTS[1];pad(L2,G);shaft(L2,G,7)
for x in range(88,97):                      # back wall of the pod lift, straight against the round hull
    for y in range(G+1,D-1):
        for z in range(8,13):cell(x,y,z,('black_concrete' if 91<=x<=93 and y<G+5 else 'light_gray_concrete' if x in(88,96) else 'white_concrete') if z==8 else 'white_concrete',over=True)
for x in (88,96):
    for z in range(4,8):
        for y in range(G+1,D-1):cell(x,y,z,'sea_lantern' if y in(G+2,G+4) and z in(5,) else 'light_gray_concrete' if y>G+1 else 'polished_blackstone')
for x in range(88,97):cell(x,D-3,3,'yellow_concrete' if x%2 else 'black_concrete');cell(x,D-2,3,'white_concrete')
text(92,D-3+.18,2.44,'north',1.6,[('화물창 리프트  1F','#ffffff')],bg=-1442840576)
def straight(f0,f1,x0,z0,z1):               # one straight flight climbing to the stern
    n=f1-f0
    for i in range(n):
        for z in range(z0,z1+1):
            box(x0+i,x0+i,f0+1+i,min(f0+5+i,f1+4),z,z,'air')
            cell(x0+i,f0+1+i,z,'polished_andesite_stairs[facing=east,half=bottom]',over=True)
            if i:cell(x0+i,f0+i,z,'polished_andesite_stairs[facing=west,half=top]',over=True)
        rail(x0+i,f0+2+i,z1,'south')
straight(G,D,90,-7,-5)
R.plan('''
......................
......................
......................
......................
......................
......................
......................
......................
......................
......................
......................
..................
..................
...........TBB.bb.
...........TBb.Bb.''',{'T':'crafting_table'})
R.plan('nnn',{},u0=13,v0=0);R.C='dark_prismarine'
R.plan('^.^',{},u0=13,v0=1)
R.text(14,.2,2.3,'o',.7,[('하역 관리','#ffd37f'),('적재율 68%','#ffffff')],bg=-1610612736)
# =============================================================== 2F  engineering, corridor |z|<=2
f=D
corridor('D',31,84);corridor('D',86,103);corridor('D',121,133);corridor('D',155,186)
for x in (30,85,134,154,187):bulkhead('D',x)
def pair(deck,x0,x1,left,right,h=5,xc=None,door_=True):
    """two rooms either side of the corridor -> (starboard +z, port -z)"""
    out=[]
    for s,n in ((1,left),(-1,right)):
        if not n:out.append(None);continue
        r=Room(deck,n,x0,x1,s,h=h);c=xc or (x0+x1)//2;out.append(r)
        if door_:
            door('z',FL[deck],c,3*s);nm=n.split(' ');sign(c+2,FL[deck]+4,2*s,'west',[n[:7]] if len(nm)==1 else [' '.join(nm[:-1])[:8],nm[-1]],hang=True)
            for k in(-1,0,1):cell(c+k,FL[deck],2*s,ACC[deck]+'_concrete',over=True)
    return out
def parts(deck,x,sides=(1,-1),z1=40):
    for s in sides:wallx(FL[deck],x,4*s,z1*s,NEXT[deck]-2)
for x in (48,67,):parts('D',x)
# --- bow: sensors and communications
R=Room('D','통신·센서실',18,29,z0=-9,h=7,mark=(26,0))
R.floor(lambda u,v:'gray_concrete' if (u-4)**2+(v-9)**2>14 else 'cyan_concrete' if (u-4)**2+(v-9)**2>6 else 'black_concrete')
R.plan('''
SSSSSSSSS...
............
..vvvvv.....
..uuuuu.....
............
...........p
............
............
............
............
............
............
............
...........p
............
..nnnnn.....
..^^^^^.....
............
SSSSSSSSS...''',{'S':'polished_blackstone|sculk|sculk|polished_blackstone'})
for h,r in((1,1.5),(2,.5),(3,.5),(4,1.5),(5,.5),(6,.5),(7,1.5)):   # sensor mast
    for u in range(2,7):
        for v in range(7,12):
            q=((u-4)**2+(v-9)**2)**.5
            if q<=r:R.p(u,v,h,'sea_lantern' if q<.6 and h in(2,3,5,6) else 'waxed_copper_block' if h==4 else 'polished_blackstone')
R.text(4,.45,2.2,'o',.9,[('장거리 센서','#7fe8ff'),('수신 감도 {sig}%','#ffffff')],kind='sensor',bg=-1610612736)
R.text(4,17.55,2.2,'i',.9,[('통신 채널','#7fe8ff'),('전 채널 정상','#8dff9a')],bg=-1610612736)
# --- robotics / parts store
R,Q=pair('D',31,47,'로봇 정비실','부품 창고')
R.floor(lambda u,v:'light_gray_concrete');R.ceil()
stripes(R,1,7,2,5)
R.plan('''
KkaK.......KkSkC.
.................
.................
.................
G........g..g..gC
G................''',{'K':'smithing_table||pale_oak_shelf[facing={o}]@iron_pickaxe,iron_axe,shears','k':'crafting_table||pale_oak_shelf[facing={o}]@redstone,repeater,comparator','a':'anvil[facing={f}]||pale_oak_shelf[facing={o}]@copper_ingot,iron_ingot,gold_ingot','S':'stonecutter[facing={o}]||pale_oak_shelf[facing={o}]@observer,piston,lever',
 'C':'chest[facing={f}]','G':'waxed_copper_block|waxed_copper_bulb[lit=true]|waxed_copper_block','g':'chiseled_polished_blackstone|waxed_copper_golem_statue[facing={i},copper_golem_pose=standing]||||lodestone'})
for (u,v),t in {(3,4):'polished_deepslate|iron_block|iron_block|white_concrete',(5,4):'polished_deepslate|iron_block|iron_block|white_concrete',(4,4):'||waxed_copper_bulb[lit=true]|white_concrete|observer[facing={i}]',
                (2,4):'|waxed_lightning_rod[facing=down]|polished_deepslate|orange_concrete',(6,4):'|waxed_lightning_rod[facing=down]|polished_deepslate|orange_concrete',(4,5):'||waxed_copper_block|waxed_copper_block'}.items():
    for h,q in enumerate(t.split('|'),1):
        if q:R.p(u,v,h,q)
R.text(4,1.55,4.1,'i',.7,[('정비 로봇 RX-7','#ffd37f'),('점검 중','#ffffff')])
Q.floor('smooth_stone');Q.ceil()
Q.plan('''
.................
.................
A..C..E...A..C..E
C..A..A...E..A..C
E..E..C...C..E..A
A..C..A...A..C..E''',{'A':'barrel[facing=up]|'+SH+'|barrel[facing=up]|'+SH,'C':'cyan_concrete|'+SH+'|light_gray_concrete|'+SH,'E':'spruce_planks|'+SH+'|orange_concrete|'+SH})
# --- servers / armoury
R,Q=pair('D',49,66,'서버실','무기고')
R.floor(lambda u,v:'cyan_concrete' if v==1 else 'black_concrete');R.ceil(base='gray_concrete',rib='black_concrete',lamp='verdant_froglight',du=6,dv=3,ou=1,ov=1)
def rack(k):return ['black_concrete|observer[facing={a}]|sea_lantern|observer[facing={a}]','black_concrete|waxed_oxidized_copper_bulb[lit=true]|black_concrete|observer[facing={a}]','black_concrete|observer[facing={a}]|black_concrete|waxed_oxidized_copper_bulb[lit=true]','black_concrete|sculk|observer[facing={a}]|black_concrete'][k%4]
for u in (0,3,6,11,14,17):
    for v in range(2,6):R.plan('S',{'S':rack(u+3*v)},u0=u,v0=v)
R.plan('.nnn...........nn.',{})
R.text(2,.45,2.4,'o',.7,[('서버 온도 21°C','#8dff9a'),('부하 {load}%','#ffffff')],kind='server',bg=-1610612736)
Q.floor(lambda u,v:'polished_deepslate' if (u+v)%2 else 'gray_concrete');Q.ceil(lamp='sea_lantern',du=4,dv=3,ou=1,ov=1)
W1='polished_blackstone|polished_blackstone_slab[type=bottom]|dark_oak_shelf[facing={o}]@'
Q.plan('''
12121.......12121.
..................
...XXXX....XXXX...
...XXXX....XXXX...
..................
LlLlLl..aa..lLlLlL''',{'1':W1+'iron_sword,bow,iron_axe','2':W1+'crossbow,shield,trident','X':'barrel[facing=up]','L':'iron_block|dark_oak_shelf[facing={i}]@iron_helmet,iron_chestplate,iron_boots','l':'iron_block|dark_oak_shelf[facing={i}]@golden_helmet,chainmail_helmet,diamond_helmet','a':'grindstone[face=floor,facing={f}]'})
for u in (3,6,11,14):Q.p(u,2,2,'chest[facing={i}]');Q.p(u,3,2,'light_gray_concrete')
# --- hydroponics / water and oxygen
R,Q=pair('D',68,84,'수경 재배실','수처리·산소실')
R.floor('polished_andesite');R.ceil(5,base='white_concrete',rib='light_gray_concrete',lamp='ochre_froglight',du=4,dv=2,ou=1,ov=1)
G1={'m':'moss_block|flowering_azalea','n':'moss_block|fern','o':'moss_block|azalea','r':'moss_block|red_tulip','s':'moss_block|cornflower','w':'melon','k':'pumpkin','h':'moss_block|short_grass','c':'composter[level=8]','W':'water_cauldron[level=3]','B':'barrel[facing=up]'}
R.plan('''
cW...........WcB.
.................
mn..rs.....wk..om
no..sr.....kw..nh
hm..rs.....wk..mo
nn..sr.....kw..on
mo..rs.....wk..mn''',G1)
Q.floor('light_gray_concrete');Q.ceil()
def tank(R,u,v,w,d,h,fill='water',top='polished_andesite'):
    for a in range(w):
        for c in range(d):
            e=(a in(0,w-1))+(c in(0,d-1))
            for k in range(1,h+1):
                R.p(u+a,v+c,k,top if k in(1,h) else 'polished_andesite' if e==2 else 'light_blue_stained_glass' if e else fill(k,a,c) if callable(fill) else fill)
tank(Q,0,2,5,5,5);tank(Q,12,2,5,5,5)
Q.plan('''
PQP...........QPQ
.................
.................
.................
......O...O......
......OIIIO......
......OIIIO......''',{'P':'waxed_copper_block|waxed_copper_bulb[lit=true]|waxed_copper_block','Q':'waxed_copper_grate|observer[facing={o}]|waxed_copper_grate','O':'waxed_cut_copper|waxed_copper_grate|waxed_cut_copper|waxed_copper_grate','I':'smooth_quartz|light_blue_stained_glass|light_blue_stained_glass|smooth_quartz'})
Q.text(8,4.3,1.9,'i',.8,[('산소 농도 21%','#8dff9a'),('물 {water} t','#9fe8ff')],kind='life',bg=-1610612736)
# --- pod lift lobby (+z) and stairs down to the pod with the suit lockers (-z)
f=D
R=Room('D','화물창 리프트',86,96,1,h=7,mark=(92,5));pad(L2,D);shaft(L2,D,7)
door('z',D,92,3,w=5,h=4,kind='cargo');sign(95,D+4,2,'west',['화물창','리프트'],hang=True)
for x in range(86,97):
    for y in range(D+1,Bk-1):
        for z in range(8,13):cell(x,y,z,'black_concrete' if z==8 and 91<=x<=93 and y<D+5 else 'white_concrete',over=True)
        if x in(86,87,88,96):
            for z in range(4,8):cell(x,y,z,'sea_lantern' if x in(88,96) and z==5 and y in(D+2,D+4) else 'light_gray_concrete' if y>D+1 else 'polished_blackstone',over=True)
R=Room('D','적재 관제실',97,103,1,h=5);door('z',D,100,3);sign(102,D+4,2,'west',['적재','관제실'],hang=True)
R.floor('gray_concrete');R.ceil(du=3,dv=3,ou=1,ov=1)
R.plan('''
.......
.......
.......
.v...v.
.uu.uu.
CC...CC
CC...CC''',{'C':'barrel[facing=up]|chest[facing={i}]'})
R.text(3,4.6,2.2,'i',.8,[('적재 현황','#ffd37f'),('1F 화물창 68%','#ffffff'),('격납고 41%','#ffffff')],bg=-1610612736)
R=Room('D','우주복 보관실',86,103,-1,h=5,mark=(101,-6));straight(G,D,90,-7,-5)
door('z',D,101,-3);sign(103,D+4,-2,'west',['우주복','보관실'],hang=True)
R.floor(lambda u,v:'white_concrete' if (u+v)%2 else 'light_gray_concrete')
for x in range(90,99):                      # the flight cuts the floor again after paving
    for z in (-7,-6,-5):
        if x<98 and x>92:box(x,x,D-1,D,z,z,'air')
straight(G,D,90,-7,-5)
R.ceil()
for x in range(92,98):rail(x,D+1,-8,'south',over=True);rail(x,D+1,-4,'north',over=True)
for z in (-7,-6,-5):rail(91,D+1,z,'east',over=True)
SU='white_concrete|dark_oak_shelf[facing={i}]@'
R.plan('''
..................
..................
..................
..................
..................
..................
..................
SsSsS.WWWWWW.SsSsS''',{'S':'light_gray_concrete|warped_shelf[facing={i}]@glass,leather_chestplate,leather_boots|smooth_quartz_slab[type=bottom]','s':'light_gray_concrete|warped_shelf[facing={i}]@glass,elytra,leather_leggings|smooth_quartz_slab[type=bottom]','W':'smooth_quartz_slab[type=bottom]'})
R.plan('BB.',{'B':'smooth_quartz_slab[type=bottom]'},u0=0,v0=1)
# --- hall alcove on this deck: emergency lockers
R=Room('D',None,116,119,-1,h=7)
R.plan('''
....
....
....
....
....
EeEe
EeEe''',{'E':'red_concrete|dark_oak_shelf[facing={i}]@water_bucket,shears,torch|red_concrete','e':'red_concrete|dark_oak_shelf[facing={i}]@golden_apple,bread,shield|red_concrete'})
# --- lab / fabrication
R,Q=pair('D',121,133,'연구실','3D 프린트 공방')
R.floor(lambda u,v:'smooth_quartz' if (u//2+v//2)%2 else 'white_concrete');R.ceil(du=4,dv=3,ou=1,ov=1)
def tube(R,u,v,core,h=4):
    R.p(u,v,1,'polished_deepslate')
    for k in range(2,h+1):R.p(u,v,k,core if k<h else 'light_blue_stained_glass')
    R.p(u,v,h+1,'polished_deepslate')
R.plan('''
bEb.......ebc
.............
.............
.TWT.....TWT.
.TTT.....TTT.
.............
.............
O.O.O...O.O.O
O.O.O...O.O.O''',{'b':'smooth_quartz|brewing_stand[has_bottle_0=true,has_bottle_1=true,has_bottle_2=true]@potion,potion,potion','E':'smooth_quartz|warped_shelf[facing={o}]@potion,glass_bottle,dragon_breath','e':'smooth_quartz|warped_shelf[facing={o}]@honey_bottle,experience_bottle,potion','c':'water_cauldron[level=3]','T':'smooth_quartz','W':'smooth_quartz|amethyst_cluster[facing=up]','O':'polished_deepslate|glass|glass|glass|polished_deepslate'})
for i,(u,co) in enumerate(((0,'verdant_froglight'),(2,'pearlescent_froglight'),(4,'verdant_froglight'),(8,'pearlescent_froglight'),(10,'verdant_froglight'),(12,'pearlescent_froglight'))):
    for k in (2,3,4):R.p(u,8,k,co if k==3 else 'light_blue_stained_glass',over=True)
R.text(6,8.4,2.4,'i',.8,[('시료 분석','#7fe8ff'),('진행 {lab}%','#ffffff')],kind='lab',bg=-1610612736)
Q.floor('gray_concrete');Q.ceil(du=4,dv=3,ou=1,ov=1)
Q.plan('''
CcC.......KkK
.............
.............
FGGGF...FGGGF
G...G...G...G
G...G...G...G
FGGGF...FGGGF
.............
BbB..BBb..bBB''',{'C':'smithing_table','c':'crafting_table','K':'loom[facing={o}]','k':'cartography_table','F':'yellow_concrete|iron_chain[axis=y]|iron_chain[axis=y]|yellow_concrete','G':'black_concrete|||yellow_concrete'})
for u0 in (0,8):                            # what is being printed
    for u in (1,2,3):
        for v in (4,5):Q.p(u0+u,v,1,'iron_block' if u!=2 else 'waxed_copper_block')
    Q.p(u0+2,4,2,'heavy_core' if u0 else 'waxed_copper_golem_statue[facing={i},copper_golem_pose=star]');Q.p(u0+2,4,4,'waxed_lightning_rod[facing=down]');Q.p(u0+1,4,4,'yellow_concrete');Q.p(u0+3,4,4,'yellow_concrete');Q.p(u0+2,5,4,'yellow_concrete')
# --- hangar: two shuttles, open across the ship
def shuttle(x,z,s,col):
    """9 long, 5 wide landing craft, nose to the bow; z = centre line"""
    y=D+2
    for a in range(9):
        w=1 if a in(0,) else 2 if a<8 else 1
        for c in range(-w,w+1):
            cell(x+a,y,z+c,'white_concrete' if abs(c)<2 else f'{col}_concrete')
            if 1<=a<=7 and abs(c)<=1:cell(x+a,y+1,z+c,'cyan_stained_glass' if a in(1,2) else 'white_concrete' if a<7 else 'light_gray_concrete')
            if 2<=a<=6 and abs(c)<=1:cell(x+a,y+2,z+c,'cyan_stained_glass' if a==2 else 'smooth_quartz_slab[type=bottom]')
    for c in (-1,1):cell(x+8,y,z+c,'waxed_copper_bulb[lit=true]');cell(x+8,y+1,z+c,'polished_blackstone')
    cell(x+7,y+2,z,f'{col}_concrete');cell(x+7,y+3,z,f'{col}_concrete');cell(x+8,y+3,z,f'{col}_concrete')
    for a,c in ((1,-1),(1,1),(6,-2),(6,2)):cell(x+a,D+1,z+c,'polished_deepslate_wall[up=true]')
    cell(x,y,z,'iron_block')
R=Room('D','셔틀 격납고',135,153,z0=-13,h=7,mark=(144,0))
R.floor(lambda u,v:'gray_concrete' if abs(v-13)>2 else 'white_concrete' if abs(v-13)<2 else 'light_gray_concrete')
for s in (1,-1):
    z=8*s
    for x in range(138,150):
        for q in range(-4,5):
            if q in(-4,4) or x in(138,149):cell(x,D,z+q,'yellow_concrete' if (x+q)%2 else 'black_concrete',over=True)
    shuttle(139,z,s,'orange' if s>0 else 'cyan')
    for q in (-1,0,1):cell(144,D,z+q,'white_concrete',over=True)
for x in (135,136,151,152,153):
    for s in (1,-1):
        for z in (10,11,12):cell(x,D+1,z*s,'barrel[facing=up]' if (x+z)%3 else 'orange_concrete');
        if x!=152:cell(x,D+2,11*s,'barrel[facing=up]')
for x in range(136,153,4):
    for z in range(-12,13):cell(x,Bk-2,z,'polished_andesite')
    for s in (1,-1):cell(x+2,Bk-2,4*s,'sea_lantern') if x<152 else None
for s in (1,-1):
    for x in (151,152,153):cell(x,D+1,5*s,'crafting_table' if x==152 else 'smithing_table');
    text(144,D+5.2,3.6*s,'north' if s>0 else 'south',1.0,[(f'셔틀 {"A" if s>0 else "B"}  ·  출격 준비 완료','#ffd37f')],bg=-1610612736)
# --- power / recycling, then coolant pumps / fuel
parts('D',170)
R,Q=pair('D',155,169,'전력 분배실','재활용 처리실')
R.floor(lambda u,v:'gray_concrete');R.ceil()
R.plan('''
SSSS.......SSSS
...............
...............
...............
...............
BPBPB.PBP.BPBPB''',{'S':'black_concrete|observer[facing={o}]|waxed_copper_bulb[lit=true]|black_concrete','B':'waxed_copper_block|redstone_block|waxed_copper_block|waxed_copper_grate','P':'polished_blackstone|waxed_copper_bulb[lit=true]|waxed_copper_bulb[lit=true]|polished_blackstone'})
R.text(7,4.45,2.2,'i',.8,[('배터리 {bat}%','#8dff9a'),('부하 정상','#ffffff')],kind='power',bg=-1610612736)
Q.floor('smooth_stone');Q.ceil()
Q.plan('''
CCCC.......BBBB
...............
...............
.HHHHHHHHHHHHH.
...............
FcFcFc.c.FcFcFc''',{'C':'composter[level=4]','B':'barrel[facing=up]|barrel[facing=up]','H':'polished_deepslate_slab[type=top]','F':'polished_blackstone|blast_furnace[facing={i},lit=true]|polished_blackstone','c':'hopper[facing=down]'})
for u in (2,5,9,12):Q.p(u,3,2,['raw_iron_block','moss_block','waxed_copper_block','glass'][(u//3)%4])
R,Q=pair('D',171,186,'냉각 펌프실','연료 저장고')
R.floor('light_gray_concrete');R.ceil()
R.plan('''
O.O.........O.O.
................
................
................
KKK.KKK..KKK.KKK
KKK.KKK..KKK.KKK''',{'O':'waxed_copper_block|waxed_copper_grate|waxed_copper_block','K':'polished_andesite|light_blue_stained_glass|packed_ice|polished_andesite'})
R.text(7.5,5.4,2.4,'i',.8,[('냉각수 4.2°C','#9fe8ff'),('유량 {flow} L/s','#ffffff')],kind='cool',bg=-1610612736)
Q.floor(lambda u,v:'yellow_concrete' if v==2 else 'gray_concrete');Q.ceil()
Q.plan('''
O.O.........O.O.
................
................
................
FFF.FFF..FFF.FFF
FFF.FFF..FFF.FFF''',{'O':'red_concrete|dark_oak_shelf[facing={o}]@water_bucket,bucket,fire_charge|red_concrete','F':'polished_blackstone|orange_concrete|orange_stained_glass|polished_blackstone'})
# --- stern: auxiliary engine room, narrows with the hull
R=Room('D','보조 기관실',188,206,z0=-10,h=7,mark=(190,0))
R.floor(lambda u,v:'polished_deepslate' if (u+v)%2 else 'gray_concrete')
for x in range(194,205):                    # drive block on the axis
    for y in range(D+1,D+6):
        for z in range(-2,3):
            r=max(abs(z),abs(y-(D+3)))
            if r==2 and abs(z)==2 and abs(y-(D+3))==2:continue
            cell(x,y,z,'waxed_copper_bulb[lit=true]' if r==2 and x%3==0 and (z==0 or y==D+3) else 'waxed_copper_block' if x%3==0 else 'polished_blackstone' if r==2 else 'sea_lantern')
for s in (1,-1):
    for x in range(189,201,2):
        for y,t in((1,'polished_blackstone'),(2,'blast_furnace[facing=%s,lit=true]'%('north' if s>0 else 'south')),(3,'waxed_copper_grate')):cell(x,D+y,(9 if x<200 else 8)*s,t)
        cell(x+1,D+1,(9 if x<199 else 8)*s,'polished_andesite');cell(x+1,D+2,(9 if x<199 else 8)*s,'iron_bars[east=true,west=true]')
for z in (-3,-2,2,3):cell(192,D+1,z,'polished_blackstone_stairs[facing=east,half=top]');cell(192,D+2,z,'light_blue_stained_glass_pane[north=true,south=true]')
text(193.4,D+4.6,0,'west',1.0,[('보조 추진기','#ffd37f'),('출력 {aux}%','#ffffff')],kind='aux',bg=-1610612736)
print('low decks done',len(ROOMS),'rooms',len(DOORS),'doors')

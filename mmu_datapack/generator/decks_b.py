"""3F main deck: atrium garden, library, aquarium, museum, dining, kitchen, medbay, gym and pool, crew, pods, security, reactor."""
from decks_low import *
f=Bk
corridor('B',84,103);corridor('B',121,152);corridor('B',154,185)
bulkhead('B',83);bulkhead('B',153);bulkhead('B',186,kind='blast');parts('B',138);parts('B',169)
wallz(f,HX0,HX1,-10,NEXT['B']-2)
# =============================================================== atrium, two storeys high under the bow canopy
hole=I&(X>=32)&(X<=72)&(AZ<=6)
A[hole&((Y==Ak)|(Y==Ak-1))]=0
A[I&(Y==Ak-1)&(X<=82)&(A==b('smooth_quartz'))]=b('smooth_quartz')
for x in range(22,83):
    for z in range(-20,21):
        a=abs(z);d=((x-52)**2+z*z)**.5
        t='white_concrete' if a<=1 else 'light_gray_concrete' if a==2 else ('sea_lantern' if x%8==4 else 'gray_concrete') if a==3 else 'dark_oak_planks'
        if d<6.6:t='gray_concrete' if d>5.6 else 'white_concrete' if d>3.4 else 'smooth_quartz'
        cell(x,f,z,t,over=True)
for x in range(49,56):                      # fountain; the planet hologram floats above it
    for z in range(-3,4):
        d=((x-52)**2+z*z)**.5
        if d<=3.2:cell(x,f+1,z,'smooth_quartz' if d>2.3 else 'sea_lantern' if d<.5 else 'water')
cell(52,f+2,0,'smooth_quartz');cell(52,f+3,0,'waxed_copper_bulb[lit=true]')
def planter(x0,x1,z0,z1,f,seed,top=('fern','flowering_azalea','azalea','short_grass','pink_tulip','cornflower','allium','oxeye_daisy'),edge='smooth_quartz'):
    rng=np.random.default_rng(seed)
    for x in range(x0,x1+1):
        for z in range(min(z0,z1),max(z0,z1)+1):
            e=x in(x0,x1) or z in(z0,z1)
            if cell(x,f+1,z,edge if e else 'moss_block') and not e:cell(x,f+2,z,top[int(rng.integers(len(top)))])
def tree_at(x,z,f,h,log,leaf,r=2):
    for k in range(h):cell(x,f+1+k,z,log+'[axis=y]',over=True)
    for a in range(-r-1,r+2):
        for c in range(-r-1,r+2):
            for k in range(-2,r+2):
                if (a*a+c*c+(k*1.4)**2)**.5<=r+.35:cell(x+a,f+h+k,z+c,f'{leaf}[persistent=true,distance=1]')
def bench(x0,n,z,f,look,mat='dark_prismarine'):
    """n seats in a row; look = side the sitter faces"""
    for k in range(n):cell(x0+k,f+1,z,f'{mat}_stairs[facing={OP[look]},half=bottom]')
HEDGE='azalea_leaves[persistent=true,distance=1]'
def garden(s):                              # planted strips |z| 5..9 with seats let into them
    inn='north' if s>0 else 'south';rng=np.random.default_rng(7 if s>0 else 8)
    flow=('fern','flowering_azalea','azalea','short_grass','pink_tulip','cornflower','allium','oxeye_daisy','red_tulip','lily_of_the_valley','fern','short_grass')
    for x in range(28,64):
        seat=x in range(34,38) or x in range(48,57)
        for q in range(5,10):
            z=q*s
            if seat:
                if x in range(48,57):       # the ring round the fountain
                    if q==7 and x in(49,50,51,53,54,55):cell(x,f+1,z,f'dark_prismarine_stairs[facing={OP[inn]},half=bottom]')
                    elif q==7 and x==52:cell(x,f+1,z,'chiseled_quartz_block');cell(x,f+2,z,'white_candle[candles=4,lit=true]')
                    elif q>=8 or (q==7 and x in(48,56)):cell(x,f+1,z,'smooth_quartz' if q==7 else 'moss_block');cell(x,f+2,z,HEDGE if q>=8 else 'sea_lantern')
                elif q==7:cell(x,f+1,z,f'dark_prismarine_stairs[facing={OP[inn]},half=bottom]')
                elif q>=8:cell(x,f+1,z,'moss_block');cell(x,f+2,z,HEDGE)
                continue
            edge=q==5 or x in(28,63) or x+1 in(34,48) or x-1 in(37,56)
            if edge and q<=7 or x in(28,63):cell(x,f+1,z,'sea_lantern' if q==5 and x%5==0 else 'smooth_quartz')
            else:
                cell(x,f+1,z,'moss_block')
                if not edge:cell(x,f+2,z,flow[int(rng.integers(len(flow)))])
    for x,h,lg_,lf in ((31,4,'cherry_log','cherry_leaves'),(45,4,'birch_log','birch_leaves'),(59,4,'cherry_log','cherry_leaves')):tree_at(x,8*s,f,h,lg_,lf)
    for x in (41,):                         # one big tree per side grows through the opening to the balcony
        for k in range(1,14):cell(x,f+k,6*s,'oak_log[axis=y]',over=True)
        for a in range(-4,5):
            for c in range(-4,5):
                for k in range(-2,4):
                    if (a*a+c*c+(k*1.6)**2)**.5<=3.4:cell(x+a,f+14+k,6*s+c,'azalea_leaves[persistent=true,distance=1]' if (a+c+k)%3 else 'flowering_azalea_leaves[persistent=true,distance=1]')
for s in (1,-1):garden(s)
for z in (-6,-5,-2,-1,1,2,5,6):cell(24,f+1,z,'dark_prismarine_stairs[facing=east,half=bottom]')          # front row under the canopy
for z in (-4,4):cell(24,f+1,z,'chiseled_quartz_block');cell(24,f+2,z,'potted_flowering_azalea_bush')
ROOMS.append(('B','캐노피 정원',44,f+1,0))
def flight(f0,f1,x0,z0,z1):
    """straight open flight climbing to the stern, cut through the deck above"""
    n=f1-f0;lo,hi=min(z0,z1),max(z0,z1)
    for i in range(n):
        for z in range(lo,hi+1):
            box(x0+i,x0+i,f0+1+i,min(f0+6+i,f1+5),z,z,'air')
            cell(x0+i,f0+1+i,z,'quartz_stairs[facing=east,half=bottom]',over=True)
            if i:cell(x0+i,f0+i,z,'quartz_stairs[facing=west,half=top]',over=True)
        if i<n-1:rail(x0+i,f0+2+i,lo,'north');rail(x0+i,f0+2+i,hi,'south')
GX=68                                       # grand stairs to the balcony, both sides
for s in (1,-1):
    flight(Bk,Ak,GX,7*s,9*s)
    for x in range(GX+4,GX+9):              # planted corner under the flight
        for z in (7,8,9):
            if x>=GX+3:cell(x,f+1,z*s,'smooth_quartz' if z==7 or x==GX+8 else 'moss_block');cell(x,f+2,z*s,'fern' if z>7 and x<GX+8 else 'air')
    for x in range(77,82):                  # luggage and information desks
        cell(x,f+1,9*s,'smooth_quartz');cell(x,f+2,9*s,'light_blue_stained_glass_pane[east=true,west=true]' if x!=79 else 'air')
    cell(79,f+1,11*s,'dark_prismarine_stairs[facing=%s,half=bottom]'%('south' if s>0 else 'north'))
    for x in (76,77,80,81):cell(x,f+1,12*s,'barrel[facing=up]' if s<0 else 'bookshelf');cell(x,f+2,12*s,'barrel[facing=up]' if s<0 else 'potted_fern')
    text(79,f+2.6,8.45*s,'north' if s>0 else 'south',.8,[('안내 데스크' if s>0 else '수하물 보관','#7fe8ff')],bg=-1610612736)
# =============================================================== library / aquarium
R,Q=pair('B',84,103,'도서관','수족관',h=6)
R.floor(lambda u,v:'dark_oak_planks' if not(6<=u<=13 and 2<=v<=7) else 'cyan_wool' if u in(6,13) or v in(2,7) else 'light_blue_wool');R.ceil(6,base='white_concrete',rib='dark_oak_planks',lamp='sea_lantern',du=5,dv=4,ou=2,ov=2)
BK='bookshelf|chiseled_bookshelf[facing={X},slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=true,slot_5_occupied=true]|bookshelf|pale_oak_shelf[facing={X}]@book,enchanted_book,writable_book|dark_oak_planks'
bk=lambda d:BK.replace('{X}','{'+d+'}')
BS='bookshelf|bookshelf|chiseled_bookshelf[facing={X},slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=true,slot_3_occupied=false,slot_4_occupied=true,slot_5_occupied=true]|dark_oak_slab[type=bottom]'
R.C='dark_oak'
R.plan('''
A..................Z
A..................Z
A..zz..........aa..Z
A..zz...v..v...aa..Z
A..zz..>TLLT<..aa..Z
A..zz..>TTTT<..aa..Z
A..zz...^..^...aa..Z
A..................Z
A..................Z
A..zz..G....e..aa..Z
A..zz..........aa..Z
A..zz..zz..aa..aa..Z
...zz..zz..aa..aa..Z
.......zz..aa......Z
...................Z
........v....v......
....................''',{'A':bk('a'),'Z':bk('f'),'z':BS.replace('{X}','{a}'),'a':BS.replace('{X}','{f}'),'T':'dark_oak_slab[type=top]','L':'dark_oak_slab[type=top]|white_candle[candles=2,lit=true]','G':'polished_blackstone|lodestone','e':'lectern[facing={i},has_book=true]'})
# aquarium: a walk-through tunnel between two reef tanks
Q.floor(lambda u,v:'dark_prismarine' if v<3 else 'prismarine_bricks');Q.ceil(6,base='dark_prismarine',rib=None,lamp='sea_lantern',du=4,dv=4)
rng=np.random.default_rng(5)
CO=['tube_coral_block','brain_coral_block','bubble_coral_block','fire_coral_block','horn_coral_block']
CF=['tube_coral','brain_coral','bubble_coral','fire_coral','horn_coral']
for u in range(20):
    for v in range(3,13):
        if v>=Q.depth(u,3):continue
        last=v==12
        for h in range(1,7):
            tun=9<=u<=11
            if tun and h<=3:continue
            gl=(u in(8,12) and h<=4) or (tun and h==4) or v==3 or last
            if gl:Q.p(u,v,h,'light_blue_stained_glass' if h in(1,6) and v in(3,12) else 'glass',over=h<=6);continue
            if h==1:t='sand'
            elif h==2 and rng.random()<.28 and u not in(8,12):t=CO[int(rng.integers(5))]
            elif h==2 and rng.random()<.4 and u not in(8,12):t=('seagrass',CF[int(rng.integers(5))]+'[waterlogged=true]','sea_pickle[pickles=3,waterlogged=true]')[int(rng.integers(3))]
            else:t='water'
            Q.p(u,v,h,t,over=True)
for u in (3,4,5,6,14,15,16,17):Q.p(u,1,1,'dark_prismarine_stairs[facing={i},half=bottom]')
Q.C='dark_prismarine'
Q.plan('''
.......
^.^.^.^''',{},u0=7,v0=15)
for u in (1,18):Q.p(u,0,1,'sea_lantern');Q.p(u,0,2,'potted_warped_fungus')
FISH=[(Q.xyz(u,v,h)) for u,v,h in((3,6,4),(5,9,4),(2,8,3),(6,5,5),(15,6,4),(17,9,4),(14,10,5),(16,7,3),(4,7,5),(16,5,5))]
# =============================================================== hall wings: museum (-z), banquet wing of the dining room (+z)
door('z',f,117,-10);sign(115,f+4,-9,'south',['함선','전시관'])
M=Room('B','함선 전시관',105,119,-1,z0=11,h=6,mark=(108,-18))
M.floor(lambda u,v:'polished_deepslate' if 3<=u<=11 and 4<=v<=9 else 'gray_concrete' if (u+v)%2 else 'polished_andesite');M.ceil(6,base='black_concrete',rib='gray_concrete',lamp='sea_lantern',du=5,dv=5,ou=2,ov=2)
M.plan('''
.....K.K.......
1.............2
...............
...............
3...PPPPPPP...4
....PPPPPPP....
....PPPPPPP....
....PPPPPPP....
5...PPPPPPP...6
...............
...............
7.............8
..v..v...v..v..''',{'K':'polished_blackstone|warped_shelf[facing={o}]@golden_helmet,golden_chestplate,golden_boots|warped_shelf[facing={o}]@filled_map,recovery_compass,clock','P':'polished_blackstone','1':'chiseled_quartz_block|crying_obsidian','2':'chiseled_quartz_block|heavy_core','3':'chiseled_quartz_block|amethyst_block|amethyst_cluster[facing=up]','4':'chiseled_quartz_block|conduit','5':'chiseled_quartz_block|raw_gold_block','6':'chiseled_quartz_block|lodestone','7':'chiseled_quartz_block|magma_block','8':'chiseled_quartz_block|sculk_catalyst'})
for u in range(4,11):
    for v in (4,8):M.p(u,v,2,'light_blue_stained_glass_pane[east=true,west=true]' if 4<u<10 else pane('light_blue_stained_glass_pane','east' if u==4 else 'west','south' if v==4 else 'north'))
for v in (5,6,7):
    for u in (4,10):M.p(u,v,2,'light_blue_stained_glass_pane[north=true,south=true]')
MUSEUM=M.xyz(7,6,2)
M.text(7,8.62,1.15,'o',.55,[('MMU 우주선 1:36 모형','#ffd37f')]);M.text(7,3.38,1.15,'i',.55,[('MMU 우주선 1:36 모형','#ffd37f')])
R,Q=pair('B',121,137,'식당','의무실',h=6)
for z in range(12,24):                      # broad arch into the wing
    for y in range(f+1,f+7):cell(120,y,z,'polished_andesite' if z in(12,23) else 'sea_lantern' if y==f+6 and z in(15,20) else 'white_concrete' if y==f+6 else 'air',over=True)
N=Room('B',None,105,119,1,z0=11,h=6)
R.floor(lambda u,v:'stripped_birch_log[axis=x]' if v%4==3 else 'birch_planks');N.floor(lambda u,v:'stripped_birch_log[axis=x]' if v%4==0 else 'birch_planks')
R.ceil(6,rib='smooth_quartz',lamp='ochre_froglight',du=5,dv=5,ou=3,ov=3);N.ceil(6,rib='smooth_quartz',lamp='ochre_froglight',du=5,dv=5,ou=2,ov=3)
R.C='warped'
R.plan('''
p...............p
.................
..v.v.......v.v..
..TLT.......TLT..
..^.^.......^.^..
.................
..v.v..v.v.......
..TLT..TLT.......
..^.^..^.^.......
.................
..v.v..v.v.......
..TLT..TLT.......
..^.^..^.^.......
.................
..v.v..v.v..v.v..
..TLT..TLT..TLT..
..^.^..^.^..^.^..
.................
p.p.p.p.p.p.p.p.p''',{})
for v in range(6,13):                       # buffet in front of the kitchen hatch
    R.p(15,v,1,'smooth_quartz');R.p(15,v,2,['cake[bites=0]','smooth_quartz_slab[type=bottom]','decorated_pot','candle_cake[lit=true]','smooth_quartz_slab[type=bottom]','potted_red_mushroom','cake[bites=2]'][v-6])
N.C='warped'
N.plan('''
SsSs.......sSsS
...............
...............
..v.v.v.v.v....
.>TLTTLTTLT<...
.>TTTTTTTTT<...
..^.^.^.^.^....
...............
...............
..v.v.....v.v..
..TLT.....TLT..
..^.^.....^.^..
p.............p''',{'S':'smooth_quartz|oak_shelf[facing={o}]@bread,cooked_beef,apple|oak_shelf[facing={o}]@golden_carrot,cookie,pumpkin_pie|smooth_quartz','s':'smooth_quartz|oak_shelf[facing={o}]@honey_bottle,potion,milk_bucket|oak_shelf[facing={o}]@melon_slice,sweet_berries,baked_potato|smooth_quartz'})
# medbay
Q.floor(lambda u,v:'white_concrete' if (u+v)%2 else 'light_gray_concrete');Q.ceil(6,lamp='sea_lantern',du=4,dv=4)
for v in (3,7,11,15):
    for u0,d in((1,'f'),(15,'a')):
        if not bed(Q,u0,v,1,'white',d):continue
        u=0 if d=='f' else 16;Q.p(u,v+1,1,'smooth_quartz');Q.p(u,v+1,2,'warped_shelf[facing={%s}]@potion,golden_apple,honey_bottle'%('a' if d=='f' else 'f'))
        for k in range(3):Q.p(k if d=='f' else 16-k,v+2,1,'cyan_stained_glass_pane[east=true,west=true]');Q.p(k if d=='f' else 16-k,v+2,2,'cyan_stained_glass_pane[east=true,west=true]')
Q.C='dark_prismarine'
Q.plan('''
.................
.................
.................
.................
.......v.........
......QQQQQ......
.................
.................
.................
.......OOO.......
.......OOO.......
.......OOO.......
.................
.................
.................
.................
......H.H.H......
......h.h.h......''',{'Q':'smooth_quartz|light_blue_stained_glass_pane[east=true,west=true]','O':'smooth_quartz_slab[type=top]','H':'polished_deepslate','h':'polished_deepslate|sea_lantern|sea_lantern|polished_deepslate'})
for u in (6,8,10):                          # healing pods
    for h,t in((2,'light_blue_stained_glass'),(3,'light_blue_stained_glass'),(4,'polished_deepslate')):Q.p(u,16,h,t)
Q.p(8,10,6,'sea_lantern',over=True);Q.p(8,10,5,'waxed_lightning_rod[facing=down]')
Q.text(8,17.4,4.6,'i',.8,[('회복 포드  대기 중','#8dff9a')],bg=-1610612736)
# =============================================================== kitchen / showers and laundry
R,Q=pair('B',139,152,'주방','샤워·세탁실',h=6)
R.floor(lambda u,v:'white_concrete' if (u+v)%2 else 'light_gray_concrete');R.ceil(6,lamp='sea_lantern',du=4,dv=4)
for v in range(6,13):                       # hatch to the dining room
    for h in (2,3):cell(138,f+h,4+v,'air',over=True)
    cell(138,f+1,4+v,'smooth_quartz',over=True)
R.plan('''
RrR.........FfFf
................
................
................
.....IiIIiI.....
................
................
.....IWIIcI.....
................
................
.....IiIIiI.....
................
................
OoOoO..ZZZDZZZ..
.......Z.....Z..
.......Z.....Z..
.......Z.....Z..
.......ZZZZZZZ..''',{'R':'smooth_quartz|oak_shelf[facing={o}]@bowl,mushroom_stew,rabbit_stew|barrel[facing={o}]','r':'smooth_quartz|oak_shelf[facing={o}]@carrot,potato,beetroot|barrel[facing={o}]','F':'smoker[facing={o},lit=true]|smooth_quartz_slab[type=bottom]||smooth_quartz','f':'furnace[facing={o},lit=true]|smooth_quartz_slab[type=bottom]||smooth_quartz',
 'I':'smooth_quartz','i':'smooth_quartz|decorated_pot','W':'water_cauldron[level=3]','c':'crafting_table','O':'iron_block|smoker[facing={i},lit=true]|iron_block','o':'smooth_quartz|cauldron|smooth_quartz','Z':'light_blue_concrete|light_blue_concrete|light_blue_concrete|light_blue_concrete','D':'air'})
R.fill(8,12,14,16,0,0,'packed_ice',over=True)
for u,v,t in((8,14,'barrel[facing=up]|barrel[facing=up]'),(8,15,'barrel[facing=up]'),(8,16,'snow_block|barrel[facing=up]'),(12,14,'snow_block'),(12,15,'barrel[facing=up]|snow_block'),(12,16,'barrel[facing=up]|barrel[facing=up]')):
    for h,q in enumerate(t.split('|'),1):R.p(u,v,h,q)
R.p(10,13,3,'light_blue_concrete');R.p(10,13,4,'light_blue_concrete');R.text(10,12.4,3.1,'i',.6,[('냉동 창고','#9fe8ff')])
Q.floor(lambda u,v:'smooth_quartz' if (u+v)%2 else 'light_blue_concrete');Q.ceil(6,lamp='sea_lantern',du=4,dv=4)
Q.plan('''
WwWw......mMmMm
...............
...............
...............
GgG.......GgG..
G.G.......G.G..
...............
...............
GgG.......GgG..
G.G.......G.G..
...............
......BBBB.....
...............
GgG.......GgG..
G.G.......G.G..
...............
...............
TtT.BBBB..TtT..''',{'W':'smooth_quartz|dispenser[facing={o}]|smooth_quartz_slab[type=bottom]','w':'smooth_quartz|dispenser[facing={o}]|smooth_quartz_slab[type=bottom]','m':'water_cauldron[level=3]||light_blue_stained_glass_pane[east=true,west=true]','M':'smooth_quartz_slab[type=top]||light_blue_stained_glass_pane[east=true,west=true]',
 'G':'light_blue_stained_glass|light_blue_stained_glass|light_blue_stained_glass','g':'smooth_quartz|smooth_quartz|smooth_quartz|waxed_copper_grate','B':'smooth_quartz_slab[type=bottom]','T':'white_concrete|white_concrete|white_concrete','t':'quartz_stairs[facing={o},half=bottom]'})
for u,v in((1,5),(11,5),(1,9),(11,9),(1,14),(11,14)):Q.p(u,v,0,'waxed_copper_grate',over=True);Q.p(u,v,4,'waxed_lightning_rod[facing=down]')
# =============================================================== gym with pool / crew quarters
R,Q=pair('B',154,168,'체력 단련실','승무원 생활관',h=6)
R.floor(lambda u,v:'gray_concrete' if v<9 else 'smooth_quartz' if (u+v)%2 else 'light_blue_concrete');R.ceil(6,lamp='sea_lantern',du=4,dv=4)
R.plan('''
M.M.........dDd
b.b............
b.b............
...............
...............
WwW...KKKK..M.M
......KKKK..b.b
......KKKK..b.b
...............
...............
.PPPPPPPPPPPPP.
.P...........P.
.P...........P.
.P...........P.
.P...........P.
.P...........P.
.PPPPPPPPPPPPP.
...............
.^.^.^...^.^.^.
...............''',{'M':'polished_blackstone|light_blue_stained_glass_pane[east=true,west=true]','b':'black_concrete','W':'iron_block|heavy_core','w':'iron_block|anvil[facing={f}]','d':'polished_blackstone|warped_shelf[facing={o}]@leather_boots,leather_helmet,shield','D':'polished_blackstone|target','K':'blue_wool','P':'smooth_quartz'})
R.fill(2,12,11,15,1,1,'water');R.fill(3,11,12,14,0,0,'sea_lantern',over=True)
for u in (6,7,8):R.p(u,9,1,'quartz_stairs[facing={o},half=bottom]');R.p(u,10,1,'smooth_quartz',over=True)
for h in range(1,5):R.p(9,6,h,'iron_chain[axis=y]') if h>2 else None
R.p(9,6,2,'red_wool',over=True);R.p(9,6,5,'iron_chain[axis=y]')
# crew cabins either side of an inner lane u 6..8
Q.floor(lambda u,v:'light_gray_concrete' if 6<=u<=8 else 'spruce_planks');Q.ceil(6,rib=None,lamp='sea_lantern',du=15,dv=4,ou=7,ov=2)
CB=['cyan','orange','lime','light_blue','magenta','yellow','red','blue']
for i in range(4):
    v0=5*i
    for j,(ua,ub,wall_,d) in enumerate(((0,4,5,'f'),(10,14,9,'a'))):
        far=ua if d=='f' else ub;near=ub if d=='f' else ua;stp=1 if d=='f' else -1;col=CB[2*i+j]
        for v in range(v0,v0+5):
            for h in range(1,7):Q.p(wall_,v,h,'white_concrete' if h>1 else 'gray_concrete')
        for u in range(ua,ub+1):
            for h in range(1,7):Q.p(u,v0+4,h,'white_concrete' if h>1 else 'gray_concrete')
        for v in (v0+1,v0+2):
            for h in (1,2,3):Q.p(wall_,v,h,'air',over=True)
        Q.p(wall_,v0+1,4,f'{col}_concrete',over=True);Q.p(wall_,v0+2,4,f'{col}_concrete',over=True)
        bed(Q,far+stp,v0+3,1,col,d);Q.p(far,v0+3,3,'spruce_slab[type=bottom]');Q.p(far+stp,v0+3,3,'spruce_slab[type=bottom]')
        Q.p(far,v0,1,'spruce_planks');Q.p(far,v0,2,'light_blue_stained_glass_pane[north=true,south=true]');Q.p(far+stp,v0,1,'spruce_slab[type=top]')
        Q.p(far+stp,v0+1,1,'spruce_stairs[facing={o},half=bottom]')
        Q.p(near,v0+3,1,'barrel[facing=up]');Q.p(near,v0+3,2,'potted_fern' if i%2 else 'white_candle[candles=2,lit=true]')
        Q.p(far,v0+1,2,'spruce_shelf[facing={%s}]@book,clock,compass'%('a' if d=='f' else 'f'));Q.p(ua+2,v0+2,6,'sea_lantern')
# =============================================================== escape pods / security and brig
R,Q=pair('B',170,185,'탈출 포드실','보안·구금실',h=6)
R.floor(lambda u,v:'yellow_concrete' if v==11 and u%2 else 'black_concrete' if v==11 else 'polished_andesite');R.ceil(6,base='white_concrete',rib='orange_concrete',lamp='sea_lantern',du=4,dv=4)
R.plan('''
Ss............sS
................
................
..<<>>....<<>>..
..<<>>....<<>>..
..<<>>....<<>>..
................
................
Bb............bB''',{'S':'orange_concrete|dark_oak_shelf[facing={o}]@iron_helmet,elytra,water_bucket|orange_concrete','s':'orange_concrete|dark_oak_shelf[facing={o}]@golden_apple,bread,firework_rocket|orange_concrete','B':'barrel[facing=up]|barrel[facing=up]','b':'orange_concrete'})
for i,u in enumerate((0,4,8,12)):           # pods along the hull, 4 wide, 2 seats each
    for v in range(12,18):
        for a in range(4):
            for h in range(1,6):
                e=(a in(0,3))+(v in(12,17))+(h in(1,5))
                if not e:continue
                front=v==12 and a in(1,2) and 1<=h<=3
                R.p(u+a,v,h,'air' if front else 'orange_concrete' if v==12 and h==4 and a in(1,2) else 'light_gray_concrete' if h==1 else 'light_blue_stained_glass' if v==17 and h in(3,4) and a in(1,2) else 'white_concrete')
    for a in (1,2):R.p(u+a,12,0,'sea_lantern',over=True);R.p(u+a,16,2,'smooth_quartz_stairs[facing={o},half=bottom]')
    R.p(u+1,17,2,'waxed_copper_bulb[lit=true]',over=True);R.p(u+2,17,2,'waxed_copper_bulb[lit=true]',over=True)
    R.text(u+1.5,11.42,4.12,'i',.6,[(f'탈출 포드 {i+1}','#ffffff')])
Q.floor(lambda u,v:'polished_deepslate' if (u+v)%2 else 'gray_concrete');Q.ceil(6,base='gray_concrete',rib='black_concrete',lamp='sea_lantern',du=4,dv=4)
Q.plan('''
LlL.........lLlL
................
................
...vvv....vvv...
...uuu....uuu...
................
................
................''',{'L':'iron_block|dark_oak_shelf[facing={o}]@iron_sword,bow,shield|iron_block','l':'iron_block|dark_oak_shelf[facing={o}]@crossbow,spyglass,iron_helmet|iron_block'})
for i,u in enumerate((0,4,8,12)):
    for v in range(9,19):
        for h in range(1,7):
            if v>=10 and u:Q.p(u,v,h,'polished_deepslate')
    for a in range(0 if not u else 1,4):
        for h in range(1,7):Q.p(u+a,10,h,'air' if a==2 and h<=2 else ('iron_bars[east=true,west=true]' if h<=4 else 'polished_deepslate'),over=True)
    bed(Q,u+1 if u else 0,15,1,'gray','o');Q.p(u+3,17,1,'cauldron');Q.p(u+3,14,1,'polished_deepslate_slab[type=top]')
Q.text(7.5,.45,3.2,'o',.8,[('감시 카메라 정상','#8dff9a'),('구금 인원 0','#ffffff')],bg=-1610612736)
# =============================================================== reactor hall, two storeys
A[I&(X>=187)&(Y>f)]=0
for x in range(187,233):
    for z in range(-26,27):
        d=((x-204)**2+z*z)**.5
        t='polished_deepslate' if (x+z)%2 else 'gray_concrete'
        if abs(z)<=2:t='light_gray_concrete'
        if abs(z)==3:t='sea_lantern' if x%6==3 else 'yellow_concrete' if x%2 else 'black_concrete'
        if 6.4<d<7.4:t='yellow_concrete' if (x+z)%2 else 'black_concrete'
        elif d<=6.4:t='polished_blackstone'
        cell(x,f,z,t,over=True)
for x in range(187,233):                    # gallery on the passenger deck
    for z in range(-26,27):
        if I[x,Ak,z+C] and (abs(z)>=13 or x<=191):A[x,Ak,z+C]=b('sea_lantern' if (x%8==4 and abs(z)==14) or (x==189 and z%6==0) else 'polished_andesite');
        elif I[x,Ak,z+C]:A[x,Ak,z+C]=0
        if I[x,Ak-1,z+C]:A[x,Ak-1,z+C]=0
for z in range(-12,13):cell(191,Ak+1,z,'iron_bars[north=true,south=true]')
for x in range(192,232):
    for s in (1,-1):
        if I[x,Ak,C+s*13]:cell(x,Ak+1,13*s,'iron_bars[east=true,west=true]')
for y in range(f+1,HO+13):                  # core, runs up into the tower base
    for x in range(198,211):
        for z in range(-6,7):
            r=((x-204)**2+z*z)**.5
            if r<2.3:cell(x,y,z,'sea_lantern' if y%3 else 'light_blue_stained_glass')
            elif 3.4<=r<4.5:cell(x,y,z,'light_blue_stained_glass' if y%6 not in(0,1) else 'polished_blackstone')
            elif 4.5<=r<5.6 and (y%6==0 or y<f+3):cell(x,y,z,'waxed_copper_block' if y%6==0 else 'polished_blackstone')
for s in (1,-1):
    for x in range(212,230):                # twin conduits to the main engine
        k=x%6
        cell(x,f+4,5*s,'waxed_copper_block' if k==0 else 'light_blue_stained_glass');cell(x,f+5,5*s,'waxed_copper_block' if k==0 else 'sea_lantern' if k==3 else 'waxed_cut_copper')
        if k==0:
            for y in (1,2,3):cell(x,f+y,5*s,'polished_blackstone')
    for x0 in (194,200,206,212):            # generators under the gallery
        for x in range(x0,x0+5):
            for q in range(13,17):
                for y in range(1,5):
                    e=x in(x0,x0+4);t='polished_blackstone' if y in(1,4) else 'waxed_copper_block' if e else 'waxed_copper_bulb[lit=true]' if (x==x0+2 and y==2 and q==13) else 'blast_furnace[facing=%s,lit=true]'%('north' if s>0 else 'south') if q==13 and y==2 else 'waxed_copper_grate' if q==13 else 'iron_block'
                    cell(x,f+y,q*s,t)
    for x,q in ((192,20),(216,10),(222,9)): # coolant towers
        for y in range(1,8 if x==192 else 16):
            for a in range(-2,3):
                for c in range(-2,3):
                    if a*a+c*c<=5:
                        r=a*a+c*c;t='polished_deepslate' if y%5==1 else 'packed_ice' if r<4 else 'light_blue_stained_glass'
                        cell(x+a,f+y,q*s+c,t)
    for x in range(188,192):cell(x,f+1,18*s,'barrel[facing=up]');
for z in (-8,-7,-6,-5,5,6,7,8):             # control desk facing the core
    cell(193,f+1,z,'polished_blackstone_stairs[facing=west,half=top]');cell(193,f+2,z,'light_blue_stained_glass_pane[north=true,south=true]')
for z in (-7,-5,5,7):cell(191,f+1,z,'dark_prismarine_stairs[facing=west,half=bottom]')
for s in (1,-1):text(197.3,f+4.2,5.2*s,'west',1.0,[('주 반응로','#7fe8ff'),('출력 {rx}%','#ffffff'),('노심 {temp} K','#ffd37f')],kind='reactor',bg=-1610612736)
ROOMS+=[('B','반응로실',194,f+1,0),('A','반응로 관제 통로',189,Ak+1,0)]
print('main deck done',len(ROOMS),'rooms',len(DOORS),'doors')

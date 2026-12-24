"""Second pass over the big rooms: whatever was still an open floor without a purpose gets one.  Never overwrites furniture."""
from decks_h import *
import math
Y1={k:v+1 for k,v in FL.items()}
def put(cells,over=False):
    for x,y,z,t in cells:cell(x,y,z,t,over=over)
def st(look,mat='dark_prismarine',half='bottom'):return f'{mat}_stairs[facing={OP[look]},half={half}]'
CONSOLE=lambda d:f'polished_blackstone_stairs[facing={d},half=top]'
# ---------------------------------------------------------------- 5F: garden island between the window lounges
y=Y1['H']
for x in range(140,149):
    for z in (-1,0,1):
        end=x in(140,148)
        if end and z:cell(x,y,z,'sea_lantern');continue
        if z or end:cell(x,y,z,'smooth_quartz')
        else:
            cell(x,y,z,'moss_block')
            if x!=144:cell(x,y+1,z,['pink_tulip','flowering_azalea','pink_petals[flower_amount=4]','lily_of_the_valley'][x%4])
tree_at(144,0,y-1,4,'cherry_log','cherry_leaves')
for s in (1,-1):
    for x in (141,142,143,145,146,147):cell(x,y,2*s,st('south' if s>0 else 'north','quartz'))
    cell(144,y,2*s,'smooth_quartz_slab[type=top]');cell(144,y+1,2*s,'white_candle[candles=2,lit=true]')
for x in (125,131):                         # luggage racks between the travel seats and the aisle
    for s in (1,-1):cell(x+1,y,3*s,'chiseled_quartz_block');cell(x+1,y+1,3*s,'potted_fern')
# ---------------------------------------------------------------- 2F hangar: engine on a stand, fuel cart, boarding steps, pallets
y=Y1['D']
for z in (4,5):
    for x,t in((136,'waxed_copper_grate'),(137,'waxed_copper_block'),(138,'waxed_copper_bulb[lit=true]')):cell(x,y+1,z,t);cell(x,y,z,'polished_deepslate_wall[up=true]' if x!=137 else 'air')
for x in (136,137):
    for z in (-5,-4):cell(x,y,z,'orange_concrete');cell(x,y+1,z,'waxed_copper_block' if z==-4 else 'orange_concrete')
cell(138,y,-4,'polished_blackstone');cell(138,y,-5,'polished_blackstone');cell(138,y+1,-4,'iron_bars[north=true,south=true]');cell(138,y+1,-5,'iron_bars[north=true,south=true]')
for s in (1,-1):
    for x in (141,142):cell(x,y,5*s,f'smooth_quartz_stairs[facing={"south" if s>0 else "north"},half=bottom]')
    crates(147,y,4 if s>0 else -5,70+s,3,2,2)
# ---------------------------------------------------------------- 1F cargo hold: pallet stack and forklift in the middle lane
y=Y1['G']
crates(39,y,-1,31,3,3,2)
for z in (-1,0,1):
    cell(55,y,z,'yellow_concrete');cell(55,y+1,z,'yellow_concrete' if z else 'black_concrete')
    cell(54,y,z,'black_concrete' if z else 'yellow_concrete');cell(53,y,z,'black_concrete' if z else 'yellow_concrete')
    for k in range(4):cell(52,y+k,z,pane('iron_bars',*(['north','south'] if not z else ['north'] if z>0 else ['south'])))
    for x in (53,54):cell(x,y+3,z,'polished_andesite_slab[type=bottom]')
    for x in (50,51):cell(x,y,z,'iron_trapdoor[facing=west,half=top,open=false]');cell(x,y+1,z,'barrel[facing=up]' if (x+z)%2 else 'spruce_planks')
cell(54,y+1,0,st('west','polished_blackstone'))
for x in (53,54):
    for z in (-1,1):cell(x,y+1,z,'iron_bars[]'.replace('[]','')) if x==53 else None
for z in (-1,1):cell(53,y+2,z,'iron_bars')
# rover garage: a small scout buggy next to the big rover
for x in (76,77,78,79):
    for z in (-1,0,1):cell(x,y,z,'black_concrete' if z and x in(76,79) else 'cyan_concrete' if x in(77,78) else 'light_gray_concrete')
cell(76,y+1,0,'light_blue_stained_glass_pane[north=true,south=true]');cell(76,y+1,-1,'light_blue_stained_glass_pane[south=true]');cell(76,y+1,1,'light_blue_stained_glass_pane[north=true]')
cell(77,y+1,-1,st('west','polished_blackstone'));cell(77,y+1,1,st('west','polished_blackstone'))
for z in (-1,1):cell(78,y+1,z,'iron_bars');cell(78,y+2,z,'polished_andesite_slab[type=bottom]')
cell(78,y+1,0,'barrel[facing=up]');cell(78,y+2,0,'polished_andesite_slab[type=bottom]');cell(79,y+1,0,'waxed_copper_bulb[lit=true]')
# loading dock: scanner gate over the lane, one pallet waiting behind it
for z in (-3,3):
    for k in range(4):cell(97,y+k,z,'light_gray_concrete' if k!=2 else 'waxed_copper_bulb[lit=true]')
for z in range(-3,4):cell(97,y+4,z,'light_gray_concrete' if abs(z)>1 else 'sea_lantern')
text(96.44,y+4.25,0,'west',.9,[('화물 스캐너','#7fe8ff')],bg=-1610612736)
crates(100,y,-1,33,2,3,2)
# ---------------------------------------------------------------- 3F garden: open-air café under parasols
y=Y1['B']
for s in (1,-1):
    for x,c in ((65,'white'),(71,'cyan')):
        cell(x,y,5*s,'smooth_quartz_slab[type=top]');cell(x-1,y,5*s,st('east'));cell(x+1,y,5*s,st('west'))
        for k in (1,2):cell(x,y+k,5*s,'birch_fence')
        for a in (-1,0,1):
            for q in (-1,0,1):cell(x+a,y+3,5*s+q,f'{c}_wool' if (a+q)%2==0 else 'light_blue_wool')
# reactor hall: middle control desk, two free ways left and right of it
y=Y1['B']
for z in (-1,0,1):cell(193,y,z,CONSOLE('west'));cell(193,y+1,z,'light_blue_stained_glass_pane[north=true,south=true]')
cell(191,y,0,st('east'))
# gallery of the reactor: banks of capacitors in the side bays
y=Y1['A']
for s in (1,-1):
    for x in (188,189,193,194):
        for q in (16,17,20,21):
            for k,t in enumerate(('polished_blackstone','waxed_copper_block','waxed_copper_bulb[lit=true]','waxed_copper_grate','polished_blackstone')):cell(x,y+k,q*s,t)
# ---------------------------------------------------------------- 3F kitchen: pantry behind the ovens; showers: wash island
R=Room('B','',139,152,1,h=6)
for u in range(0,6):
    R.p(u,18,1,'barrel[facing={i}]@'+['wheat*32','potato*32','carrot*32','beetroot*24','apple*16','bread*12'][u]);R.p(u,18,2,'oak_shelf[facing={i}]@'+['honey_bottle,sugar,egg','melon_slice,pumpkin_pie,cookie','cod,salmon,dried_kelp','sweet_berries,glow_berries,apple','brown_mushroom,red_mushroom,wheat','milk_bucket,cocoa_beans,sugar'][u]);R.p(u,18,3,'barrel[facing={i}]');R.p(u,18,4,'spruce_slab[type=bottom]')
for v,t in((14,'hay_block[axis=y]'),(15,'barrel[facing=up]'),(16,'pumpkin')):R.p(0,v,1,t)
R.p(0,15,2,'melon');R.p(3,15,1,'spruce_planks');R.p(4,15,1,'spruce_planks');R.p(3,15,2,'decorated_pot');R.p(4,15,2,'cake')
R=Room('B','',139,152,-1,h=6)
for u in (5,6,7):
    R.p(u,5,1,'water_cauldron[level=3]');R.p(u,6,1,'smooth_quartz');R.p(u,7,1,'water_cauldron[level=3]');R.p(u,6,2,'light_blue_stained_glass_pane[east=true,west=true]');R.p(u,6,3,'sea_lantern' if u==6 else 'smooth_quartz_slab[type=bottom]')
# ---------------------------------------------------------------- 4F game lounge: dance floor with a booth; café: fireside corner
R=Room('A','',84,103,-1,h=7)
for u in range(1,8):
    for v in range(15,20):R.p(u,v,0,('pearlescent_froglight' if (u//2+v//2)%2 else 'magenta_concrete') if (u+v)%2 else 'black_concrete',over=True)
for u in range(2,7):R.p(u,21,1,'polished_blackstone' if u%2 else 'note_block');R.p(u,21,2,'jukebox' if u==4 else 'polished_blackstone_slab[type=bottom]')
for u in (0,8):R.p(u,20,1,'note_block');R.p(u,20,2,'black_concrete');R.p(u,20,3,'note_block')
R.p(4,18,7,'pearlescent_froglight',over=True);R.p(4,18,6,'iron_chain[axis=y]')
R=Room('A','',84,103,1,h=7)
for u in range(2,7):
    for v in range(16,20):R.p(u,v,0,'orange_wool' if u in(2,6) or v in(16,19) else 'red_wool',over=True)
    R.p(u,15,1,'cherry_stairs[facing={i},half=bottom]')
for v in (17,18):R.p(1,v,1,'cherry_stairs[facing={f},half=bottom]');R.p(7,v,1,'cherry_stairs[facing={a},half=bottom]')
for u in (3,4,5):R.p(u,17,1,'smooth_quartz_slab[type=top]')
R.p(4,17,2,'white_candle[candles=4,lit=true]')
for u in range(2,7):
    for k in range(1,5):R.p(u,20,k,'bricks' if u in(2,6) or k in(1,4) else 'air' if k==3 else 'campfire[facing={i},lit=true]' if u==4 else 'bricks')
# ---------------------------------------------------------------- 4F balcony at the bow; 2F engine room: pump sets
for s in (1,-1):planter(22,24,12*s,14*s,Ak,80+s)
y=Y1['D']
for s in (1,-1):
    for x in (194,195):
        for q in (5,6):
            for k,t in enumerate(('polished_blackstone','waxed_copper_block' if q==5 else 'waxed_copper_grate','waxed_copper_bulb[lit=true]' if (x+q)%2 else 'polished_andesite')):cell(x,y+k,q*s,t)
# ---------------------------------------------------------------- 2F water and oxygen plant: control desk and overhead pipes
y=Y1['D']
for x in (75,76,77):cell(x,y,-7,CONSOLE('south'));cell(x,y+1,-7,'light_blue_stained_glass_pane[east=true,west=true]')
cell(76,y,-6,st('north'))
for x in range(72,81):cell(x,y+4,-8,'waxed_copper_block' if x%2 else 'waxed_exposed_copper')
for z in (-5,-6,-7):
    for x in (72,80):cell(x,y+4,z,'waxed_copper_block')
for x in (72,80):cell(x,y+4,-4,'waxed_copper_block');cell(x,y+3,-4,'waxed_copper_grate')
text(76,y+1.95,-6.6,'south',.55,[('수처리 제어','#ffd37f'),('물 {water} t · 유량 {flow} L/s','#7fe8ff')])
# ---------------------------------------------------------------- 2F cargo control: planning table, lockers and a manifest wall
for z,t in ((4,'barrel[facing=up]'),(5,'cartography_table'),(6,'barrel[facing=up]')):cell(97,y,z,t)
for z in (4,6):cell(97,y+1,z,'spruce_shelf[facing=east]@'+('writable_book,map,compass' if z==4 else 'spyglass,clock,paper'))
for z in (4,5,6):cell(103,y,z,'polished_blackstone');cell(103,y+1,z,'black_concrete');cell(103,y+2,z,'black_concrete')
text(102.44,y+1.15,5,'west',.62,[('화물 명세','#ffd37f'),('식량 128 t','#ffffff'),('자재 342 t','#ffffff'),('탐사 장비 57 t','#ffffff')])
# ---------------------------------------------------------------- 2F suit room: five suits in a lit rack, helmets on an island
SUITS=[]
for z in range(-10,-3):
    i=-4-z
    if i%2==0:
        for k in range(4):cell(103,y+k,z,'light_gray_concrete')
    else:
        cell(103,y,z,'polished_blackstone_slab[type=bottom]');cell(103,y+3,z,'sea_lantern');SUITS.append((103,y+.5,z,'west',i//2))
for z in (-7,-8):cell(100,y,z,'smooth_quartz_slab[type=top]')
cell(100,y+1,-7,'light_blue_stained_glass');cell(100,y+1,-8,'potted_fern')
# two of the crew at work: at the shuttle and next to the scout buggy
SUITS+=[(141,Y1['D'],-3,'north',3),(80,Y1['G'],-1,'west',4),(80,Y1['G'],2,'north',0)]
# ---------------------------------------------------------------- 4F suites: door mat, wardrobe; 3F gym: mats; 5F office: rug
y=Y1['A']
for i in range(4):
    for s in (1,-1):
        x0=154+8*i;w_='dark_oak' if i==3 and s>0 else 'birch' if s>0 else 'cherry'
        for a in (1,2,3):
            for z in (4,5):cell(x0+a+1,y,z*s,'gray_carpet' if z==4 else 'light_gray_carpet')
        X=x0+6 if i<3 else x0+7
        cell(X,y,5*s,f'{w_}_slab[type=top]');cell(X,y,6*s,f'{w_}_slab[type=top]');cell(X,y+1,5*s,'decorated_pot');cell(X,y+1,6*s,'potted_blue_orchid')
y=Y1['B']
for k,c in enumerate(('lime','magenta','cyan','yellow')):
    for z in (5,6):cell(158+2*k,y,z,f'{c}_carpet')
y=Y1['H']
for x in (181,182):
    for z in (5,6,7,8):cell(x,y,z,'blue_carpet')
# ---------------------------------------------------------------- 5F bridge: name band over the aft doors
y=Y1['H']
for z in range(-8,9):
    for k in range(6,11):cell(179,y+k,z,'polished_blackstone' if k in(6,10) or abs(z)==8 else 'black_concrete',over=True)
for z in (-8,0,8):cell(179,y+10,z,'sea_lantern',over=True)
text(178.44,y+7.3,0,'west',9,[('MMU','#7fe8ff')])
text(178.44,y+7.75,-5,'west',2.2,[('5F 조종실','#ffd37f'),('COMMAND','#9fb4c0')])
text(178.44,y+7.75,5,'west',2.2,[('{clock}','#ffffff'),('선내 시각','#9fb4c0')])
# ---------------------------------------------------------------- 5F lounge: route hologram table on the way to the bridge (the planet itself is in fx.py)
y=Y1['H']
for x in (153,154,155):
    for z in (-1,0,1):
        t='sea_lantern' if x==154 and z==0 else 'polished_blackstone' if x!=154 and z else CONSOLE('west' if x==153 else 'east' if x==155 else 'north' if z<0 else 'south')
        cell(x,y,z,t)
for s in (1,-1):text(154+.2*s,y+3.55,0,'east' if s>0 else 'west',.9,[('다음 목적지','#ffd37f'),('새벽별 행성계','#7fe8ff'),('도착까지 214일','#9fb4c0')])
# ---------------------------------------------------------------- 4F reactor gallery: coolant capsules and watch desks in the outer corners
y=Y1['A']
for s in (1,-1):
    for x in (198,199,200):
        for z in (18,19,20):
            mid=x==199 and z==19;edge=x!=199 and z!=19
            for k in range(5):cell(x,y+k,z*s,'polished_deepslate' if k in(0,4) else 'packed_ice' if mid else 'waxed_copper_block' if edge else 'light_blue_stained_glass')
    cell(199,y+5,19*s,'waxed_copper_bulb[lit=true]')
    d='north' if s>0 else 'south'
    for x in (202,203,204):
        cell(x,y,17*s,CONSOLE(d));cell(x,y+1,17*s,'light_blue_stained_glass_pane[east=true,west=true]')
        if x!=203:cell(x,y,18*s,st(d))
    text(199,y+2.1,17.4*s,d,.62,[('냉각재 캡슐','#7fe8ff'),('유량 {flow} L/s','#ffffff')])
    text(203,y+1.95,16.6*s,d,.55,[('노심 감시석','#ffd37f'),('{temp} K · 출력 {rx}%','#7fe8ff')])
# ---------------------------------------------------------------- 3F reactor room: fuel rod racks along the walkway to the stern gate
y=Y1['B']
for s in (1,-1):
    d='north' if s>0 else 'south'
    for x in range(210,215):
        for k,t in enumerate(('polished_blackstone','waxed_copper_grate' if x%2 else 'verdant_froglight[axis=y]','waxed_copper_grate' if x%2 else 'verdant_froglight[axis=y]','polished_blackstone_slab[type=bottom]')):cell(x,y+k,4*s,t)
    text(212,y+3.62,4*s,d,.75,[('연료봉 보관대','#ffd37f'),('출력 {rx}%','#ffffff')])
# ---------------------------------------------------------------- 4F observatory: reclining seats facing the model sun
y=Y1['A']
for z in (7,10):
    for x in (124,125,126,132,133,134):cell(x,y,z,st('south','polished_blackstone'))
    for x in (127,131):cell(x,y,z,'polished_blackstone');cell(x,y+1,z,'white_candle[candles=3,lit=true]')
# ---------------------------------------------------------------- 3F garden: flower clock in the middle of the square, twelve beds around a sundial
y=Y1['B'];HOURS=['pink_tulip','oxeye_daisy','allium','azure_bluet','red_tulip','lily_of_the_valley','cornflower','white_tulip','orange_tulip','oxeye_daisy','allium','cornflower']
for x in range(25,34):
    for z in range(-4,5):
        d=math.hypot(x-29,z)
        if d<=3.5:
            cell(x,y-1,z,'moss_block' if d>.5 else 'smooth_quartz',over=True)
            if d>2.1:cell(x,y,z,HOURS[int((math.degrees(math.atan2(z,x-29))%360+15)//30)%12])
            elif d>.5:cell(x,y,z,'pink_petals[flower_amount=4]' if (x+z)%2 else 'short_grass')
        elif d<=4.3:cell(x,y-1,z,'smooth_quartz',over=True)
cell(29,y,0,'quartz_pillar[axis=y]');cell(29,y+1,0,'end_rod[facing=up]')
for s in (1,-1):text(29+.05*s,y+2.5,0,'east' if s>0 else 'west',1.0,[('꽃시계','#ffd37f'),('{clock}','#ffffff')])

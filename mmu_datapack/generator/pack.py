"""ship0.npz -> vanilla data pack (26.2+): placing, building, removing, upgrading and running the ship."""
from pk import *
import zipfile
SL=8;NS=L//SL;tot=0
for k in range(NS):tot+=template(str(k),k*SL,k*SL+SL-1,0,H-1,0,W-1)
print('structure blocks',tot,'slices',NS)
import lifts,doors,mon,fx
w('pack.mcmeta',{'pack':{'description':[{'text':'MMU 우주선 배치기','color':'aqua'},{'text':'\n256×91×123 · 모드 불필요','color':'gray'}],'min_format':[107,0],'max_format':[200,0]}})
w('data/minecraft/tags/function/load.json',{'values':['mmu:load']});w('data/minecraft/tags/function/tick.json',{'values':['mmu:tick']})
w('data/mmu/predicate/sneak.json',{'condition':'minecraft:entity_properties','entity':'this','predicate':{'minecraft:flags':{'is_sneaking':True}}})
OWN='@a[tag=mmu.owner]'
OBJ=['mmu.v','mmu.fl','mmu.id','mmu.last','mmu.rm']+[o for o in lifts.LIFT_OBJ+mon.MON_OBJ if o not in('mmu.fl','mmu.v')]
fn('load',['scoreboard objectives add mmu.use minecraft.used:minecraft.warped_fungus_on_a_stick','scoreboard objectives add mmu.refit trigger']+[f'scoreboard objectives add {o} dummy' for o in OBJ]+
 ['execute unless score #next mmu.id matches 1.. run scoreboard players set #next mmu.id 1','execute unless score #t mmu.v matches 0.. run scoreboard players set #t mmu.v 0','execute unless score #hull mmu.v matches 0.. run scoreboard players set #hull mmu.v 100','execute unless score #hk mmu.v matches 0.. run scoreboard players set #hk mmu.v 0']+
 [f'scoreboard players set #{n} mmu.v {n}' for n in (-1,2,4,8,10,12,14,20,24,32,60,100,120,1000,24000)])
fn('give',['give @s warped_fungus_on_a_stick[item_model="minecraft:nether_star",custom_name={text:"MMU 우주선 배치기",color:"aqua",italic:false,bold:true},lore=[{text:"우클릭: 실물 크기 홀로그램 표시",color:"gray",italic:false},{text:"한 번 더 우클릭: 건조 시작",color:"green",italic:false},{text:"웅크리고 우클릭: 취소 / 우주선 철거",color:"red",italic:false}],custom_data={mmu_deployer:1b},unbreakable={},tooltip_display={hidden_components:["minecraft:unbreakable"]},max_stack_size=1,enchantment_glint_override=true,rarity="epic"] 1',
 say('@s','우클릭하면 보는 방향으로 우주선 홀로그램이 뜹니다. 넓은 야외에서 쓰세요.')])
fn('tick','''
scoreboard players add #t mmu.v 1
execute as @a[scores={mmu.use=1..}] at @s run function mmu:use
execute as @a[scores={mmu.refit=1..}] at @s run function mmu:refit/click
execute as @e[type=marker,tag=mmu.pv] at @s run function mmu:pv/tick
execute as @e[type=marker,tag=mmu.job] at @s run function mmu:job/tick
execute as @e[type=marker,tag=mmu.rmjob] at @s run function mmu:rm/tick
execute as @e[type=marker,tag=mmu.live] at @s if entity @a[distance=..320] run function mmu:live
execute as @e[type=marker,tag=mmu.lc,scores={mmu.st=1..}] at @s run function mmu:lift/tick
execute as @a[tag=mmu.rd] at @s unless entity @e[type=marker,tag=mmu.lc,scores={mmu.st=1..2},distance=..400] run function mmu:lift/stray
''')
fn('use',f'''
scoreboard players reset @s mmu.use
execute unless items entity @s weapon.* *[custom_data~{{mmu_deployer:1b}}] run return 0
scoreboard players operation #d mmu.v = #t mmu.v
scoreboard players operation #d mmu.v -= @s mmu.last
scoreboard players operation @s mmu.last = #t mmu.v
execute if score #d mmu.v matches 0..7 run return 0
execute if entity @e[type=marker,tag=mmu.job] run return run {say('@s','건조가 진행 중입니다. 잠시만 기다려 주세요.','yellow')}
execute if entity @e[type=marker,tag=mmu.rmjob] run return run {say('@s','철거가 진행 중입니다. 잠시만 기다려 주세요.','yellow')}
execute if entity @e[type=marker,tag=mmu.pv] unless entity @s[tag=mmu.owner] run return run {say('@s','다른 플레이어가 배치 중입니다.','yellow')}
execute if predicate mmu:sneak if entity @e[type=marker,tag=mmu.pv] run return run function mmu:pv/cancel
execute if predicate mmu:sneak run return run function mmu:rm/ask
execute if entity @e[type=marker,tag=mmu.pv] run return run function mmu:pv/click
function mmu:pv/start
''')
# facing -> 0 west 1 north 2 east 3 south
fn('facing','''
execute if entity @s[y_rotation=45..135] run scoreboard players set #dir mmu.v 0
execute if entity @s[y_rotation=135..225] run scoreboard players set #dir mmu.v 1
execute if entity @s[y_rotation=225..315] run scoreboard players set #dir mmu.v 2
execute if entity @s[y_rotation=-45..45] run scoreboard players set #dir mmu.v 3
''')
fn('pv/start',f'''
execute if dimension minecraft:the_nether run return run {say('@s','네더에는 천장 때문에 설치할 수 없습니다. 오버월드나 엔드에서 쓰세요.','red')}
tag @a remove mmu.owner
tag @s add mmu.owner
function mmu:facing
execute align xyz positioned ~.5 ~ ~.5 summon marker run function mmu:pv/init
playsound minecraft:block.beacon.activate master @s ~ ~ ~ 1 1.6
title @s actionbar {{text:"착륙 구역을 스캔하는 중…",color:"aqua"}}
''')
fn('pv/init','''
tag @s add mmu.pv
tag @s add mmu.root
scoreboard players operation @s mmu.v = #dir mmu.v
scoreboard players set #state mmu.v 0
scoreboard players set #timer mmu.v 0
function mmu:fl/add
''')
# ---- force-load bookkeeping: only chunks we added ourselves are released
gx=list(range(-CX-1,L-CX,16))+[L-CX];gz=list(range(-C-1,C+1,16))+[C+1]   # one block wider: the load test is inclusive of pos+size
for r in range(4):
    add=[];rem=[];chk=[]
    for i,x in enumerate(gx):
        for j,z in enumerate(gz):
            p=at(r,x+CX,0,z+C);n=f'c{i}_{j}'
            add+=[f'execute positioned {p} store success score {n} mmu.fl run forceload query ~ ~',f'execute if score {n} mmu.fl matches 0 positioned {p} run forceload add ~ ~']
            # grid points can share a chunk: first add wins, the later query then reports 1
            rem.append(f'execute if score {n} mmu.fl matches 0 positioned {p} run forceload remove ~ ~')
            chk.append(f'execute positioned {p} unless loaded ~ ~ ~ run return fail')
    fn(f'fl/add{r}',add);fn(f'fl/rem{r}',rem+[f'scoreboard players reset c{i}_{j} mmu.fl' for i in range(len(gx)) for j in range(len(gz))]);fn(f'fl/ready{r}',chk+['return 1'])
fn('fl/add',[f'execute if score @s mmu.v matches {r} run function mmu:fl/add{r}' for r in range(4)])
fn('fl/rem',[f'execute if score @s mmu.v matches {r} run return run function mmu:fl/rem{r}' for r in range(4)])
fn('fl/ready',[f'execute if score @s mmu.v matches {r} run return run function mmu:fl/ready{r}' for r in range(4)])
# ---- terrain scan
for nm,(nx,nz) in (('a',(SL,W)),('b',(W,SL))):   # every column of one 8-thick slice, from its min corner
    fn(f'scan/{nm}',[f'execute positioned ~{i or ""} ~ ~{j or ""} positioned over world_surface run function mmu:scan/one' for i in range(nx) for j in range(nz)])
cn=lambda r,k:corner(r,k*SL,k*SL+SL-1,0,W-1)
for r in range(4):
    fn(f'scan/r{r}',[f'execute if score #sc mmu.v matches {k} positioned ~{cn(r,k)[0]} ~ ~{cn(r,k)[1]} run return run function mmu:scan/{"ab"[r%2]}' for k in range(NS)])
fn('scan/one','''
tp @s ~ ~ ~
execute store result score #y mmu.v run data get entity @s Pos[1]
execute if score #y mmu.v > #max mmu.v run scoreboard players operation #max mmu.v = #y mmu.v
''')
fn('scan/begin',"""
scoreboard players set #state mmu.v 2
scoreboard players set #sc mmu.v 0
scoreboard players set #max mmu.v -64
kill @e[type=marker,tag=mmu.scan]
summon marker ~ ~ ~ {Tags:["mmu.scan"]}
""")
fn('scan/step',['scoreboard players operation #dir mmu.v = @s mmu.v']+[f'execute if score #dir mmu.v matches {r} as @e[type=marker,tag=mmu.scan,limit=1] run function mmu:scan/r{r}' for r in range(4)]+
 ['scoreboard players add #sc mmu.v 1',f'execute if score #sc mmu.v matches {NS}.. run function mmu:scan/end'])
fn('scan/end',f"""
execute positioned over world_surface as @e[type=marker,tag=mmu.scan,limit=1] run function mmu:scan/one
scoreboard players operation #gy mmu.v = #y mmu.v
kill @e[type=marker,tag=mmu.scan]
scoreboard players operation #by mmu.v = #max mmu.v
scoreboard players add #by mmu.v 10
scoreboard players set #lim mmu.v {320-H}
execute if dimension minecraft:the_end run scoreboard players set #lim mmu.v {256-H}
execute if score #by mmu.v > #lim mmu.v run {say(OWN,'이 근처는 지형이나 건물이 너무 높아 우주선이 들어갈 하늘이 없습니다. 더 낮은 곳에서 시도해 주세요.','red')}
execute if score #by mmu.v > #lim mmu.v run return run function mmu:pv/cancel
execute store result entity @s Pos[1] double 1 run scoreboard players get #by mmu.v
scoreboard players set #state mmu.v 1
scoreboard players set #timer mmu.v 0
execute at @s run function mmu:pv/holo
execute as @a[tag=mmu.owner] at @s run playsound minecraft:block.beacon.power_select master @s ~ ~ ~ 1 1.4
""")
fn('pv/tick','''
scoreboard players add #timer mmu.v 1
execute if score #state mmu.v matches 0 run return run function mmu:pv/wait
execute if score #state mmu.v matches 2 run return run function mmu:scan/step
execute unless entity @a[tag=mmu.owner] run return run function mmu:pv/cancel
execute if score #timer mmu.v matches 1800.. run return run function mmu:pv/cancel
scoreboard players operation #m mmu.v = #timer mmu.v
scoreboard players operation #m mmu.v %= #10 mmu.v
execute if score #m mmu.v matches 0 run title @a[tag=mmu.owner] actionbar [{text:"MMU 256×91×123  ",color:"aqua",bold:true},{text:"우클릭 건조",color:"green",bold:false},{text:"  |  ",color:"gray",bold:false},{text:"다른 방향 보고 우클릭 회전",color:"yellow",bold:false},{text:"  |  ",color:"gray",bold:false},{text:"웅크리고 우클릭 취소",color:"red",bold:false}]
''')
fn('pv/wait',f'''
execute store success score #ok mmu.v run function mmu:fl/ready
execute if score #timer mmu.v matches 1200.. run {say(OWN,'지형을 불러오지 못했습니다. 다시 시도해 주세요.','red')}
execute if score #timer mmu.v matches 1200.. run return run function mmu:pv/cancel
execute if score #ok mmu.v matches 0 run return 0
function mmu:scan/begin
''')
fn('pv/click',f'''
execute unless score #state mmu.v matches 1 run return 0
function mmu:facing
execute as @e[type=marker,tag=mmu.pv,limit=1] at @s unless score @s mmu.v = #dir mmu.v run return run function mmu:pv/turn
execute as @e[type=marker,tag=mmu.pv,limit=1] at @s run function mmu:job/start
''')
fn('pv/turn','''
kill @e[type=marker,tag=mmu.scan]
kill @e[type=block_display,tag=mmu.holo]
function mmu:fl/rem
scoreboard players operation @s mmu.v = #dir mmu.v
scoreboard players set #state mmu.v 0
scoreboard players set #timer mmu.v 0
function mmu:fl/add
''')
fn('pv/cancel',f'''
kill @e[type=marker,tag=mmu.scan]
kill @e[type=block_display,tag=mmu.holo]
execute as @e[type=marker,tag=mmu.pv] at @s run function mmu:fl/rem
kill @e[type=marker,tag=mmu.pv]
title {OWN} actionbar {{text:"배치 취소",color:"red"}}
''')
# ---- hologram: greedy boxes of a coarse hull, and the column of the boarding lift
hol=[];e=.06
def hbox(t,b,s):hol.append(f'summon block_display ~ ~ ~ {box_nbt(["mmu.holo","mmu.new"],b,t,s,vr=12)}')
hb=mon.boxes_of(8,.3)
for x0,x1,y0,y1,z0,z1,_ in hb:hbox((x0-CX-.5+e,y0+e,z0-C-.5+e),'blue_stained_glass' if x1<=88 and 40<=y0<56 else 'light_blue_stained_glass',(x1-x0-2*e,y1-y0-2*e,z1-z0-2*e))
q=lifts.LIFTS[0];hbox((q['x0']-CX-.5,-70,q['z0']-.5),'yellow_stained_glass',(q['x1']-q['x0']+1,90,q['z1']-q['z0']+1))
fn('pv/holo',hol+YAWS+['tag @e[tag=mmu.new] remove mmu.new']);print('hologram boxes',len(hb))
# ---- build job (also used to upgrade a ship: tag mmu.re clears the old ship one slice ahead)
YAWM=[f'execute if score @s mmu.v matches {r} run rotate @s {YAW[r]} 0' for r in range(4)]
fn('job/start',f'''
kill @e[type=block_display,tag=mmu.holo]
tag @s remove mmu.pv
scoreboard players operation @s mmu.id = #next mmu.id
scoreboard players add #next mmu.id 1
execute store result entity @s data.gy int 1 run scoreboard players get #gy mmu.v
function mmu:job/go
''')
STAGE=['function mmu:lift/create','function mmu:door/create1','function mmu:door/create2','function mmu:door/create3','function mmu:txt/create','function mmu:mon/create1','function mmu:mon/create2','function mmu:fx/create1','function mmu:fx/create2','function mmu:fx/create3','function mmu:fx/fish','function mmu:fx/suits']
END=NS+len(STAGE)
fn('job/go',['tag @s add mmu.job','scoreboard players set #step mmu.v 0','bossbar add mmu:job {text:"MMU 건조 중",color:"aqua"}','bossbar set mmu:job color blue',f'bossbar set mmu:job max {END}','bossbar set mmu:job players @a']+YAWM+['execute as @a at @s run playsound minecraft:block.end_portal.spawn master @s ~ ~ ~ 0.5 1.5'])
fn('job/tick',['scoreboard players operation #m mmu.v = #t mmu.v','scoreboard players operation #m mmu.v %= #4 mmu.v','execute unless score #m mmu.v matches 0 run return 0',
 'execute store success score #ok mmu.v run function mmu:fl/ready','execute if score #ok mmu.v matches 0 run return 0',f'execute if score #step mmu.v matches {END}.. run return run function mmu:job/end',f'execute if score #step mmu.v matches {NS}.. run function mmu:job/stage']+
 [f'execute if score #step mmu.v matches ..{NS-1} if entity @s[tag=mmu.re] run function mmu:refit/clear']+[f'execute if score #step mmu.v matches ..{NS-1} if score @s mmu.v matches {r} run function mmu:job/r{r}' for r in range(4)]+
 ['scoreboard players add #step mmu.v 1','execute store result bossbar mmu:job value run scoreboard players get #step mmu.v'])
fn('job/stage',[f'execute if score #step mmu.v matches {NS+k} run {s}' for k,s in enumerate(STAGE)]+YAWS+['execute as @e[type=block_display,tag=mmu.new,tag=mmu.flat] run rotate @s 0 0']+ADOPT)
for r in range(4):
    ls=[]
    for k in range(NS):
        ls.append(f'execute if score #step mmu.v matches {k} run {place(r,str(k),k*SL,k*SL+SL-1,0,0,W-1)}')
        ls.append(f'execute if score #step mmu.v matches {k} positioned {at(r,k*SL+8,45,C)} run function mmu:job/fx')
    fn(f'job/r{r}',ls)
fn('job/fx','''
particle end_rod ~ ~ ~ 8 16 8 0.05 220 force
particle electric_spark ~ ~ ~ 10 18 10 0.4 160 force
playsound minecraft:block.beacon.power_select master @a ~ ~ ~ 12 0.7
''')
fn('job/end',['bossbar remove mmu:job','tag @s remove mmu.job','tag @s remove mmu.re']+[f'tag @s add {t}' for t in('mmu.ship','mmu.live','mmu.v2','mmu.g3')]+['function mmu:mon/init','function mmu:lift/create2','function mmu:fl/rem',
 'execute as @a[distance=..400] at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1','title @a[distance=..400] times 10 70 20','title @a[distance=..400] subtitle {text:"노란빛 바깥의 버튼판에서 리프트를 부르세요",color:"gray"}','title @a[distance=..400] title {text:"MMU 건조 완료",color:"aqua",bold:true}',
 say('@a[distance=..400]','우주선 아래 노란빛 바깥의 버튼판에서 층을 우클릭하고, 발판이 내려오면 올라타세요. 우주선 안에서는 리프트 벽의 층 버튼을 누르면 됩니다.')])
fn('mon/biome',['data modify entity @s data.biome set value {text:"미확인 지역"}']+[f'execute if biome ~ ~ ~ minecraft:{b_} run data modify entity @s data.biome set value {{translate:"biome.minecraft.{b_}"}}' for b_ in 'badlands bamboo_jungle beach birch_forest cherry_grove cold_ocean dark_forest deep_cold_ocean deep_dark deep_frozen_ocean deep_lukewarm_ocean deep_ocean desert dripstone_caves end_barrens end_highlands end_midlands eroded_badlands flower_forest forest frozen_ocean frozen_peaks frozen_river grove ice_spikes jagged_peaks jungle lukewarm_ocean lush_caves mangrove_swamp meadow mushroom_fields ocean old_growth_birch_forest old_growth_pine_taiga old_growth_spruce_taiga pale_garden plains river savanna savanna_plateau small_end_islands snowy_beach snowy_plains snowy_slopes snowy_taiga sparse_jungle stony_peaks stony_shore sunflower_plains swamp taiga the_end the_void warm_ocean windswept_forest windswept_gravelly_hills windswept_hills windswept_savanna wooded_badlands'.split()])
# ---- running ship
fn('live',['execute if entity @s[tag=!mmu.v2] run return run function mmu:old/live','scoreboard players operation #id mmu.v = @s mmu.id','execute if entity @s[tag=!mmu.g3] run function mmu:lift/regp','scoreboard players operation #m mmu.v = #t mmu.v','scoreboard players operation #m mmu.v %= #2 mmu.v','execute if score #m mmu.v matches 0 run function mmu:door/tick',
 'execute positioned ^62 ^64 ^ if entity @a[distance=..19] run tag @s add mmu.watch','execute if entity @s[tag=mmu.watch] run function mmu:mon/tick','tag @s remove mmu.watch',
 'scoreboard players operation #m mmu.v = #t mmu.v','scoreboard players operation #m mmu.v %= #60 mmu.v','execute if score #m mmu.v matches 30 run function mmu:txt/tick','execute if entity @s[tag=mmu.alert] run function mmu:mon/redon','function mmu:fx/tick'])
# buttons: the advancement fires for every click on an interaction entity
w('data/mmu/advancement/btn.json',{'criteria':{'c':{'trigger':'minecraft:player_interacted_with_entity','conditions':{'entity':[{'condition':'minecraft:entity_properties','entity':'this','predicate':{'minecraft:entity_type':'minecraft:interaction'}}]}}},'rewards':{'function':'mmu:btn/click'}})
fn('btn/click',['advancement revoke @s only mmu:btn','tag @s add mmu.me','execute as @e[type=interaction,tag=mmu.btn,distance=..12] run function mmu:btn/test','tag @s remove mmu.me'])
fn('btn/test',['scoreboard players set #hit mmu.v 0','execute on target if entity @s[tag=mmu.me] run scoreboard players set #hit mmu.v 1','execute if score #hit mmu.v matches 0 run return 0','data remove entity @s interaction','scoreboard players operation #id mmu.v = @s mmu.id','function mmu:btn/do'])
acts=sorted(p[:-11] for p in os.listdir(f'{OUT}/data/mmu/function/act'));fn('btn/do',[f'execute if entity @s[tag=mmu.a.{a}] run return run function mmu:act/{a}' for a in acts])
# ---- first version: light-shaft lifts keep working until the ship is upgraded
o=[]
for r in range(4):
    ux,uz=rot[r](0,3);dx,dz=rot[r](0,-3)
    fn(f'old/r{r}',['tag @a[tag=mmu.lift,distance=..400] add mmu.was','tag @a[tag=mmu.was] remove mmu.lift',
     f'$execute positioned ~{ux-1.5:g} ~-$(len) ~{uz-1.5:g} as @a[dx=2,dy=$(low),dz=2,gamemode=!spectator] unless predicate mmu:sneak run function mmu:old/fast',f'execute positioned ~{ux-1.5:g} ~29 ~{uz-1.5:g} as @a[dx=2,dy=36,dz=2,gamemode=!spectator] unless predicate mmu:sneak run function mmu:old/slow',
     f'$execute positioned ~{ux-1.5:g} ~-$(len) ~{uz-1.5:g} as @a[dx=2,dy=$(all),dz=2,gamemode=!spectator] if predicate mmu:sneak run function mmu:old/down',f'$execute positioned ~{dx-1.5:g} ~-$(len) ~{dz-1.5:g} as @a[dx=2,dy=$(all),dz=2,gamemode=!spectator] run function mmu:old/down',
     'execute as @a[tag=mmu.was,tag=!mmu.lift] run function mmu:old/leave','tag @a remove mmu.was'])
fn('old/live',[f'execute if score @s mmu.v matches {r} run function mmu:old/r{r} with entity @s data' for r in range(4)]+['scoreboard players operation #m mmu.v = #t mmu.v','scoreboard players operation #m mmu.v %= #1200 mmu.v','execute if score #m mmu.v matches 60 run function mmu:refit/offer'])
fn('old/fast',['tag @s add mmu.lift','effect clear @s slow_falling','effect give @s levitation 1 13 true']);fn('old/slow',['tag @s add mmu.lift','effect clear @s slow_falling','effect clear @s levitation','effect give @s levitation 1 4 true'])
fn('old/down',['tag @s add mmu.lift','effect clear @s levitation','effect give @s slow_falling 3 0 true']);fn('old/leave',['effect clear @s levitation','effect give @s slow_falling 2 0 true'])
# ---- upgrade of a ship built with the first version
fn('refit/offer',['scoreboard players enable @a[distance=..250] mmu.refit',f'tellraw @a[distance=..250] [{MSG},{{text:"이전 버전으로 지은 우주선입니다. 안에 넣어 둔 블록과 아이템은 사라집니다. ",color:"yellow"}},{{text:"[새 내부로 교체]",color:"green",bold:true,click_event:{{action:"run_command",command:"/trigger mmu.refit"}},hover_event:{{action:"show_text",value:{{text:"같은 자리에서 새 버전으로 다시 짓습니다"}}}}}}]'])
fn('refit/click',['scoreboard players reset @s mmu.refit','execute if entity @e[type=marker,tag=mmu.job] run return 0','execute as @e[type=marker,tag=mmu.ship,tag=!mmu.v2,distance=..300,sort=nearest,limit=1] at @s run function mmu:refit/start'])
fn('refit/start',['execute if entity @e[type=marker,tag=mmu.job] run return 0','execute if entity @e[type=marker,tag=mmu.rmjob] run return 0','tag @s remove mmu.ship','tag @s remove mmu.live','tag @s add mmu.re','scoreboard players operation #id mmu.v = @s mmu.id']+YAWM+
 ['execute at @s run function mmu:refit/out','execute store result score #gy mmu.v run data get entity @s Pos[1]','execute store result score #q mmu.v run data get entity @s data.len','scoreboard players operation #gy mmu.v -= #q mmu.v','execute store result entity @s data.gy int 1 run scoreboard players get #gy mmu.v','function mmu:rm/parts','function mmu:fl/add','function mmu:job/go','bossbar set mmu:job name {text:"MMU 새 내부로 교체 중",color:"aqua"}'])
# templates soak up water that stands next to them, so the old ship is always cleared one slice ahead of the new one
_rm=[f'execute if score @s mmu.v matches {r} run function mmu:rm/r{r}' for r in range(4)]
fn('refit/clear',['execute if score #step mmu.v matches 0 run function mmu:refit/clear1','scoreboard players add #step mmu.v 1']+_rm+['scoreboard players remove #step mmu.v 1']);fn('refit/clear1',_rm)
# everybody inside waits outside, where the whole ship can be seen
fn('refit/out',['function mmu:mon/who','effect clear @a[tag=mmu.in] levitation','effect give @a[tag=mmu.in] slow_falling 10 0 true','execute as @a[tag=mmu.in] run ride @s dismount','execute positioned ^-20 ^ ^-85 positioned over motion_blocking run tp @a[tag=mmu.in] ~ ~ ~','execute positioned ^10 ^40 ^ as @a[tag=mmu.in] positioned as @s run tp @s ~ ~ ~ facing entity @e[type=marker,tag=mmu.re,sort=nearest,limit=1]'])
# ---- removal
fn('rm/ask',f'''
execute unless entity @e[type=marker,tag=mmu.ship,distance=..260] run return run {say('@s','근처에 우주선이 없습니다.','yellow')}
execute if score @s mmu.rm > #t mmu.v run return run function mmu:rm/start
scoreboard players operation @s mmu.rm = #t mmu.v
scoreboard players add @s mmu.rm 200
{say('@s','가장 가까운 우주선을 철거합니다. 안에 추가한 블록과 상자 속 아이템도 함께 사라집니다. 10초 안에 웅크리고 한 번 더 우클릭하면 실행됩니다.','red')}
''')
fn('rm/start','''
scoreboard players reset @s mmu.rm
execute as @e[type=marker,tag=mmu.ship,sort=nearest,limit=1] at @s run function mmu:rm/init
''')
fn('rm/init','''
tag @s remove mmu.ship
tag @s remove mmu.live
tag @s add mmu.rmjob
scoreboard players set #step mmu.v 0
scoreboard players set #timer mmu.v 0
scoreboard players operation #id mmu.v = @s mmu.id
effect give @a[distance=..200] slow_falling 40 0 true
effect clear @a[distance=..200] levitation
function mmu:rm/parts
function mmu:fl/add
''')
fn('rm/parts',['execute as @e[type=block_display,tag=mmu.seat,distance=..300] if score @s mmu.id = #id mmu.v on passengers run function mmu:rm/free','execute as @e[tag=mmu.part,distance=..300] if score @s mmu.id = #id mmu.v run kill @s'])
fn('rm/free',['ride @s dismount','tag @s remove mmu.rd','scoreboard players reset @s mmu.rs'])
fn('rm/tick',['execute store success score #ok mmu.v run function mmu:fl/ready','execute if score #ok mmu.v matches 0 run return 0','scoreboard players operation #id mmu.v = @s mmu.id','function mmu:rm/parts',f'execute if score #step mmu.v matches {NS}.. run return run function mmu:rm/end']+[f'execute if score @s mmu.v matches {r} run function mmu:rm/r{r}' for r in range(4)]+['scoreboard players add #step mmu.v 1'])
for r in range(4):
    ls=[]
    for k in range(NS):
        for a in (0,41,82):
            z1=min(a+40,W-1);ls.append(f'execute if score #step mmu.v matches {k} run fill {at(r,k*SL,0,a)} {at(r,k*SL+SL-1,H-1,z1)} air strict')
        ls.append(f'execute if score #step mmu.v matches {k} positioned {at(r,k*SL,45,C)} run particle reverse_portal ~ ~ ~ 8 16 8 0.2 300 force')
    fn(f'rm/r{r}',ls)
fn('rm/end',f'''
function mmu:fl/rem
execute as @a[distance=..400] at @s run playsound minecraft:block.beacon.deactivate master @s ~ ~ ~ 1 1
{say('@a[distance=..400]','우주선을 철거했습니다.')}
kill @s
''')
p=f'{OUT}/data/mmu/function/load.mcfunction';open(p,'a',encoding='utf8',newline='\n').write('scoreboard players set #1200 mmu.v 1200\n')
# every function that is called has to exist
import re
have={os.path.relpath(os.path.join(r_,f_),f'{OUT}/data/mmu/function').replace(os.sep,'/')[:-11] for r_,_,fs in os.walk(f'{OUT}/data/mmu/function') for f_ in fs};use=set()
for n in have:use|=set(re.findall(r'function mmu:([\w/]+)',open(f'{OUT}/data/mmu/function/{n}.mcfunction',encoding='utf8').read()))
print('functions',len(have),'missing',sorted(use-have),'unused',sorted(have-use-{'load','tick','give','btn/click'})[:12])
z=zipfile.ZipFile('mmu_ship_datapack.zip','w',zipfile.ZIP_DEFLATED)
for rt,_,fs in os.walk(OUT):
    for f in sorted(fs):q=os.path.join(rt,f);z.write(q,os.path.relpath(q,OUT))
z.close();print('zip',os.path.getsize('mmu_ship_datapack.zip'))

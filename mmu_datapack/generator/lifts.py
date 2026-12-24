"""Cargo lifts with floor buttons.

Every deck shows a real, solid platform while the lift is idle, so there is never an open shaft and nobody has to call
a cabin.  Pressing a floor swaps the platform you stand on for a display-entity copy, seats everything on it on
invisible carriers, opens each deck only while the platform passes and puts the solid platform back on arrival.

On the ground the lift is called from outside: a call post stands on either side of the light that marks the landing
place.  The platform comes down empty, the light turns green, a stand with the floor buttons rises at its edge, and it
leaves only after somebody has stepped on.

One marker per lift (tag mmu.lc<i>) sits at the ship marker and holds the state in scores:
  st 0 idle, 1 riding, 2 docking, 3 boarding on the ground;  fl platform copy is on the ground when 0
  ti while boarding: above CNT the platform waits for somebody (and gives up at CNT), up to CNT it counts down
  fr/to first and last stop, nx stop after boarding, py position, tg target, vs speed, ti timer
  gb/gy landing height.  Positions are 1/100 block relative to the ship marker; deck block y has its surface at y+1.
"""
from pk import *
LIFTS=parts['lifts'];ACC={'지상':'white_concrete','1F':'yellow_concrete','2F':'orange_concrete','3F':'cyan_concrete','4F':'light_blue_concrete','5F':'lime_concrete','6F':'green_concrete'}
ABOUT={'지상':'우주선 아래 착륙장','1F':'화물창 · 탐사 로버 차고','2F':'기관 갑판 · 격납고 · 연구실','3F':'주 갑판 · 정원 · 식당 · 의무실','4F':'객실 갑판 · 라운지 · 카페','5F':'조종실 갑판 · 전망 객실','6F':'전망 조종석'}
VMAX,ACCEL=40,2                              # 1/100 block per tick: 8 blocks per second at most
GMAX=130                                     # deepest ground the main lift will go down to
CNT,PATIENCE=60,1200                         # ticks from stepping on to leaving; ticks an unused platform keeps its order
def stops(L_):return ([('지상','착륙장',None)] if L_['ground'] else [])+[tuple(s) for s in L_['stops']]
def base(L_):return 0 if L_['ground'] else 1  # stop numbers: 0 = ground, 1.. = decks from the bottom
def merged(cells):
    """greedy boxes of equal material in one layer: {(x,z):block} -> [(block,x0,x1,z0,z1)]"""
    left=dict(cells);out=[]
    while left:
        x,z=min(left);t=left[(x,z)];x1=x
        while left.get((x1+1,z))==t:x1+=1
        z1=z
        while all(left.get((q,z1+1))==t for q in range(x,x1+1)):z1+=1
        for a in range(x,x1+1):
            for c in range(z,z1+1):del left[(a,c)]
        out.append((t,x,x1,z,z1))
    return out
def platform(L_,f):
    """display copy of the platform; origin = centre of its surface"""
    x0,x1,z0,z1=L_['x0'],L_['x1'],L_['z0'],L_['z1'];cx,cz=(x0+x1+1)/2,(z0+z1+1)/2;tg=['mmu.part','mmu.pf',f'mmu.pf{L_["id"]}','mmu.new']
    top={(x,z):PAL[A[x,f,z+C]] for x in range(x0,x1+1) for z in range(z0,z1+1)};n={}
    for t in top.values():n[t]=n.get(t,0)+1
    main=max(n,key=n.get);ex=',teleport_duration:2'
    if L_['id']==1:                          # hazard edge: one black bar with yellow blocks on it
        for x in range(x0,x1+1):
            if 'yellow' in top[(x,z0)]:top[(x,z0)]='minecraft:black_concrete#'+top[(x,z0)]
    ps=[box_nbt(tg,main,(x0-cx+.005,-1,z0-cz+.005),(x1-x0+.99,1,z1-z0+.99),extra=ex,vr=1.5),box_nbt(tg,'polished_deepslate',(x0-cx+.03,-1.98,z0-cz+.03),(x1-x0+.94,1,z1-z0+.94),extra=ex,vr=1.5)]
    flat={k:v.split('#')[0] for k,v in top.items() if v!=main}
    for t,a,b_,c,e in merged(flat):ps.append(box_nbt(tg,t,(a-cx,-.5,c-cz),(b_-a+1,.502,e-c+1),extra=ex,vr=1.5))
    for (x,z),v in top.items():
        if '#' in v:ps.append(box_nbt(tg,v.split('#')[1],(x-cx,-.5,z-cz-.002),(1,.504,1),extra=ex,vr=1.5))
    return ps
MV=lambda i:f'mmu.mv{i}'
CUR='type=block_display,tag=mmu.cur'         # moving parts of the ship that is being processed
for L_ in LIFTS:
    i=L_['id'];S=stops(L_);b0=base(L_);x0,x1,z0,z1=L_['x0'],L_['x1'],L_['z0'],L_['z1'];lx,lz=x1-x0+1,z1-z0+1;cx,cz=(x0+x1)/2,(z0+z1)/2
    ps=platform(L_,L_['stops'][-1][2]);num=lambda k:k+b0;F=f'lift/{i}';G_=L_['ground'];ROOT=f'@e[{CUR},tag=mmu.root{i},limit=1]'
    snd=lambda s,v,p:f'execute at {ROOT} run playsound minecraft:{s} block @a[distance=..24] ~ ~1 ~ {v} {p}'
    # ---- blocks: open / close one deck, hull hatch included
    clos=[(num(k),y-1,y) for k,(_,_,y) in enumerate(S) if y is not None]+([('h',L_['hull'][0],L_['hull'][1])] if L_['hull'] else [])
    win={}
    for k,a,b_ in clos:
        if i==2 and k==1:a=b_                # rests on the hull: only the top layer may move
        template(f'l{i}_{k}',x0,x1,a,b_,z0+C,z1+C)
        fn(f'{F}/o{k}',[f'tag @s add mmu.o{k}']+bydir(lambda r:f'run fill {at(r,x0,a,z0+C)} {at(r,x1,b_,z1+C)} air strict')+[f'execute positioned ^{cx-CX:g} ^{b_} ^{cz:g} run playsound minecraft:block.piston.extend block @a[distance=..24] ~ ~ ~ 0.5 0.6'])
        fn(f'{F}/c{k}',[f'tag @s remove mmu.o{k}']+bydir(lambda r:'run '+place(r,f'l{i}_{k}',x0,x1,a,z0+C,z1+C))+[f'execute positioned ^{cx-CX:g} ^{b_} ^{cz:g} run playsound minecraft:block.piston.contract block @a[distance=..24] ~ ~ ~ 0.5 0.6'])
        win[k]=((a-4)*100,(b_+1)*100+99)     # open from "rider's head below it" until the underside has passed
    windows=[l for k,(lo,hi) in win.items() for l in (f'execute if score @s mmu.py matches {lo}..{hi} unless entity @s[tag=mmu.o{k}] run function mmu:{F}/o{k}',f'execute if entity @s[tag=mmu.o{k}] unless score @s mmu.py matches {lo}..{hi} run function mmu:{F}/c{k}')]
    # ---- request: #fr = stop of the button, #to = wanted stop; the player is tagged mmu.me
    deny=lambda t:f'title @a[tag=mmu.me] actionbar {{text:"{t}",color:"yellow"}}'
    fn(f'{F}/req',['function mmu:lift/ctx']+([f'execute if score #fr mmu.v matches 0 if score #to mmu.v matches 0 run return run {deny("여기가 지상입니다. 가고 싶은 층을 눌러 주세요.")}',
          f'execute if score #fr mmu.v matches 0 if score @s mmu.st matches 3 run return run function mmu:{F}/hurry',
          f'execute if score #fr mmu.v matches 0 if score @s mmu.st matches 1..2 if score @s mmu.to matches 0 if score @s mmu.nx matches 1.. run return run function mmu:{F}/again',
          f'execute if score @s mmu.st matches 3 run function mmu:{F}/unboard'] if G_ else [])+[
        f'execute if score @s mmu.st matches 1.. run return run {deny("리프트가 움직이는 중입니다. 잠시만 기다려 주세요.")}',
        f'execute if score #fr mmu.v = #to mmu.v run return run {deny("지금 있는 층입니다. 다른 층을 눌러 주세요.")}']+
        ([f'scoreboard players set #ok mmu.v 1',f'execute if score #fr mmu.v matches 0 store success score #ok mmu.v run function mmu:{F}/ground',f'execute if score #to mmu.v matches 0 store success score #ok mmu.v run function mmu:{F}/ground',
          f'execute if score #ok mmu.v matches 0 run return run {deny("우주선 아래에 내릴 수 있는 땅이 없습니다.")}',
          'scoreboard players operation @s mmu.nx = #to mmu.v',
          f'execute if score #fr mmu.v matches 0 if score @s mmu.fl matches 0 run return run function mmu:{F}/board',f'execute if score #fr mmu.v matches 0 run return run function mmu:{F}/call',
          f'execute if score @s mmu.fl matches 0 run function mmu:{F}/leave',f'execute if score @s mmu.fl matches 0 run function mmu:{F}/gone'] if G_ else [])+
        ['scoreboard players set @s mmu.nx -1','scoreboard players operation @s mmu.fr = #fr mmu.v','scoreboard players operation @s mmu.to = #to mmu.v',f'function mmu:{F}/go'])
    ys=lambda sc,src:[f'execute if score @s {src} matches {num(k)} run scoreboard players set @s {sc} {y*100}' for k,(_,_,y) in enumerate(S) if y is not None]+([f'execute if score @s {src} matches 0 run scoreboard players operation @s {sc} = @s mmu.gy'] if G_ else [])
    half=lambda r:(lx,lz) if r%2==0 else (lz,lx)
    def pick(up,down):                       # everything standing on the platform; the box follows the ship's direction
        o=[]
        for par in (0,1):
            a_,c_=half(par);o.append(f'execute if score #par mmu.v matches {par} at {ROOT} positioned ~{-a_/2+.3:g} ~{-down:g} ~{-c_/2+.3:g} as @e[type=!#mmu:fixed,dx={a_-1.6:g},dy={up+down-1:g},dz={c_-1.6:g},tag=!mmu.part] run function mmu:lift/mount')
        return o
    fn(f'{F}/go',ys('mmu.py','mmu.fr')+ys('mmu.tg','mmu.to')+['scoreboard players set @s mmu.vs 0','scoreboard players set @s mmu.st 1','scoreboard players set @s mmu.ti -4','function mmu:lift/ctx',f'execute unless entity {ROOT} run function mmu:{F}/spawn',f'function mmu:{F}/load',f'function mmu:{F}/fx'])
    # root rides at the platform surface; the other parts are its passengers
    root=ps[0][:-1].replace(f'"mmu.pf{i}"',f'"mmu.pf{i}","mmu.cur","mmu.root{i}","{MV(i)}"')+',Passengers:['+','.join('{id:"minecraft:block_display",'+q[1:] for q in ps[1:])+']}'
    fn(f'{F}/spawn',['execute store result storage mmu:l y double 0.01 run scoreboard players get @s mmu.py',f'function mmu:{F}/spawn2 with storage mmu:l']+YAWS+ADOPT)
    fn(f'{F}/spawn2',[f'$execute positioned ^{cx-CX:g} ^ ^{cz:g} positioned ~ ~$(y) ~ run summon block_display ~ ~1.003 ~ {root}'])
    fn(f'{F}/load',pick(3,.6)+(['execute if score @s mmu.fr matches 0 if score @s mmu.ti matches ..-1 run function mmu:'+F+'/loadg'] if G_ else []))
    if G_:fn(f'{F}/loadg',pick(3,12))         # uneven ground: fetch whoever waits below the platform
    fn(f'{F}/sweep',pick(3,6))               # going down: take along whoever stands in the way below
    # ---- one tick of the ride
    fn(f'{F}/tick',['function mmu:lift/ctx']+([f'execute if score @s mmu.st matches 3 run return run function mmu:{F}/wait'] if G_ else [])+[f'execute if score @s mmu.st matches 2 run return run function mmu:{F}/settle',
        'scoreboard players add @s mmu.ti 1',f'execute as @e[{CUR},tag=mmu.nl] at @s run function mmu:lift/level',f'function mmu:{F}/hud']+([f'execute if score @s mmu.to matches 0 run function mmu:{F}/hudg'] if G_ else [])+[
        f'execute if score @s mmu.ti matches ..0 run return run function mmu:{F}/load',
        # speed: accelerate, then brake so that it stops exactly at the floor
        'scoreboard players operation #rem mmu.v = @s mmu.tg','scoreboard players operation #rem mmu.v -= @s mmu.py','scoreboard players operation #rem mmu.v *= #sg mmu.v',
        'scoreboard players operation #br mmu.v = @s mmu.vs','scoreboard players operation #br mmu.v *= @s mmu.vs',f'scoreboard players set #q mmu.v {2*ACCEL}','scoreboard players operation #br mmu.v /= #q mmu.v','scoreboard players operation #br mmu.v += @s mmu.vs',
        f'execute if score #rem mmu.v > #br mmu.v if score @s mmu.vs matches ..{VMAX-1} run scoreboard players add @s mmu.vs {ACCEL}',f'execute if score #rem mmu.v <= #br mmu.v if score @s mmu.vs matches {ACCEL+3}.. run scoreboard players remove @s mmu.vs {ACCEL}',
        'execute if score @s mmu.vs > #rem mmu.v run scoreboard players operation @s mmu.vs = #rem mmu.v',
        'scoreboard players operation #st mmu.v = @s mmu.vs','scoreboard players operation #st mmu.v *= #sg mmu.v','scoreboard players operation @s mmu.py += #st mmu.v','scoreboard players operation #by mmu.w += #st mmu.v']+windows+[
        'execute store result storage mmu:l d double 0.01 run scoreboard players get #st mmu.v',f'function mmu:{F}/mv with storage mmu:l',
        f'execute if score #sg mmu.v matches 1 run function mmu:{F}/load',f'execute if score #sg mmu.v matches -1 {f"if score @s mmu.py matches {L_['hull'][0]*100}.. " if G_ else ""}run function mmu:{F}/sweep','function mmu:lift/keep',
        f'execute if score @s mmu.py = @s mmu.tg run function mmu:{F}/dock'])
    fn(f'{F}/mv',[f'$execute as @e[{CUR},tag={MV(i)}] at @s run tp @s ~ ~$(d) ~'])
    # ---- what riders see and hear
    fn(f'{F}/hud',[f'execute if score @s mmu.to matches {num(k)} run data modify storage mmu:l to set value "{nr}  {nm}"' for k,(nr,nm,_) in enumerate(S)]+['data modify storage mmu:l ar set value "▼"','execute if score #sg mmu.v matches 1 run data modify storage mmu:l ar set value "▲"',
        f'execute as @e[{CUR},tag=mmu.seat] on passengers run title @s[type=player] actionbar [{{nbt:"ar",storage:"mmu:l",interpret:true,color:"yellow",bold:true}},{{text:"  ",bold:false}},{{nbt:"to",storage:"mmu:l",interpret:true,color:"aqua",bold:false}},{{text:"  이동 중",color:"gray",bold:false}}]',
        'scoreboard players operation #m mmu.v = @s mmu.ti','scoreboard players operation #m mmu.v %= #8 mmu.v','execute if score #m mmu.v matches 1 '+snd('entity.minecart.riding',.25,.55)[8:]])
    fn(f'{F}/fx',[snd('block.beacon.power_select',.6,1.3),snd('block.vault.open_shutter',1,.6)])
    # ---- arrival: solid floor first, then let go
    fn(f'{F}/dock',['scoreboard players set @s mmu.st 2','scoreboard players set @s mmu.ti 0']+[f'execute if entity @s[tag=mmu.o{k}] run function mmu:{F}/c{k}' for k in win])
    fn(f'{F}/settle',['scoreboard players add @s mmu.ti 1','function mmu:lift/keep','execute if score @s mmu.ti matches ..3 run return 0',
        'execute store result storage mmu:l fy double 0.01 run scoreboard players get #by mmu.w',f'execute as @e[{CUR},tag=mmu.seat] at @s on passengers run function mmu:lift/off with storage mmu:l',f'kill @e[{CUR},tag=mmu.seat]',
        'scoreboard players operation @s mmu.fl = @s mmu.to','scoreboard players set @s mmu.st 0','scoreboard players set @s mmu.ti 0',snd('block.note_block.chime',.8,1.19),snd('block.note_block.chime',.8,.94)]+
        ([f'execute if score @s mmu.fl matches 0 run effect give @a[tag=mmu.off] slow_falling 2 0 true',f'execute if score @s mmu.fl matches 0 run function mmu:{F}/land',f'execute if score @s mmu.fl matches 0 if score @s mmu.nx matches 1.. run function mmu:{F}/board'] if G_ else [])+
        [f'execute unless score @s mmu.fl matches 0 run function mmu:{F}/gone']+[f'execute if score @s mmu.fl matches {num(k)} as @a[tag=mmu.off] run function mmu:lift/say/{i}_{num(k)}' for k in range(len(S))]+['tag @e[tag=mmu.off] remove mmu.off'])
    for k,(nr,nm,_) in enumerate(S):fn(f'lift/say/{i}_{num(k)}',['title @s times 4 30 12',f'title @s subtitle {{text:"{ABOUT[nr]}",color:"gray"}}',f'title @s title {{text:"{nr}  {nm}",color:"aqua"}}'])
    fn(f'{F}/gone',['scoreboard players operation #id mmu.v = @s mmu.id',f'execute as @e[type=block_display,tag=mmu.pf{i},distance=..300] if score @s mmu.id = #id mmu.v run kill @s'])
    # ---- button panels
    pn=L_['panel'];rows=list(reversed(list(enumerate(S))));RH=.36;dep=.06   # the coordinates in LIFTS lie .06 in front of the wall
    fy=pn['face'];side=(lambda x_,z_,u,out:(x_-u,z_+dep-out)) if fy=='north' else (lambda x_,z_,u,out:(x_+dep-out,z_-u))
    def pos(x_,y,z_,u,out):a_,c_=side(x_,z_,u,out);return a_,y,c_             # u to the right as seen by the reader, out = away from the wall
    def panel(yb,frm,x_,z_,grp):
        """one board; yb = floor surface, frm = stop number of this deck"""
        o=[];wd=2.7;top_=yb+.32+RH*len(rows)
        o.append(text(*pos(x_,top_+.1,z_,0,.07),grp,comp([(L_['name'],'#ffd37f'),('원하는 층을 우클릭','#9fb4c0')]),.62,fy))
        for j,(k,(nr,nm,_)) in enumerate(rows):
            y=top_-RH*(j+1);here=num(k)==frm;q=pos(x_,y,z_,0,0)
            o.append(box(*q,grp,ACC[nr] if here else 'gray_concrete',(-wd/2,.02,0),(wd,RH-.04,.05),yaw=FACE[fy]))
            o.append(box(*q,grp,ACC[nr],(-wd/2,.02,0),(.14,RH-.04,.065),yaw=FACE[fy]))
            o.append(text(*pos(x_,y+.055,z_,0,.07),grp,comp([(f'{nr}  {nm}'+('  ●' if here else ''),'#101418' if here else '#ffffff')]),1.05,fy))
            for u in (-.9,0,.9):o.append(click(*pos(x_,y,z_,u,.12-.45),.9,RH,f'l{i}_{frm}_{num(k)}',grp))
        return o
    out=[]
    for k,(nr,nm,y) in enumerate(S):
        if y is not None:out+=panel(y+1,num(k),pn['x'],pn['z'],[])
        if i==1 and k in (1,4):               # 2F and 5F: dark board behind the buttons, as built into the wall of the other decks
            q=pos(pn['x'],y+1,pn['z'],0,0);h_=.32+RH*len(rows);out+=[box(*q,[],'polished_blackstone',(-1.62,.14,0),(3.24,h_+.52,.012),yaw=FACE[fy]),box(*q,[],'black_concrete',(-1.5,.24,0),(3,h_+.34,.02),yaw=FACE[fy])]
    fn(f'{F}/panels',out)
    if G_:                                    # ground station: landing light, a call post on either side of it, a stand on the platform
        g=['mmu.gp'];a_,b_,c_,e_=x0-.5,x1+.5,z0-.5,z1+.5;ring=[]
        for (p,q,l1,l2) in ((a_,c_-.12,b_-a_,.12),(a_,e_,b_-a_,.12),(a_-.12,c_-.12,.12,e_-c_+.24),(b_,c_-.12,.12,e_-c_+.24)):ring.append(box(p,.02,q,g+['mmu.ring'],'yellow_concrete',(0,0,0),(l1,.06,l2),vr=3))
        for p in (a_-.12,b_):
            for q in (c_-.12,e_):ring.append(box(p,0,q,g+['mmu.beam'],'yellow_stained_glass',(0,0,0),(.12,1,.12),vr=4))
        def callpost(x_,z_,face):
            """read and pressed from outside the light; the way onto the platform stays free beside it"""
            s=1 if face=='south' else -1;P=lambda u,y,out:(x_+s*u,y,z_+s*out);yw=FACE[face];o=[];wd=2.7;lo=.62   # u to the right as seen by the reader
            up=[r for r in rows if r[1][2] is not None];top_=lo+RH*len(up)
            for u in (-1.55,1.45):o.append(box(*P(0,0,0),g,'polished_blackstone',(u,-2,-.11),(.1,top_+2.72,.12),yaw=yw,vr=2))
            o.append(box(*P(0,0,0),g,'black_concrete',(-1.45,lo-.12,-.08),(2.9,top_-lo+.84,.06),yaw=yw,vr=2))
            o.append(box(*P(0,0,0),g,'yellow_concrete',(-1.55,top_+.72,-.12),(3.1,.1,.16),yaw=yw,vr=2))
            o.append(text(*P(0,top_+.1,0),g,comp([('화물 리프트 호출','#ffd37f'),('층을 우클릭하면 발판이 내려옵니다','#9fb4c0')]),.72,face,vr=.8))
            for j,(k,(nr,nm,_)) in enumerate(up):
                y=top_-RH*(j+1);q=P(0,y,-.02)
                o.append(box(*q,g,'gray_concrete',(-wd/2,.02,0),(wd,RH-.04,.05),yaw=yw))
                o.append(box(*q,g,ACC[nr],(-wd/2,.02,0),(.14,RH-.04,.065),yaw=yw))
                o.append(text(*P(0,y+.055,.05),g,comp([(f'{nr}  {nm}','#ffffff')]),1.05,face))
                for u in (-.9,0,.9):o.append(click(*P(u,y,.1-.45),.9,RH,f'l{i}_0_{num(k)}',g))
            o.append(text(x_,top_+.98,z_-s*.04,g,comp([('▼ MMU 탑승 리프트 ▼','#ffd37f')]),1.3,face,vr=2,extra=',billboard:"vertical"'))
            o.append(text(*P(0,lo+.75,-.1),g,comp([('호출 버튼은','#9fb4c0'),('바깥쪽에 있습니다','#ffd37f')]),1.05,'north' if face=='south' else 'south',vr=.8))
            return o
        posts=[(x0+1,z0-1.7,'north'),(x1-1,z1+1.7,'south')]   # at opposite ends of the two long sides
        for n_,(x_,z_,f_) in enumerate(posts):fn(f'{F}/post_{n_}',callpost(x_,z_,f_))
        # the stand: the same board in the same place as on every deck, only there while the platform is down
        t=['mmu.gs'];h_=.32+RH*len(rows);sz=e_+.02;st_=[box(cx+u,0,sz,t,'polished_blackstone',(0,-1,0),(.1,h_+1.62,.1),vr=1) for u in (-1.5,1.4)]
        st_+=[box(cx,0,sz,t,'black_concrete',(-1.4,.22,0),(2.8,h_+.3,.06),vr=1),box(cx,0,sz,t,'lime_concrete',(-1.5,h_+.52,-.02),(3,.1,.12),vr=1)]
        fn(f'{F}/stand',st_+panel(0,0,cx,sz-.06,t))
        # ---- heights: walk down from the belly at a few points and keep the highest ground
        ray=lambda x,z,best:['scoreboard players set #n mmu.v 0',f'execute positioned ^{x-CX:g} ^17.5 ^{z:g} run function mmu:lift/ray',f'execute if score #n mmu.v < #{best} mmu.v run scoreboard players operation #{best} mmu.v = #n mmu.v']
        pts=[(x,z) for x in (x0,x0+3,(x0+x1)//2,x1-3,x1) for z in (z0,(z0+z1)//2,z1)];o=['scoreboard players set #best mmu.v 999','scoreboard players set #tree mmu.v 0']+[l for x,z in pts for l in ray(x,z,'best')]
        o+=[f'execute if score #best mmu.v matches {GMAX}.. run return run function mmu:{F}/noground','scoreboard players set #g mmu.v 17','scoreboard players operation #g mmu.v -= #best mmu.v','scoreboard players set #tree mmu.v 1']   # posts stand on the real ground, even under a tree
        for n_,(x_,z_,_) in enumerate(posts):
            o+=['scoreboard players set #best2 mmu.v 999']+[l for u in (-1,0,1) for l in ray(x_+u,round(z_),'best2')]+[f'execute if score #best2 mmu.v matches {GMAX}.. run scoreboard players operation #best2 mmu.v = #best mmu.v',f'scoreboard players set #p{n_} mmu.v 17',f'scoreboard players operation #p{n_} mmu.v -= #best2 mmu.v']
        same=' '.join(['if score @s mmu.gb = #g mmu.v']+[f'if score @s mmu.p{n_} = #p{n_} mmu.v' for n_ in range(len(posts))])
        fn(f'{F}/ground',o+['scoreboard players operation #id mmu.v = @s mmu.id','scoreboard players set #q mmu.v 0','execute as @e[type=block_display,tag=mmu.beam,distance=..300] if score @s mmu.id = #id mmu.v run scoreboard players set #q mmu.v 1',
             f'execute if score #q mmu.v matches 1 {same} run return 1',f'function mmu:{F}/post','return 1'])
        # the buttons of the first ground panel carry no group: they are found by what they do
        fn(f'{F}/ungp',['scoreboard players operation #id mmu.v = @s mmu.id','execute as @e[tag=mmu.gp,distance=..300] if score @s mmu.id = #id mmu.v run kill @s','execute as @e[tag=mmu.gs,distance=..300] if score @s mmu.id = #id mmu.v run kill @s']+
            [f'execute as @e[type=interaction,tag=mmu.a.l{i}_0_{num(k)},distance=..300] if score @s mmu.id = #id mmu.v run kill @s' for k in range(len(S))])
        fn(f'{F}/noground',[f'function mmu:{F}/ungp','return fail'])
        fn(f'{F}/post',[f'function mmu:{F}/ungp','scoreboard players operation @s mmu.gb = #g mmu.v']+[f'scoreboard players operation @s mmu.p{n_} = #p{n_} mmu.v' for n_ in range(len(posts))]+['scoreboard players operation @s mmu.gy = #g mmu.v','scoreboard players operation @s mmu.gy *= #100 mmu.v','scoreboard players remove @s mmu.gy 88',
            'execute store result storage mmu:l g int 1 run scoreboard players get #g mmu.v']+[f'execute store result storage mmu:l p{n_} int 1 run scoreboard players get #p{n_} mmu.v' for n_ in range(len(posts))]+['scoreboard players set #q mmu.v 24','scoreboard players operation #q mmu.v -= #g mmu.v','execute store result storage mmu:l h int 1 run scoreboard players get #q mmu.v',
            f'function mmu:{F}/post2 with storage mmu:l']+YAWS+ADOPT+[f'execute if score @s mmu.fl matches 0 run function mmu:{F}/resit'])
        fn(f'{F}/post2',[f'$execute positioned ~ ~$(g) ~ run function mmu:{F}/ring {{h:$(h)}}']+[f'$execute positioned ~ ~$(p{n_}) ~ run function mmu:{F}/post_{n_}' for n_ in range(len(posts))])
        fn(f'{F}/ring',[('$'+l.replace('scale:[0.12f,1f,0.12f]','scale:[0.12f,$(h).0f,0.12f]')) if 'mmu.beam' in l else l for l in ring])
        # the ground has changed under a waiting platform: put it down again at the new height
        fn(f'{F}/resit',[f'function mmu:{F}/gone','scoreboard players operation @s mmu.py = @s mmu.gy',f'function mmu:{F}/spawn',f'function mmu:{F}/land'])
        # ---- light and stand: yellow = keep out, the platform is coming or gone; green = it is down, step on
        mine=f'distance=..300] if score @s mmu.id = #id mmu.v run'
        lamp=lambda a,b:['scoreboard players operation #id mmu.v = @s mmu.id',f'execute as @e[type=block_display,tag=mmu.ring,{mine} data modify entity @s block_state.Name set value "minecraft:{a}"',f'execute as @e[type=block_display,tag=mmu.beam,{mine} data modify entity @s block_state.Name set value "minecraft:{b}"']
        fn(f'{F}/leave',lamp('yellow_concrete','yellow_stained_glass')+[f'execute as @e[tag=mmu.gs,{mine} kill @s'])
        fn(f'{F}/land',lamp('lime_concrete','lime_stained_glass')+[f'execute as @e[tag=mmu.gs,{mine} kill @s','execute store result storage mmu:l y double 0.01 run scoreboard players get @s mmu.gy',f'function mmu:{F}/land2 with storage mmu:l']+YAWS+ADOPT)
        fn(f'{F}/land2',[f'$execute positioned ~ ~$(y) ~ positioned ~ ~1 ~ run function mmu:{F}/stand'])
        # ---- call from the ground: the platform comes down first, then waits until somebody has stepped on
        near=f'execute positioned ^{cx-CX:g} ^ ^{cz:g} positioned ~-14 ~-{GMAX+1} ~-14 run title @a[dx=27,dy={GMAX+9},dz=27,tag=!mmu.rd] actionbar'   # everybody under the ship around the landing place
        dest=[f'execute if score @s mmu.nx matches {num(k)} run data modify storage mmu:l nx set value "{nr}  {nm}"' for k,(nr,nm,y) in enumerate(S) if y is not None]
        beep=lambda s_,v,p:f'execute as @a[tag=mmu.me] at @s run playsound minecraft:{s_} block @s ~ ~ ~ {v} {p}'
        fn(f'{F}/call',['scoreboard players set @s mmu.to 0','scoreboard players set @s mmu.fr 1',f'function mmu:{F}/go',beep('block.beacon.power_select',.6,1.3),'title @a[tag=mmu.me] actionbar {text:"리프트를 불렀습니다. 노란빛 밖에서 기다려 주세요.",color:"aqua"}'])
        fn(f'{F}/again',['scoreboard players operation @s mmu.nx = #to mmu.v',beep('block.note_block.hat',.7,1.4)])
        fn(f'{F}/hudg',['scoreboard players operation #m mmu.v = @s mmu.ti','scoreboard players operation #m mmu.v %= #4 mmu.v','execute unless score #m mmu.v matches 0 run return 0','scoreboard players operation #m mmu.v = @s mmu.py','scoreboard players operation #m mmu.v -= @s mmu.gy','scoreboard players operation #m mmu.v /= #100 mmu.v',
            f'{near} [{{text:"▼ ",color:"yellow",bold:true}},{{text:"리프트가 내려오는 중  ",color:"white",bold:false}},{{score:{{name:"#m",objective:"mmu.v"}},color:"aqua",bold:false}},{{text:"m",color:"aqua",bold:false}},{{text:"   노란빛 밖에서 기다려 주세요",color:"yellow",bold:false}}]'])
        fn(f'{F}/aboard',['tag @a remove mmu.ab']+[f'execute if score #par mmu.v matches {par} at {ROOT} positioned ~{-half(par)[0]/2+.3:g} ~-12 ~{-half(par)[1]/2+.3:g} run tag @a[gamemode=!spectator,dx={half(par)[0]-1.6:g},dy=14,dz={half(par)[1]-1.6:g}] add mmu.ab' for par in (0,1)])
        # pressed while standing on the platform: leave at once, as on the decks
        quick=[f'function mmu:{F}/aboard','execute if entity @a[tag=mmu.ab,tag=mmu.me] run scoreboard players set @s mmu.ti 6','tag @a remove mmu.ab']
        fn(f'{F}/board',['scoreboard players set @s mmu.st 3',f'scoreboard players set @s mmu.ti {CNT+PATIENCE}',f'execute unless entity {ROOT} run function mmu:{F}/resit']+quick)
        fn(f'{F}/hurry',[f'function mmu:{F}/aboard',f'execute if entity @a[tag=mmu.ab] unless entity @a[tag=mmu.ab,tag=mmu.me] run return run {deny("곧 출발합니다. 함께 타거나 잠시 뒤에 다시 불러 주세요.")}','scoreboard players operation @s mmu.nx = #to mmu.v',beep('block.note_block.hat',.7,1.4)]+quick)
        fn(f'{F}/idle',['scoreboard players set @s mmu.st 0','scoreboard players set @s mmu.nx -1','scoreboard players set @s mmu.ti 0'])
        fn(f'{F}/unboard',[f'function mmu:{F}/aboard',f'execute unless entity @a[tag=mmu.ab] run function mmu:{F}/idle','tag @a remove mmu.ab'])
        fn(f'{F}/wait',[f'function mmu:{F}/aboard','scoreboard players set #ab mmu.v 0','execute if entity @a[tag=mmu.ab] run scoreboard players set #ab mmu.v 1','tag @a remove mmu.ab',
            f'execute if score #ab mmu.v matches 1 if score @s mmu.ti matches {CNT+1}.. run function mmu:{F}/step',f'execute if score #ab mmu.v matches 0 if score @s mmu.ti matches ..{CNT} run scoreboard players set @s mmu.ti {CNT+PATIENCE}','scoreboard players remove @s mmu.ti 1',
            f'execute if score #ab mmu.v matches 0 if score @s mmu.ti matches ..{CNT} run return run function mmu:{F}/idle',f'function mmu:{F}/hudw','execute if score @s mmu.ti matches 1.. run return 0',
            'scoreboard players operation @s mmu.to = @s mmu.nx','scoreboard players set @s mmu.nx -1','scoreboard players set @s mmu.fr 0',f'function mmu:{F}/leave',f'function mmu:{F}/go'])
        fn(f'{F}/step',[f'scoreboard players set @s mmu.ti {CNT}',snd('block.note_block.pling',.6,1.5)])
        to_='{text:"  →  ",color:"gray",bold:false},{nbt:"nx",storage:"mmu:l",interpret:true,color:"aqua",bold:false}'
        fn(f'{F}/hudw',['scoreboard players operation #m mmu.v = @s mmu.ti','scoreboard players operation #m mmu.v %= #4 mmu.v','execute unless score #m mmu.v matches 0 run return 0']+dest+['scoreboard players operation #sec mmu.v = @s mmu.ti','scoreboard players add #sec mmu.v 19','scoreboard players operation #sec mmu.v /= #20 mmu.v',
            f'execute if score #ab mmu.v matches 0 {near[8:]} [{{text:"발판에 올라타세요",color:"green",bold:true}},{to_}]',
            f'execute if score #ab mmu.v matches 1 {near[8:]} [{{score:{{name:"#sec",objective:"mmu.v"}},color:"yellow",bold:true}},{{text:"초 뒤 출발",color:"yellow",bold:false}},{to_}]'])
        # a ship whose ground station is older than this one gets the new one in place
        fn(f'{F}/regp',['scoreboard players set #r mmu.v 1','scoreboard players set @s mmu.gb -9999',f'function mmu:{F}/ground'])
    for k in range(len(S)):
        for j in range(len(S)):fn(f'act/l{i}_{num(k)}_{num(j)}',[f'scoreboard players set #fr mmu.v {num(k)}',f'scoreboard players set #to mmu.v {num(j)}',f'execute as @e[type=marker,tag=mmu.lc{i},distance=..300] if score @s mmu.id = #id mmu.v at @s run return run function mmu:{F}/req'])
    print('lift',i,'platform parts',len(ps),'panel parts',len(out))
# ---- shared pieces
fn('lift/ctx',['scoreboard players operation #id mmu.v = @s mmu.id','scoreboard players operation #par mmu.v = @s mmu.v','scoreboard players operation #par mmu.v %= #2 mmu.v','scoreboard players operation #li mmu.v = @s mmu.li',
    'scoreboard players set #sg mmu.v 1','execute if score @s mmu.tg < @s mmu.py run scoreboard players set #sg mmu.v -1',
    'execute store result score #by mmu.w run data get entity @s Pos[1] 100','scoreboard players operation #by mmu.w += @s mmu.py','scoreboard players add #by mmu.w 100','tag @e[type=block_display,tag=mmu.cur] remove mmu.cur']+
    [f'execute if score #li mmu.v matches {q["id"]} as @e[type=block_display,tag={MV(q["id"])},distance=..300] if score @s mmu.id = #id mmu.v run tag @s add mmu.cur' for q in LIFTS])
fn('lift/ray',[f'execute if score #n mmu.v matches {GMAX}.. run return 0','execute if block ~ ~-1 ~ #mmu:liquid run return 0','execute unless block ~ ~-1 ~ #minecraft:replaceable unless function mmu:lift/leafy run return 0','scoreboard players add #n mmu.v 1','execute positioned ~ ~-1 ~ run function mmu:lift/ray'])
fn('lift/leafy',['execute if score #tree mmu.v matches 0 run return fail','execute if block ~ ~-1 ~ #minecraft:leaves run return 1','execute if block ~ ~-1 ~ #minecraft:logs run return 1','return fail'])
fn('lift/mount',['execute if entity @s[type=player,gamemode=spectator] run return 0','execute on vehicle run return 0','scoreboard players add #seat mmu.v 1','execute at @s summon block_display run function mmu:lift/seat','execute unless entity @s[type=player] run tag @e[type=block_display,tag=mmu.sn] add mmu.nl',
    'scoreboard players operation @s mmu.rs = #seat mmu.v','tag @s add mmu.rd','ride @s mount @e[type=block_display,tag=mmu.sn,limit=1]','tag @e[type=block_display,tag=mmu.sn] remove mmu.sn'])
fn('lift/seat',['data merge entity @s {Tags:["mmu.part","mmu.seat","mmu.sn","mmu.cur"],teleport_duration:2,view_range:4f}','scoreboard players operation @s mmu.id = #id mmu.v','scoreboard players operation @s mmu.rs = #seat mmu.v','scoreboard players set @s mmu.ti 0','scoreboard players operation #y mmu.w = #by mmu.w','scoreboard players add #y mmu.w 60','execute store result entity @s Pos[1] double 0.01 run scoreboard players get #y mmu.w']+
    [f'execute if score #li mmu.v matches {q["id"]} run tag @s add {MV(q["id"])}' for q in LIFTS])
# animals and carts sit at other heights than players: measure once and line their feet up with the floor
fn('lift/level',['scoreboard players add @s mmu.ti 1','execute if score @s mmu.ti matches ..2 run return 0','tag @s remove mmu.nl','scoreboard players operation #ry mmu.w = #by mmu.w','execute on passengers store result score #ry mmu.w run data get entity @s Pos[1] 100','execute store result score #sy mmu.w run data get entity @s Pos[1] 100',
    'scoreboard players operation #sy mmu.w -= #ry mmu.w','execute unless score #sy mmu.w matches -400..400 run return 0','scoreboard players operation #sy mmu.w += #by mmu.w','scoreboard players add #sy mmu.w 2','execute store result entity @s Pos[1] double 0.01 run scoreboard players get #sy mmu.w'])
# nobody can sneak off in the shaft: riders go back on their carrier, carriers of players who left are dropped
fn('lift/keep',[f'tag @e[{CUR},tag=mmu.seat] add mmu.empty',f'execute as @e[{CUR},tag=mmu.empty] on passengers on vehicle run tag @s remove mmu.empty',f'execute as @e[{CUR},tag=mmu.empty] at @s run function mmu:lift/back'])
fn('lift/back',['tag @s remove mmu.empty','scoreboard players operation #q mmu.v = @s mmu.rs','execute as @e[tag=mmu.rd,distance=..64] if score @s mmu.rs = #q mmu.v run tag @s add mmu.rb','execute unless entity @e[tag=mmu.rb,distance=..64] run return run kill @s','ride @e[tag=mmu.rb,limit=1,distance=..64] mount @s','tag @e[tag=mmu.rb] remove mmu.rb'])
fn('lift/off',['ride @s dismount','$tp @s ~ $(fy) ~','tag @s remove mmu.rd','tag @s add mmu.off','scoreboard players reset @s mmu.rs'])
# somebody who logged out in mid-ride comes back on a stray carrier: set them down in the lift bay of the nearest ship
fn('lift/stray',['execute on vehicle if entity @s[type=block_display,tag=mmu.seat] run tag @s add mmu.dead','execute on vehicle if entity @s[tag=mmu.dead] run scoreboard players set #q mmu.v 1','ride @s dismount','kill @e[type=block_display,tag=mmu.dead]','tag @s remove mmu.rd','scoreboard players reset @s mmu.rs','tag @s add mmu.lost',
    'execute as @e[type=marker,tag=mmu.lc1,distance=..400,sort=nearest,limit=1] at @s positioned ^ ^32.1 ^6 run tp @a[tag=mmu.lost] ~ ~ ~','tag @s remove mmu.lost'])
fn('lift/tick',[f'execute if entity @s[tag=mmu.lc{q["id"]}] run return run function mmu:lift/{q["id"]}/tick' for q in LIFTS])
fn('lift/create',[f'summon marker ~ ~ ~ {{Tags:["mmu.part","mmu.new","mmu.lc","mmu.lc{q["id"]}"]}}' for q in LIFTS]+[f'scoreboard players set @e[type=marker,tag=mmu.new,tag=mmu.lc{q["id"]}] mmu.li {q["id"]}' for q in LIFTS]+
    ['execute as @e[type=marker,tag=mmu.new,tag=mmu.lc] run function mmu:lift/zero','scoreboard players operation @e[type=marker,tag=mmu.new,tag=mmu.lc] mmu.v = @s mmu.v']+[f'function mmu:lift/{q["id"]}/panels' for q in LIFTS])
fn('lift/zero',[f'scoreboard players set @s {o} {v}' for o,v in (('mmu.st',0),('mmu.fl',1),('mmu.gb',-9999),('mmu.gy',0),('mmu.nx',-1),('mmu.py',0),('mmu.tg',0),('mmu.vs',0),('mmu.ti',0),('mmu.fr',1),('mmu.to',1))])
fn('lift/regp',['execute unless entity @a[distance=..120] run return 0']+[f'execute positioned ^{x_} ^ ^{z_} unless loaded ~ ~ ~ run return 0' for x_ in (-9,9) for z_ in (-3,15)]+
    ['scoreboard players set #r mmu.v 0','execute as @e[type=marker,tag=mmu.lc1,distance=..1] if score @s mmu.id = #id mmu.v if score @s mmu.st matches 0 at @s run function mmu:lift/1/regp','execute if score #r mmu.v matches 0 run return 0','scoreboard players operation #id mmu.v = @s mmu.id','tag @s add mmu.g3',
     say('@a[distance=..250]','지상 승강장이 바뀌었습니다. 노란빛 바깥의 버튼판에서 층을 우클릭하고, 발판이 내려오면 올라타세요.')])
fn('lift/create2',['scoreboard players operation #id mmu.v = @s mmu.id','execute as @e[type=marker,tag=mmu.lc1,distance=..1] if score @s mmu.id = #id mmu.v at @s run function mmu:lift/1/ground'])
w('data/mmu/tags/block/liquid.json',{'values':['minecraft:water','minecraft:lava']})
w('data/mmu/tags/entity_type/fixed.json',{'values':['minecraft:'+e for e in('block_display','item_display','text_display','interaction','marker','item_frame','glow_item_frame','painting','leash_knot','lightning_bolt','area_effect_cloud','fishing_bobber')]})
LIFT_OBJ=['mmu.p0','mmu.p1','mmu.st','mmu.fl','mmu.fr','mmu.to','mmu.nx','mmu.py','mmu.tg','mmu.vs','mmu.ti','mmu.gy','mmu.gb','mmu.li','mmu.rs','mmu.w']

"""Live monitors of the bridge, touch buttons, hologram tables and the small animated extras."""
from pk import *
from scipy import ndimage as nd
f=FL['H']
T=lambda t,c='#ffffff':f'{{text:"{esc(t)}",color:"{c}"}}'
SC=lambda n,c='#ffffff':f'{{score:{{name:"#{n}",objective:"mmu.v"}},color:"{c}"}}'
NB=lambda p,c='#ffffff',i=False:f'{{nbt:"{p}",storage:"mmu:hud",color:"{c}"'+',interpret:true'+'}'
SEL=lambda s,c='#ffffff':f'{{selector:"{s}",color:"{c}"}}'
def L(*lines):                                # lines -> component list
    o=['""']
    for i,l in enumerate(lines):
        if i:o.append('"\\n"')
        o+=l if isinstance(l,list) else [l]
    return '['+','.join(o)+']'
GY,CY,GO,GR,DK='#9fb4c0','#7fe8ff','#ffd37f','#8dff9a','#2f6f86'
LIVE={}                                       # tag -> component list that is written again and again
BAR=lambda k,c:[NB(f'b.{k}.a',c),NB(f'b.{k}.b','#24313a')]
_text=text
def text(*a,**k):return _text(*a,**{'cull':(16,10),**k})   # their contents change, so one generous size for all
# ================================================================ main viewer: x=167.5, 15 wide, 10 high
VX=167.5;out=[]
V=lambda u,v,d=.03:(VX+d,72-v,7.5-u)
def vt(tag,u,v,s,comp_,align='center',w_=600,d=.03):
    if tag:LIVE[tag]=comp_
    out.append(text(*V(u,v,d),['mmu.scr']+([tag] if tag else []),comp_,s,'east',align,w_,vr=.6))
def vb(u,v,wd,h,bl,tg=[],d=.012,t=.01,**k):out.append(box(*V(u,v,d),tg,bl,(0,-h,-t/2),(wd,h,t),yaw=FACE['east'],vr=.6,**k))
SEP='─'*12;TS=1.3;COLW=12*9*.025*TS                 # rule of a column: 12 characters of 9 pixels
def column(tag,u,v,title,lines,s=TS):
    """left-aligned block whose first rule keeps the width constant; v = top"""
    n=len(lines)+2;vt(tag,u+COLW/2,v+n*.25*s,s,L([T(title,GO)],[T(SEP,DK)],*lines),'left')
MC,MR,CELL=40,34,.17;MTOP=1.32;MS=CELL/(9*.025);MW,MH=MC*CELL,MR*CELL;MU=7.5-MW/2
vt(None,7.5,.92,2.1,L([T('MMU 종합 상황판',CY)]))
vt('mmu.h1',2.1,.86,1.55,L([NB('hh',GO),T(':',GO),NB('mm',GO),T('  '),NB('wx','#ffffff',True)]))
vt('mmu.h2',12.9,.86,1.55,L([NB('al','#ffffff',True)]))
for u,v,wd,h in ((.3,1.05,14.4,.03),(MU-.08,MTOP-.08,MW+.16,.03),(MU-.08,MTOP+MH+.05,MW+.16,.03),(MU-.08,MTOP-.08,.03,MH+.16),(MU+MW+.05,MTOP-.08,.03,MH+.16)):vb(u,v,wd,h,'cyan_concrete')
column('mmu.c_nav',.3,1.25,'항법',[
 [T('뱃머리  ',GY),NB('dir')],[T('좌표  ',GY),SC('px'),T(', '),SC('pz')],[T('선체 바닥  ',GY),T('Y '),SC('hy')],[T('지상고  ',GY),SC('agl'),T(' m')],
 [T('지역  ',GY),NB('biome','#ffffff',True)],[T('달  ',GY),NB('moon')]])
column('mmu.c_ship',.3,4.02,'함선 상태',[
 [T('선체  ',GY),SC('hull',GR),T('%  ',GR),NB('hs','#ffffff',True)],[T('주 엔진  ',GY),NB('eng','#ffffff',True)],[T('반응로  ',GY),SC('rx'),T('%  '),SC('temp'),T(' K')],[T('선수 터빈  ',GY),SC('rpm'),T(' rpm')],
 [T('배터리  ',GY),SC('bat'),T('%  '),T('물 ',GY),SC('water'),T(' t')],[T('열린 문  ',GY),SC('dop',CY),T(' / '+str(len(parts['doors'])),GY)]])
column('mmu.c_lift',.3,6.79,'리프트',[
 [T('화물  ',GY),NB('l1')],[T('화물창  ',GY),NB('l2')],[T('조종석  ',GY),NB('l3')]])
RU=14.7-COLW
column('mmu.c_crew',RU,1.25,'승무원',[[NB(f'c{k}',CY),T('  '),SEL(f'@a[tag=mmu.c{k},limit=1]')] for k in range(1,6)])
column('mmu.c_near',RU,3.7,'주변 탐지  150 m',[
 [T('적대 생물  ',GY),SC('hos','#ff8a7a')],[T('동물·주민  ',GY),SC('ani',GR)],[T('위협  ',GY),SEL('@e[tag=mmu.thr,limit=1]','#ff8a7a')],[T('거리  ',GY),NB('thr','#ffffff')]])
column('mmu.c_log',RU,5.83,'함내 기록',[[NB(f'log[{k}]','#ffffff',True)] for k in range(6)])
CREW,FOE='#27d3ff','#ff3b30'
vt(None,7.5,7.6,1.0,L([T('지형 스캔',CY),T('  위쪽이 북  ',GY),T('■',CREW),T(' 승무원  ',GY),T('■',FOE),T(' 위협',GY)]))
out.append(text(*V(MU+MW-.75,MTOP+.34,.07),['mmu.scr','mmu.h3'],L([T('한 칸 ',GY),SC('zm'),T(' m')]),.95,'east','center',600,bg=-16777216,vr=.6));LIVE['mmu.h3']=L([T('한 칸 ',GY),SC('zm'),T(' m')])
bars=[('hull','선체 ',GR),('rx','반응로',GO),('eng','추진력',CY),('bat','배터리','#c9a7ff')]
vt('mmu.h4',7.5,8.42,1.22,L(*[[T(a_+' ',GY)]+BAR(k1,c1)+[T('   '),T(b_+' ',GY)]+BAR(k2,c2) for (k1,a_,c1),(k2,b_,c2) in ((bars[0],bars[1]),(bars[2],bars[3]))]))
# ---- terrain map: one text line per row, one solid block character per cell
for k in range(MR):out.append(text(*V(7.5,MTOP+CELL*(k+1)-.02),['mmu.scr',f'mmu.mr{k}'],'""',MS,'east','center',2000,vr=.6))
vb(MU,MTOP,MW,.03,'lime_concrete',['mmu.scan1'],d=.05,extra=',interpolation_duration:2')
NDOT=20;DS=.75                                # dots: a coloured square on a black tile, readable on any terrain
for k in range(NDOT):out.append(text(*V(7.5,MTOP+MH/2+.125*DS,.06),['mmu.md','mmu.dot',f'mmu.dn{k}'],L([T('█',CREW if k<8 else FOE)]),DS,'east','center',60,bg=-16777216,vr=.6,extra=',interpolation_duration:4').replace('translation:[0f,0f,0f]','translation:[0f,0f,-0.4f]'))
# ================================================================ engineering wall (aft) and side stations
def side_panel(x,y,z,face,tag,title,lines,s,sep):
    LIVE[tag]=L([T(title,GO)],[T('─'*sep,DK)],*lines);out.append(text(x,y,z,['mmu.scr',tag],LIVE[tag],s,face,'left',600,vr=.5))
side_panel(178.47,f+2.42,10.5,'west','mmu.c_eng','동력실',[
 [T('반응로 ',GY)]+BAR('rx',GO),[T('추진력 ',GY)]+BAR('eng',CY),[T('배터리 ',GY)]+BAR('bat','#c9a7ff'),[T('노심 온도  ',GY),SC('temp'),T(' K')],[T('냉각 유량  ',GY),SC('flow'),T(' L/s')],[T('터빈  ',GY),SC('rpm'),T(' rpm')],[T('보조 추진기  ',GY),SC('aux'),T('%')]],1.4,11)
DN=[('6F','전망 조종석'),('5F','조종실'),('4F','객실'),('3F','주 갑판'),('2F','기관'),('1F','화물창')]
side_panel(178.47,f+2.42,-10.5,'west','mmu.c_deck','갑판별 인원',[[T(f'{a_} {b_}  ',GY),SC(f'dk{6-k}',CY),T('명')] for k,(a_,b_) in enumerate(DN)]+[[T('합계  ',GY),SC('crew'),T('명')]],1.4,11)
SEC=[('함수','좌현'),('함수','우현'),('전방','좌현'),('전방','우현'),('후방','좌현'),('후방','우현'),('함미','좌현'),('함미','우현')]
for z in (15.47,-15.47):                       # screens on the light side walls get their own dark backing and frame
    q=1 if z<0 else -1;ya=FACE['south' if z<0 else 'north']
    out.append(box(173.5,f+2.62,z,[],'black_concrete',(-2.05,0,-.02),(4.1,3.2,.03),yaw=ya,vr=.5))
    for a_,b_,wd,h in ((-2.05,0,4.1,.05),(-2.05,3.15,4.1,.05),(-2.05,0,.05,3.2),(2.0,0,.05,3.2)):out.append(box(173.5,f+2.62,z,[],'cyan_concrete',(a_,b_,-.02),(wd,h,.05),yaw=ya,vr=.5))
side_panel(173.5,f+2.76,15.41,'north','mmu.c_dmg','손상 통제',[[T(f'{a_} {b_}   ',GY),NB(f's{k}','#ffffff',True)] for k,(a_,b_) in enumerate(SEC)],1.18,14)
side_panel(173.5,f+2.76,-15.41,'south','mmu.c_sky','기상·천문',[
 [T('시각   ',GY),NB('hh'),T(':'),NB('mm')],[T('날씨   ',GY),NB('wx','#ffffff',True)],[T('달     ',GY),NB('moon')],[T('지역   ',GY),NB('biome','#ffffff',True)],[T('장거리 센서 ',GY),SC('sig'),T('%')],[T('통신   ',GY),T('전 채널 정상',GR)],[T('해돋이까지  ',GY),SC('dawn'),T('시간')]],1.18,14)
# ================================================================ touch buttons on the helm consoles
BTN=[(5,'eng','주 엔진','cyan_concrete'),(4,'zin','지도 확대','light_blue_concrete'),(3,'zout','지도 축소','light_blue_concrete'),(2,'red','적색경보','red_concrete'),(-2,'call','승무원 호출','yellow_concrete'),(-3,'flare','신호탄','orange_concrete')]
for z,act,tx,col in BTN:
    out.append(box(170.09,f+2.3,z,['mmu.scr'],'black_concrete',(-.46,0,0),(.92,.5,.05),yaw=FACE['east']));out.append(box(170.09,f+2.3,z,['mmu.scr'],col,(-.46,0,0),(.92,.07,.07),yaw=FACE['east']))
    out.append(text(170.17,f+2.47,z,['mmu.scr'],L([T(tx)]),.62,'east'));out.append(click(170.2-.46,f+2.2,z,.94,.7,act))
out.append(text(170.17,f+2.84,0,['mmu.scr'],L([T('◀ 버튼을 우클릭하세요 ▶','#9fe8ff')]),.55,'east'))
# ================================================================ hologram tables
Sn=SOL.copy()
def boxes_of(c_,thr,ncol=None,colour=None,split=None):
    """greedy boxes of the coarse hull: [(x0,x1,y0,y1,z0,z1,colour,section)] in blocks"""
    pad=[(0,(-n)%c_) for n in (L_0,H)]+[(0,0)];q=np.pad(Sn,pad);z0=(W%c_)//2;q=q[:,:,z0:z0+(W-z0)//c_*c_]
    X_,Y_,Z_=(n//c_ for n in q.shape);Q=q.reshape(X_,c_,Y_,c_,Z_,c_).mean((1,3,5))>thr;lab=np.zeros(Q.shape,int)
    if colour is not None:lab=colour(c_,z0,Q)
    if split is not None:lab=lab*16+split(c_,z0,Q.shape)
    res=[]
    for v in np.unique(lab[Q]):
        rem=Q&(lab==v)
        while rem.any():
            bst=None
            for x,y,z in np.argwhere(rem):
                x1=x
                while x1<X_ and rem[x1,y,z]:x1+=1
                z1=z
                while z1<Z_ and rem[x:x1,y,z1].all():z1+=1
                y1=y
                while y1<Y_ and rem[x:x1,y1,z:z1].all():y1+=1
                n=(x1-x)*(y1-y)*(z1-z)
                if bst is None or n>bst[0]:bst=(n,x,x1,y,y1,z,z1)
            _,x,x1,y,y1,z,z1=bst;rem[x:x1,y:y1,z:z1]=0;res.append((x*c_,x1*c_,y*c_,y1*c_,z*c_+z0,z1*c_+z0,int(v)))
    return res
L_0=A.shape[0];MX,MY,MZ=128,47,C                 # centre of the ship
sec=lambda c_,z0,sh:np.broadcast_to((np.clip(np.arange(sh[0])*c_//64,0,3)*2)[:,None,None]+((np.arange(sh[2])*c_+z0+c_/2)<C)[None,None,:].astype(int),sh)
hol=boxes_of(8,.3,split=sec);HT=(174,f+3.05,8);HK=1/60
for x0,x1,y0,y1,z0,z1,v in hol:
    e=.4;out.append(box(*HT,['mmu.hs',f'mmu.hs{v%16}'],'light_blue_stained_glass',((x0-MX+e)*HK,(y0-MY+e)*HK,(z0-MZ+e)*HK),((x1-x0-2*e)*HK,(y1-y0-2*e)*HK,(z1-z0-2*e)*HK),vr=.4))
out.append(box(*HT,['mmu.hscan'],'white_stained_glass',(-2.15,-.75,-1.05),(.03,1.5,2.1),vr=.4,extra=',interpolation_duration:60'))
for a_ in (0,90,180,270):out.append(box(174,f+2,8,[],'cyan_concrete',(-1.45,.01,1.38),(2.9,.04,.07),yaw=a_,vr=.4))
out.append(text(174,f+4.05,8,['mmu.scr'],L([T('선체 손상 홀로그램',CY)]),.7,'west'));out.append(text(174,f+4.05,8,['mmu.scr'],L([T('선체 손상 홀로그램',CY)]),.7,'east'))
RT=(174,f+2.03,-8);RK=1.35/96
out.append(box(*RT,[],'black_concrete',(-1.45,-.02,-1.45),(2.9,.03,2.9),vr=.4))
for k,r_ in enumerate((1.4,.95,.5)):
    for a_ in (0,45,90,135,180,225,270,315):
        wd=2*r_*math.tan(math.pi/8);out.append(box(*RT,[],'lime_concrete' if k==0 else 'green_concrete',(-wd/2,.012,r_-.02),(wd,.012,.03),yaw=a_,vr=.4))
for s_ in ((2.8,.03),(.03,2.8)):out.append(box(*RT,[],'green_concrete',(-s_[0]/2,.012,-s_[1]/2),(s_[0],.01,s_[1]),vr=.4))
out.append(box(*RT,['mmu.sweep'],'lime_stained_glass',(-.03,.02,0),(.06,.5,1.4),vr=.4,extra=',teleport_duration:4'))
out.append(text(174,f+3.1,-8,['mmu.scr'],L([T('근접 레이더  96 m',GR)]),.7,'west'));out.append(text(174,f+3.1,-8,['mmu.scr'],L([T('근접 레이더  96 m',GR)]),.7,'east'))
abs_=[]                                       # dots keep the world's axes, so their offsets are plain world offsets
for k in range(NDOT):abs_.append(box(*RT,['mmu.rd3','mmu.dot',f'mmu.dn{k}','mmu.flat'],'white_concrete' if k<8 else 'red_concrete',(0,-.8,0),(.08,.08,.08),vr=.4,extra=',interpolation_duration:4'))
for k in range(8):abs_.append(box(*HT,['mmu.hd3','mmu.dot',f'mmu.dn{k}','mmu.flat'],'lime_concrete',(0,-1.5,0),(.09,.09,.09),vr=.4,extra=',interpolation_duration:4'))
out+=abs_
# red alert: lamps over the section doors, strips in the bridge
red=[]
for d_ in parts['doors']:
    if d_['kind'] in('section','blast','cockpit'):red.append(((d_['x'],d_['y']+d_['h'],d_['z']),(-.52,-.02,-.52),(1.04,1.04,1.04)))
for z in (-8,8):red.append(((167,f+1,z),(-.03,0,-.52),(.56,12,1.04)))
for z in (-15.46,15.46):red.append(((173.5,f+6.2,z),(-4,0,-.05),(8,.16,.1)))
for p,t,s_ in red:out.append(box(*p,['mmu.red'],'redstone_block',t,(0,0,0),vr=1,extra=',interpolation_duration:5',cull=extent(t,s_)).replace('"mmu.red"',f'"mmu.red","mmu.rs{red.index((p,t,s_))}"'))
fn('mon/create1',['summon marker ~ ~ ~ {Tags:'+tags(P_+['mmu.probe'])+'}']+out[:len(out)//2]);fn('mon/create2',out[len(out)//2:])
print('viewer and tables',len(out),'hologram boxes',len(hol),'alert lamps',len(red))
# ================================================================ data: clock, weather, place, crew, contacts, hull
R20='execute as @e[type=text_display,tag={t},distance=..200] if score @s mmu.id = #id mmu.v run data modify entity @s text set value {c}'
put=lambda *ts:[R20.format(t=t,c=LIVE[t]) for t in ts]
MOON=['보름달','하현망','하현달','그믐달','삭','초승달','상현달','상현망']
fn('mon/clock',['scoreboard players set #tod mmu.v 6000','execute store result score #tod mmu.v run time query time','scoreboard players operation #day mmu.v = #tod mmu.v','scoreboard players operation #day mmu.v /= #24000 mmu.v','scoreboard players operation #day mmu.v %= #8 mmu.v','scoreboard players operation #tod mmu.v %= #24000 mmu.v',
  'scoreboard players operation #hh mmu.v = #tod mmu.v','scoreboard players operation #mm mmu.v = #tod mmu.v','scoreboard players operation #hh mmu.v /= #1000 mmu.v','scoreboard players add #hh mmu.v 6','scoreboard players operation #hh mmu.v %= #24 mmu.v','scoreboard players operation #mm mmu.v %= #1000 mmu.v','scoreboard players operation #mm mmu.v *= #60 mmu.v','scoreboard players operation #mm mmu.v /= #1000 mmu.v',
  'scoreboard players set #dawn mmu.v 30','scoreboard players operation #dawn mmu.v -= #hh mmu.v','scoreboard players operation #dawn mmu.v %= #24 mmu.v',
  'execute store result storage mmu:hud h int 1 run scoreboard players get #hh mmu.v','execute store result storage mmu:hud m int 1 run scoreboard players get #mm mmu.v','function mmu:mon/two with storage mmu:hud',
  'execute if score #hh mmu.v matches ..9 run function mmu:mon/twoh with storage mmu:hud','execute if score #mm mmu.v matches ..9 run function mmu:mon/twom with storage mmu:hud']+[f'execute if score #day mmu.v matches {k} run data modify storage mmu:hud moon set value "{n}"' for k,n in enumerate(MOON)]+
  ['data modify storage mmu:hud wx set value {text:"맑음",color:"#ffe08a"}','execute if predicate mmu:rain run data modify storage mmu:hud wx set value {text:"비",color:"#8ab8ff"}','execute if predicate mmu:thunder run data modify storage mmu:hud wx set value {text:"뇌우",color:"#c9a7ff"}'])
fn('mon/two',['$data modify storage mmu:hud hh set value "$(h)"','$data modify storage mmu:hud mm set value "$(m)"']);fn('mon/twoh',['$data modify storage mmu:hud hh set value "0$(h)"']);fn('mon/twom',['$data modify storage mmu:hud mm set value "0$(m)"'])
w('data/mmu/predicate/rain.json',{'condition':'minecraft:weather_check','raining':True});w('data/mmu/predicate/thunder.json',{'condition':'minecraft:weather_check','raining':True,'thundering':True})
rnd=lambda n,a,b_:f'execute store result score #{n} mmu.v run random value {a}..{b_}'
fn('mon/num',[rnd('rx',79,84),rnd('temp',4180,4240),rnd('rpm',2380,2420),rnd('bat',93,97),rnd('water',46,48),rnd('flow',312,328),rnd('aux',4,7),rnd('sig',88,99),rnd('load',34,61),'scoreboard players add #lab mmu.v 1','execute unless score #lab mmu.v matches 0..100 run scoreboard players set #lab mmu.v 0','scoreboard players set #pw mmu.v 62']+
  ['execute if entity @s[tag=mmu.eoff] run function mmu:mon/numoff'])
fn('mon/numoff',[rnd('rx',21,24),rnd('temp',1450,1480),'scoreboard players set #rpm mmu.v 0','scoreboard players set #pw mmu.v 0',rnd('flow',80,86),'scoreboard players set #aux mmu.v 0'])
NC=14
def bar(k,src):return [f'scoreboard players operation #q mmu.v = #{src} mmu.v',f'scoreboard players operation #q mmu.v *= #{NC} mmu.v','scoreboard players add #q mmu.v 50','scoreboard players operation #q mmu.v /= #100 mmu.v']+[f'execute if score #q mmu.v matches {n} run data modify storage mmu:hud b.{k} set value {{a:"{"▌"*n}",b:"{"▌"*(NC-n)}"}}' for n in range(NC+1)]
fn('mon/bars',bar('hull','hull')+bar('rx','rx')+bar('eng','pw')+bar('bat','bat'))
DIRN=['서쪽','북쪽','동쪽','남쪽']
fn('mon/nav',[f'execute if score @s mmu.v matches {r} run data modify storage mmu:hud dir set value "{DIRN[r]}"' for r in range(4)]+['execute store result score #px mmu.v run data get entity @s Pos[0]','execute store result score #pz mmu.v run data get entity @s Pos[2]','execute store result score #hy mmu.v run data get entity @s Pos[1]','scoreboard players operation #agl mmu.v = #hy mmu.v','scoreboard players add #agl mmu.v 19','execute store result score #q mmu.v run data get entity @s data.gy','scoreboard players operation #agl mmu.v -= #q mmu.v','scoreboard players add #hy mmu.v 19',
  'data modify storage mmu:hud biome set from entity @s data.biome','data modify storage mmu:hud log set from entity @s data.log',
  'data modify storage mmu:hud eng set value {text:"가동 중",color:"#8dff9a"}','execute if entity @s[tag=mmu.eoff] run data modify storage mmu:hud eng set value {text:"정지",color:"#ffb27a"}',
  'data modify storage mmu:hud al set value {text:"경보 없음",color:"#8dff9a"}','execute if score #hull mmu.v matches ..99 run data modify storage mmu:hud al set value {text:"선체 손상",color:"#ffb27a"}','execute if entity @s[tag=mmu.alert] run data modify storage mmu:hud al set value {text:"적색경보",color:"#ff4a3a",bold:true}',
  'scoreboard players set #zm mmu.v 2','execute if score @s mmu.zm matches 1 run scoreboard players set #zm mmu.v 4','execute if score @s mmu.zm matches 2 run scoreboard players set #zm mmu.v 8','execute if score @s mmu.zm matches 3 run scoreboard players set #zm mmu.v 16',
  'execute store result score #dop mmu.v if entity @e[type=marker,tag=mmu.door,tag=mmu.open,distance=..200]'])
fn('mon/lifts',[l for i in (1,2,3) for l in (f'execute as @e[type=marker,tag=mmu.lc{i},distance=..1] if score @s mmu.id = #id mmu.v run function mmu:mon/lift{i}',)])
for i,b0,ns in ((1,0,['지상','2F','3F','4F','5F']),(2,1,['1F','2F']),(3,1,['5F','6F'])):
    fn(f'mon/lift{i}',[f'execute if score @s mmu.st matches 0 if score @s mmu.fl matches {k+b0} run data modify storage mmu:hud l{i} set value "{n}  대기"' for k,n in enumerate(ns)]+[f'execute if score @s mmu.st matches 1..2 if score @s mmu.to matches {k+b0} run data modify storage mmu:hud l{i} set value "{n}  이동 중"' for k,n in enumerate(ns)]+[f'execute if score @s mmu.st matches 3 run data modify storage mmu:hud l{i} set value "지상  탑승 중"'])
# crew: everybody inside the box around the hull
bx=[]
for r in range(4):
    a_,c_=corner(r,0,L_0-1,0,W-1);dx,dz=(L_0-1,W-1) if r%2==0 else (W-1,L_0-1);bx.append(f'execute if score @s mmu.v matches {r} positioned ~{a_-.5:g} ~20 ~{c_-.5:g} run tag @a[dx={dx},dy=64,dz={dz},gamemode=!spectator] add mmu.in')
fn('mon/who',['tag @a[tag=mmu.in] remove mmu.in']+bx)
fn('mon/crew',['function mmu:mon/who','execute store result score #sy mmu.v run data get entity @s Pos[1]','scoreboard players set #crew mmu.v 0']+[f'scoreboard players set #dk{k} mmu.v 0' for k in range(1,7)]+[f'tag @a[tag=mmu.c{k}] remove mmu.c{k}' for k in range(1,9)]+[f'data modify storage mmu:hud c{k} set value ""' for k in range(1,9)]+['execute as @a[tag=mmu.in] run function mmu:mon/crew1'])
rng=[(1,-99,29,'1F'),(2,30,38,'2F'),(3,39,47,'3F'),(4,48,58,'4F'),(5,59,72,'5F'),(6,73,999,'6F')]
fn('mon/crew1',['scoreboard players add #crew mmu.v 1','execute store result score #y mmu.v run data get entity @s Pos[1]','scoreboard players operation #y mmu.v -= #sy mmu.v']+[f'execute if score #y mmu.v matches {a_}..{b_} run scoreboard players add #dk{k} mmu.v 1' for k,a_,b_,_ in rng]+['execute if score #crew mmu.v matches 9.. run return 0','execute store result storage mmu:hud n int 1 run scoreboard players get #crew mmu.v','execute store result storage mmu:hud hp int 1 run data get entity @s Health']+[f'execute if score #y mmu.v matches {a_}..{b_} run data modify storage mmu:hud fl set value "{n}"' for _,a_,b_,n in rng]+['function mmu:mon/crew2 with storage mmu:hud'])
fn('mon/crew2',['$tag @s add mmu.c$(n)','$data modify storage mmu:hud c$(n) set value "$(fl)  ♥$(hp)"'])
MID=f'positioned ^{MX-CX} ^{MY} ^'
HOST=['blaze','bogged','breeze','camel_husk','cave_spider','creaking','creeper','drowned','elder_guardian','ender_dragon','endermite','evoker','ghast','guardian','hoglin','husk','illusioner','magma_cube','parched','phantom','piglin_brute','pillager','ravager','shulker','silverfish','skeleton','slime','spider','stray','sulfur_cube','vex','vindicator','warden','witch','wither','wither_skeleton','zoglin','zombie','zombie_nautilus','zombie_villager']
ANI=['allay','armadillo','axolotl','bat','bee','camel','cat','chicken','copper_golem','cow','dolphin','donkey','fox','frog','glow_squid','goat','happy_ghast','horse','iron_golem','llama','mooshroom','mule','nautilus','ocelot','panda','parrot','pig','polar_bear','rabbit','sheep','sniffer','snow_golem','squid','strider','trader_llama','turtle','villager','wandering_trader','wolf']
w('data/mmu/tags/entity_type/dsp.json',{'values':['minecraft:block_display','minecraft:text_display']});w('data/mmu/tags/entity_type/hostile.json',{'values':[{'id':'minecraft:'+e,'required':False} for e in HOST]});w('data/mmu/tags/entity_type/friendly.json',{'values':[{'id':'minecraft:'+e,'required':False} for e in ANI]})
fn('mon/near',[f'execute {MID} store result score #hos mmu.v if entity @e[type=#mmu:hostile,distance=..150]',f'execute {MID} store result score #ani mmu.v if entity @e[type=#mmu:friendly,distance=..150]','tag @e[tag=mmu.thr] remove mmu.thr','data modify storage mmu:hud thr set value "없음"',f'execute {MID} as @e[type=#mmu:hostile,distance=..150,sort=nearest,limit=1] run function mmu:mon/thr'])
fn('mon/thr',['tag @s add mmu.thr','data modify storage mmu:hud thr set value "150 m 이내"']+[f'execute if entity @s[distance=..{k}] run data modify storage mmu:hud thr set value "약 {k} m"' for k in (128,96,64,48,32)])
# hull integrity: 8 sections, 200 sample blocks each, one section per call
ext=(A>0)&nd.binary_dilation(~SOL&(A==0)&~INT,np.ones((3,3,3)));lab_,_=nd.label(np.pad(A==0,1,constant_values=True));out0=(lab_==lab_[0,0,0])[1:-1,1:-1,1:-1]
shell=(A>0)&nd.binary_dilation(out0);h_=parts['lifts'][0];shell[h_['x0']-1:h_['x1']+2,:31,C+h_['z0']-1:C+h_['z1']+2]=False
rg=np.random.default_rng(7);allp=np.argwhere(shell);sid=(np.clip(allp[:,0]//64,0,3)*2)+(allp[:,2]<C);NS_=200
for k in range(8):
    p=allp[sid==k];p=p[np.sort(rg.choice(len(p),NS_,replace=False))]
    fn(f'mon/hull{k}',[f'execute unless block {loc(x-CX)} {loc(y)} {loc(z-C)} {PAL[A[x,y,z]].split("[")[0]} run scoreboard players add #d mmu.v 1' for x,y,z in p.tolist()])
print('hull shell',len(allp),'samples',8*NS_)
fn('mon/hull',['scoreboard players set #d mmu.v 0']+[f'execute if score #hk mmu.v matches {k} run function mmu:mon/hull{k}' for k in range(8)]+[f'execute if score #hk mmu.v matches {k} run function mmu:mon/sec {{k:{k}}}' for k in range(8)]+['scoreboard players add #hk mmu.v 1','execute if score #hk mmu.v matches 8.. run function mmu:mon/hulls'])
STS=[('0..0','정상','#8dff9a','light_blue'),('1..4','경미한 손상','#ffe08a','yellow'),('5..19','손상','#ffb27a','orange'),('20..','파손','#ff5a4a','red')]
fn('mon/sec',['$scoreboard players operation #d$(k) mmu.v = #d mmu.v']+[l for q,t,c_,g in STS for l in (f'$execute if score #d mmu.v matches {q} run data modify storage mmu:hud s$(k) set value {{text:"{t}",color:"{c_}"}}',f'$execute if score #d mmu.v matches {q} as @e[type=block_display,tag=mmu.hs$(k),distance=..200] if score @s mmu.id = #id mmu.v unless data entity @s {{block_state:{{Name:"minecraft:{g}_stained_glass"}}}} run data modify entity @s block_state.Name set value "minecraft:{g}_stained_glass"')])
fn('mon/hulls',['scoreboard players set #hk mmu.v 0','scoreboard players set #q mmu.v 0']+[f'scoreboard players operation #q mmu.v += #d{k} mmu.v' for k in range(8)]+['scoreboard players operation #oh mmu.v = #hull mmu.v','scoreboard players set #hull mmu.v 100','scoreboard players operation #hull mmu.v *= #q mmu.v',f'scoreboard players set #q2 mmu.v {8*NS_}','scoreboard players operation #hull mmu.v /= #q2 mmu.v','scoreboard players operation #hull mmu.v *= #-1 mmu.v','scoreboard players add #hull mmu.v 100','execute if score #q mmu.v matches 1.. if score #hull mmu.v matches 100 run scoreboard players set #hull mmu.v 99',
  'data modify storage mmu:hud hs set value {text:"이상 없음",color:"#8dff9a"}','execute if score #hull mmu.v matches ..99 run data modify storage mmu:hud hs set value {text:"손상 감지",color:"#ffb27a"}','execute if score #hull mmu.v matches ..99 if score #oh mmu.v matches 100 run function mmu:mon/log {t:"선체 손상 감지",c:"#ffb27a"}'])
fn('mon/log',['function mmu:mon/clock','$data modify storage mmu:hud ev set value {t:"$(t)",c:"$(c)"}','data modify storage mmu:hud ev.h set from storage mmu:hud hh','data modify storage mmu:hud ev.m set from storage mmu:hud mm','function mmu:mon/log2 with storage mmu:hud ev','data remove entity @s data.log[7]'])
fn('mon/log2',['execute unless data entity @s data.log run data modify entity @s data.log set value [""]','$data modify entity @s data.log prepend value [{text:"$(h):$(m)  ",color:"#9fb4c0"},{text:"$(t)",color:"$(c)"}]'])
# ================================================================ dots on the map, the radar and the hologram
dot=['scoreboard players set #n mmu.v 0','execute as @a[distance=..500,gamemode=!spectator,sort=nearest,limit=8] run function mmu:mon/dot','scoreboard players set #n mmu.v 8',f'execute as @e[type=#mmu:hostile,distance=..320,sort=nearest,limit={NDOT-8}] run function mmu:mon/dot']
fn('mon/dots',[f'execute {MID} summon marker run function mmu:mon/mid','scoreboard players set #zz mmu.v 8','execute if score @s mmu.zm matches 1 run scoreboard players set #zz mmu.v 4','execute if score @s mmu.zm matches 2 run scoreboard players set #zz mmu.v 2','execute if score @s mmu.zm matches 3 run scoreboard players set #zz mmu.v 1',
  'tag @e[type=#mmu:dsp,tag=mmu.dcur] remove mmu.dcur','execute as @e[type=#mmu:dsp,tag=mmu.dot,distance=..200] if score @s mmu.id = #id mmu.v run tag @s add mmu.dcur','tag @e[type=#mmu:dsp,tag=mmu.dcur] add mmu.dold']+[l.replace('execute as',f'execute {MID} as',1) for l in dot]+['execute as @e[type=#mmu:dsp,tag=mmu.dold] run function mmu:mon/doff'])
fn('mon/mid',['execute store result score #mx mmu.v run data get entity @s Pos[0] 10','execute store result score #my mmu.v run data get entity @s Pos[1] 10','execute store result score #mz mmu.v run data get entity @s Pos[2] 10','kill @s'])
KM=CELL/16/10                                 # translation per 1/10 block at the widest zoom
fn('mon/dot',['execute store result score #x mmu.v run data get entity @s Pos[0] 10','execute store result score #y mmu.v run data get entity @s Pos[1] 10','execute store result score #z mmu.v run data get entity @s Pos[2] 10']+[f'scoreboard players operation #{a_} mmu.v -= #m{a_} mmu.v' for a_ in 'xyz']+['execute store result storage mmu:d n int 1 run scoreboard players get #n mmu.v','scoreboard players add #n mmu.v 1',
  # flat map
  'scoreboard players operation #u mmu.v = #x mmu.v','scoreboard players operation #u mmu.v *= #zz mmu.v','scoreboard players operation #w mmu.v = #z mmu.v','scoreboard players operation #w mmu.v *= #zz mmu.v','scoreboard players operation #w mmu.v *= #-1 mmu.v',
  f'execute store result storage mmu:d u float {KM:.8f} run scoreboard players get #u mmu.v',f'execute store result storage mmu:d v float {KM:.8f} run scoreboard players get #w mmu.v',
  f'execute if score #u mmu.v matches {-int((MW/2-.12)/KM)}..{int((MW/2-.12)/KM)} if score #w mmu.v matches {-int((MH/2-.12)/KM)}..{int((MH/2-.12)/KM)} run function mmu:mon/dotm with storage mmu:d',
  # radar and ship hologram
  f'execute store result storage mmu:d a float {RK/10:.8f} run scoreboard players get #x mmu.v',f'execute store result storage mmu:d b float {RK/10:.8f} run scoreboard players get #z mmu.v','scoreboard players add #y mmu.v 0',f'execute store result storage mmu:d h float {RK/10:.8f} run scoreboard players get #y mmu.v',
  'execute if score #x mmu.v matches -960..960 if score #z mmu.v matches -960..960 run function mmu:mon/dotr with storage mmu:d',
  f'execute if entity @s[type=player,tag=mmu.in] store result storage mmu:d a float {HK/10:.8f} run scoreboard players get #x mmu.v',f'execute if entity @s[type=player,tag=mmu.in] store result storage mmu:d b float {HK/10:.8f} run scoreboard players get #z mmu.v',f'execute if entity @s[type=player,tag=mmu.in] store result storage mmu:d h float {HK/10:.8f} run scoreboard players get #y mmu.v','execute if entity @s[type=player,tag=mmu.in] run function mmu:mon/doth with storage mmu:d'])
fn('mon/dotm',['$execute as @e[type=#mmu:dsp,tag=mmu.dcur,tag=mmu.md,tag=mmu.dn$(n)] run function mmu:mon/set {x:"$(u)f",y:"$(v)f",z:"0f"}'])
fn('mon/dotr',['$execute as @e[type=#mmu:dsp,tag=mmu.dcur,tag=mmu.rd3,tag=mmu.dn$(n)] run function mmu:mon/setr {x:"$(a)f",y:"$(h)f",z:"$(b)f"}'])
fn('mon/doth',['$execute as @e[type=#mmu:dsp,tag=mmu.dcur,tag=mmu.hd3,tag=mmu.dn$(n)] run function mmu:mon/set {x:"$(a)f",y:"$(h)f",z:"$(b)f"}'])
fn('mon/set',['tag @s remove mmu.dold','$data merge entity @s {start_interpolation:0,transformation:{translation:[$(x),$(y),$(z)]}}'])
fn('mon/setr',['tag @s remove mmu.dold','$data merge entity @s {start_interpolation:0,transformation:{translation:[$(x),0.35f,$(z)]}}'])
fn('mon/doff',['tag @s remove mmu.dold','execute if entity @s[tag=mmu.md] run return run data merge entity @s {transformation:{translation:[0f,0f,-0.4f]}}','execute if entity @s[tag=mmu.hd3] run return run data merge entity @s {transformation:{translation:[0f,-1.5f,0f]}}','data merge entity @s {transformation:{translation:[0f,-0.8f,0f]}}'])
# ================================================================ terrain map
PALM=dict(ship=('#eef4fa','#ffffff','#c3ced8'),glass=('#58c8f5','#7fd9ff','#3fa9d6'),water=('#4778d6','#5a8ae8','#3a66bd'),leaf=('#3f7d34','#4e9440','#32652a'),grass=('#79b155','#8cc766','#649446'),sand=('#e2d6a2','#f0e6b8','#c8bc88'),stone=('#8d9399','#a3a9af','#757b81'),dirt=('#8c6a47','#a07c56','#73563a'),snow=('#f1f6ff','#ffffff','#cfd8e6'),ice=('#a5cbfa','#bcdcff','#8db3e2'),red=('#bf6935','#d67d45','#a05629'),lava=('#ff7a18','#ff9a3a','#e06410'),wood=('#a8814e','#bd955e','#8c6b40'),end=('#dfe2a3','#eef0b8','#c4c78c'),none=('#0d1418','#0d1418','#0d1418'),other=('#9aa0a6','#b0b6bc','#82888e'))
for k,cs in PALM.items():fn(f'map/{k}',[f'execute if score #sh mmu.v matches 1 run return run data modify storage mmu:map row append value {{text:"█",color:"{cs[1]}"}}',f'execute if score #sh mmu.v matches 2 run return run data modify storage mmu:map row append value {{text:"█",color:"{cs[2]}"}}',f'data modify storage mmu:map row append value {{text:"█",color:"{cs[0]}"}}'])
w('data/mmu/tags/block/m_grass.json',{'values':['#minecraft:grass_blocks','minecraft:moss_block','minecraft:pale_moss_block']});w('data/mmu/tags/block/m_dirt.json',{'values':['#minecraft:dirt','minecraft:farmland','minecraft:dirt_path','minecraft:mud','minecraft:clay','minecraft:packed_mud','minecraft:mycelium','minecraft:podzol']})
w('data/mmu/tags/block/m_stone.json',{'values':['#minecraft:base_stone_overworld','minecraft:gravel','minecraft:cobblestone','minecraft:mossy_cobblestone','minecraft:calcite','minecraft:stone_bricks','minecraft:smooth_stone','minecraft:obsidian','minecraft:bedrock']});w('data/mmu/tags/block/m_sand.json',{'values':['minecraft:sand','minecraft:sandstone','minecraft:smooth_sandstone','minecraft:cut_sandstone','minecraft:hay_block']})
w('data/mmu/tags/block/m_red.json',{'values':['#minecraft:terracotta','minecraft:red_sand','minecraft:red_sandstone','minecraft:bricks','minecraft:netherrack']});w('data/mmu/tags/block/m_wood.json',{'values':['#minecraft:logs','#minecraft:planks']});w('data/mmu/tags/block/m_snow.json',{'values':['minecraft:snow','minecraft:snow_block','minecraft:powder_snow']})
gl=sorted({PAL[i].split('[')[0] for i in np.unique(A[A>0]) if 'glass' in PAL[i]});w('data/mmu/tags/block/m_glass.json',{'values':gl})
bl=lambda t,k:f'execute if block ~ ~-1 ~ {t} run return run function mmu:map/{k}'
fn('map/cell',['tp @s ~ ~ ~','execute store result score #cy mmu.v run data get entity @s Pos[1]','scoreboard players set #sh mmu.v 0','execute if score #cy mmu.v > #cp mmu.v run scoreboard players set #sh mmu.v 1','execute if score #cy mmu.v < #cp mmu.v run scoreboard players set #sh mmu.v 2','scoreboard players operation #cp mmu.v = #cy mmu.v',
  'execute if score #cy mmu.v >= #shy mmu.v run return run function mmu:map/over',bl('#mmu:m_grass','grass'),bl('#minecraft:leaves','leaf'),'execute if block ~ ~-1 ~ minecraft:water run return run function mmu:map/water',bl('#mmu:m_snow','snow'),bl('#mmu:m_sand','sand'),bl('#mmu:m_stone','stone'),bl('#mmu:m_dirt','dirt'),bl('#minecraft:ice','ice'),bl('#mmu:m_red','red'),bl('#mmu:m_wood','wood'),bl('minecraft:lava','lava'),bl('minecraft:end_stone','end'),bl('#minecraft:air','none'),'execute if score #cy mmu.v matches ..-64 run return run function mmu:map/none','function mmu:map/other'])
fn('map/over',[bl('#mmu:m_glass','glass'),'function mmu:map/ship'])
ZM=[2,4,8,16]
fn('map/far',['scoreboard players set #sh mmu.v 0','function mmu:map/none'])     # chunk not loaded: keep the columns aligned
for q,z_ in enumerate(ZM):
    fn(f'map/row{q}',[l for c_ in range(MC) for l in (f'execute positioned ~{(c_-(MC-1)/2)*z_:g} ~ ~ unless loaded ~ ~ ~ run function mmu:map/far',f'execute positioned ~{(c_-(MC-1)/2)*z_:g} ~ ~ if loaded ~ ~ ~ positioned over motion_blocking run function mmu:map/cell')])
    fn(f'map/go{q}',[f'execute if score #row mmu.v matches {k} positioned ~ ~ ~{(k-(MR-1)/2)*z_:g} run return run function mmu:map/row{q}' for k in range(MR)])
fn('map/tick',['scoreboard players add @s mmu.mrow 1',f'execute unless score @s mmu.mrow matches 0..{MR-1} run scoreboard players set @s mmu.mrow 0','scoreboard players operation #row mmu.v = @s mmu.mrow','data modify storage mmu:map row set value [""]','scoreboard players set #cp mmu.v 9999','execute store result score #shy mmu.v run data get entity @s Pos[1]','scoreboard players add #shy mmu.v 12','scoreboard players set #sh mmu.v 0',
  'tag @e[type=marker,tag=mmu.probe,distance=..300] remove mmu.pcur','execute as @e[type=marker,tag=mmu.probe,distance=..300] if score @s mmu.id = #id mmu.v run tag @s add mmu.pcur']+[f'execute if score @s mmu.zm matches {q} {MID} as @e[type=marker,tag=mmu.pcur,limit=1] run function mmu:map/go{q}' for q in range(4)]+['tp @e[type=marker,tag=mmu.pcur,limit=1] @s']+
  [f'execute if score #row mmu.v matches {k} as @e[type=text_display,tag=mmu.mr{k},distance=..200] if score @s mmu.id = #id mmu.v run data modify entity @s text set from storage mmu:map row' for k in range(MR)]+
  ['execute store result score #q mmu.v run scoreboard players get #row mmu.v',f'execute as @e[type=block_display,tag=mmu.scan1,distance=..200] if score @s mmu.id = #id mmu.v run function mmu:map/line'])
fn('map/line',['execute if score #row mmu.v matches 0 run return run data merge entity @s {start_interpolation:0,interpolation_duration:0,transformation:{translation:[0f,-0.1f,0f]}}','execute if score #row mmu.v matches 1 run data merge entity @s {interpolation_duration:2}',f'execute store result entity @s transformation.translation[1] float {-CELL} run scoreboard players get #row mmu.v','data merge entity @s {start_interpolation:0}'])
# ================================================================ buttons
me='@a[tag=mmu.me]';ship=lambda q:f'execute as @e[type=marker,tag=mmu.ship,distance=..300] if score @s mmu.id = #id mmu.v at @s run function mmu:mon/{q}'
for a_ in ('eng','zin','zout','red','call','flare'):fn(f'act/{a_}',['execute at @s run playsound minecraft:block.note_block.bit block @a[distance=..12] ~ ~ ~ 0.6 1.6',ship('b_'+a_)])
fn('mon/b_eng',['execute if entity @s[tag=mmu.eoff] run return run function mmu:mon/e_on','function mmu:mon/e_off'])
fn('mon/e_on',['tag @s remove mmu.eoff','function mmu:mon/log {t:"주 엔진 점화",c:"#8dff9a"}','function mmu:fx/plume_on',f'title @a[distance=..300] actionbar {{text:"주 엔진 점화",color:"aqua"}}','execute positioned ^130 ^46 ^ run playsound minecraft:block.end_portal.spawn master @a ~ ~ ~ 6 1.4','function mmu:mon/slow'])
fn('mon/e_off',['tag @s add mmu.eoff','function mmu:mon/log {t:"주 엔진 정지",c:"#ffb27a"}','function mmu:fx/plume_off',f'title @a[distance=..300] actionbar {{text:"주 엔진 정지",color:"gold"}}','execute positioned ^130 ^46 ^ run playsound minecraft:block.beacon.deactivate master @a ~ ~ ~ 6 0.7','function mmu:mon/slow'])
fn('mon/b_zin',['execute if score @s mmu.zm matches 1.. run scoreboard players remove @s mmu.zm 1','scoreboard players set @s mmu.mrow -1','function mmu:mon/slow']);fn('mon/b_zout',['execute if score @s mmu.zm matches ..2 run scoreboard players add @s mmu.zm 1','scoreboard players set @s mmu.mrow -1','function mmu:mon/slow'])
fn('mon/b_red',['execute if entity @s[tag=mmu.alert] run return run function mmu:mon/r_off','function mmu:mon/r_on'])
fn('mon/r_on',['tag @s add mmu.alert','function mmu:mon/log {t:"적색경보 발령",c:"#ff5a4a"}','function mmu:mon/who','title @a[tag=mmu.in] times 4 40 10','title @a[tag=mmu.in] subtitle {text:"전 승무원 위치로",color:"yellow"}','title @a[tag=mmu.in] title {text:"적색경보",color:"red",bold:true}','function mmu:mon/slow'])
fn('mon/r_off',['tag @s remove mmu.alert','function mmu:mon/log {t:"경보 해제",c:"#8dff9a"}','function mmu:mon/who','title @a[tag=mmu.in] actionbar {text:"경보 해제",color:"green"}','function mmu:mon/redoff','function mmu:mon/slow'])
fn('mon/b_call',['function mmu:mon/who',f'tellraw @a[tag=mmu.in] [{MSG},{{text:"조종실에서 승무원을 부릅니다. 리프트 5F로 오세요.",color:"yellow"}}]','execute as @a[tag=mmu.in] at @s run playsound minecraft:block.bell.use master @s ~ ~ ~ 1 1.2','function mmu:mon/log {t:"승무원 호출",c:"#ffe08a"}'])
fn('mon/b_flare',[f'execute positioned ^{x_} ^88 ^{z_} run summon firework_rocket ~ ~ ~ {{LifeTime:{lt},FireworksItem:{{id:"minecraft:firework_rocket",count:1,components:{{"minecraft:fireworks":{{flight_duration:1b,explosions:[{{shape:"large_ball",colors:[I;{c1}],fade_colors:[I;16777215],has_trail:true,has_twinkle:true}}]}}}}}}}}' for x_,z_,lt,c1 in ((60,0,26,65535),(20,18,32,5635925),(20,-18,32,16733525),(-40,0,30,16777045))]+['function mmu:mon/log {t:"신호탄 발사",c:"#ffb27a"}'])
fn('mon/redon',['scoreboard players operation #m mmu.v = #t mmu.v','scoreboard players operation #m mmu.v %= #20 mmu.v','execute if score #m mmu.v matches 0 run function mmu:mon/redhi','execute if score #m mmu.v matches 10 run function mmu:mon/redoff'])
nr=len(red)
fn('mon/redhi',['execute as @e[type=block_display,tag=mmu.red,distance=..200] if score @s mmu.id = #id mmu.v run function mmu:mon/redset','function mmu:mon/who','execute as @a[tag=mmu.in] at @s run playsound minecraft:block.note_block.didgeridoo master @s ~ ~ ~ 0.5 1.4','execute as @a[tag=mmu.in] at @s run playsound minecraft:block.note_block.bit master @s ~ ~ ~ 0.35 0.75'])
fn('mon/redset',[f'execute if entity @s[tag=mmu.rs{k}] run return run data merge entity @s {{start_interpolation:0,transformation:{{scale:{vec(s_)}}}}}' for k,(_,_,s_) in enumerate(red)])
fn('mon/redoff',['execute as @e[type=block_display,tag=mmu.red,distance=..200] if score @s mmu.id = #id mmu.v run data merge entity @s {start_interpolation:0,transformation:{scale:[0f,0f,0f]}}'])
# ================================================================ schedule: only while somebody is on the bridge
fn('mon/slow',['scoreboard players operation #id mmu.v = @s mmu.id','function mmu:mon/clock','function mmu:mon/num','function mmu:mon/nav','function mmu:mon/lifts','function mmu:mon/bars']+put('mmu.h1','mmu.h2','mmu.h3','mmu.h4','mmu.c_nav','mmu.c_ship','mmu.c_lift','mmu.c_log','mmu.c_eng','mmu.c_sky','mmu.c_dmg'))
fn('mon/people',['function mmu:mon/crew','function mmu:mon/near']+put('mmu.c_crew','mmu.c_near','mmu.c_deck'))
fn('mon/tick',['scoreboard players operation #m mmu.v = #t mmu.v','scoreboard players operation #m mmu.v %= #20 mmu.v','execute if score #m mmu.v matches 1 run function mmu:mon/slow','execute if score #m mmu.v matches 6 run function mmu:mon/people']+[f'execute if score #m mmu.v matches {k} run function mmu:mon/hull' for k in (3,8,13,18)]+[f'execute if score #m mmu.v matches {k} run function mmu:mon/dots' for k in (0,4,9,14)]+['function mmu:map/tick',
  'execute as @e[type=block_display,tag=mmu.sweep,distance=..200] if score @s mmu.id = #id mmu.v at @s run rotate @s ~9 ~','scoreboard players operation #m mmu.v = #t mmu.v','scoreboard players operation #m mmu.v %= #120 mmu.v']+
  [f'execute if score #m mmu.v matches {k} as @e[type=block_display,tag=mmu.hscan,distance=..200] if score @s mmu.id = #id mmu.v run data merge entity @s {{start_interpolation:0,transformation:{{translation:[{v}f,-0.75f,-1.05f]}}}}' for k,v in ((0,2.12),(60,-2.15))])
fn('mon/init',['data modify entity @s data.log set value [""]','function mmu:mon/biome','scoreboard players set @s mmu.zm 2','scoreboard players set @s mmu.mrow -1','scoreboard players set #hull mmu.v 100','scoreboard players set #hk mmu.v 0','function mmu:mon/log {t:"MMU 취항",c:"#7fe8ff"}'])
MON_OBJ=['mmu.zm','mmu.mrow']

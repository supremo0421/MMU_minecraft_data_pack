"""Room signs with live values, turbine and exhaust, model ship, planet, star map, aquarium fish."""
from pk import *
import mon
# ================================================================ text panels of the rooms
st=[];dy=[]
for n,t in enumerate(parts['texts']):
    c_=comp([tuple(l) for l in t['lines']]);live='{' in ''.join(l[0] for l in t['lines']);tg=['mmu.txt']+(['mmu.dyn',f'mmu.dt{n}'] if live else [])
    st.append(text(t['x'],t['y'],t['z'],tg,c_,t['scale'],t['face'],t['align'],t['width'],t['bg'],vr=.75 if t['scale']>1.5 else .45))
    if live:dy.append((n,c_))
fn('txt/create',st);fn('txt/go',[f'execute if entity @s[tag=mmu.dt{n}] run return run data modify entity @s text set value {c_}' for n,c_ in dy])
fn('txt/tick',['function mmu:mon/clock','function mmu:mon/num','execute as @e[type=text_display,tag=mmu.dyn,distance=..200] at @s if entity @a[distance=..24] run function mmu:txt/go'])
# ================================================================ bow turbine and exhaust
by=info['bow'];TX,TY=by[1]+.4,by[2]+.5;TR=by[4]-.4;SX=info['stern_x']+1;SY=46.5;B=9
quat=lambda a:f'[{math.sin(a/2):.5f}f,0f,0f,{math.cos(a/2):.5f}f]'
def blade(b_,k):
    a=2*math.pi*(b_/B+k/12);wd=1.5;z=-wd/2;return (-.5,-z*math.sin(a),z*math.cos(a)),quat(a),(.35,TR,wd)
o=[]
for b_ in range(B):
    t,q,s=blade(b_,0);o.append(box(TX-.5,TY,0,['mmu.blade',f'mmu.b{b_}'],'polished_deepslate' if b_%2 else 'iron_block',t,s,q=q,vr=12,extra=',interpolation_duration:10'))
o.append(box(TX-.5,TY,0,[],'sea_lantern',(-.8,-.9,-.9),(.8,1.8,1.8),vr=12))
PL=[(0,6,5.4),(6,5.5,4.4),(11.5,5,3.3),(16.5,4.5,2.2),(21,4,1.1)]
pl=lambda k,on:((PL[k][0],-PL[k][2],-PL[k][2]),(PL[k][1],2*PL[k][2],2*PL[k][2])) if on else ((0,0,0),(0,0,0))
for k in range(5):t,s=pl(k,1);o.append(box(SX-.5,SY,0,['mmu.plume',f'mmu.pl{k}'],'light_blue_stained_glass',t,s,vr=12,extra=',interpolation_duration:20'))
fn('fx/create1',o)
for nm,on in (('on',1),('off',0)):
    fn(f'fx/plume_{nm}',[f'execute as @e[type=block_display,tag=mmu.pl{k},distance=..300] if score @s mmu.id = #id mmu.v run data merge entity @s {{start_interpolation:0,interpolation_duration:20,transformation:{{translation:{vec(pl(k,on)[0])},scale:{vec(pl(k,on)[1])}}}}}' for k in range(5)])
fn('spin/go',['scoreboard players operation #k mmu.v = #t mmu.v','scoreboard players operation #k mmu.v /= #10 mmu.v','scoreboard players operation #k mmu.v %= #12 mmu.v']+[f'execute if score #k mmu.v matches {k} run return run function mmu:spin/{k}' for k in range(12)])
for k in range(12):
    fn(f'spin/{k}',[f'execute if entity @s[tag=mmu.b{b_}] run return run data merge entity @s {{start_interpolation:0,interpolation_duration:10,{body(*[blade(b_,k)[j] for j in (0,2)],blade(b_,k)[1])}}}' for b_ in range(B)])
# ================================================================ model ship in the museum, 1:36, real hull colours
KIND={'glass':0,'white':1,'gray':2,'dark':3,'gold':4};COL=['light_blue_stained_glass','quartz_block','light_gray_concrete','gray_concrete','yellow_concrete']
def cat(p):
    p=p.split('[')[0].split(':')[1]
    if 'glass' in p:return 0
    if 'yellow' in p or 'orange' in p or 'gold' in p:return 4
    if any(q in p for q in('black','deepslate','gray_concrete')) and 'light_gray' not in p:return 3
    if any(q in p for q in('andesite','light_gray','smooth_stone','iron')):return 2
    return 1
ct=np.array([cat(p) if k else 1 for k,p in enumerate(PAL)]);from scipy import ndimage as nd
lab_,_=nd.label(np.pad(A==0,1,constant_values=True));sh=(A>0)&nd.binary_dilation((lab_==lab_[0,0,0])[1:-1,1:-1,1:-1])
def colour(c_,z0,Q):
    X_,Y_,Z_=Q.shape;P_a=np.pad(ct[A],[(0,X_*c_-A.shape[0]),(0,Y_*c_-A.shape[1]),(0,0)],constant_values=1)[:,:,z0:z0+Z_*c_];S_a=np.pad(sh,[(0,X_*c_-A.shape[0]),(0,Y_*c_-A.shape[1]),(0,0)])[:,:,z0:z0+Z_*c_]
    r=np.stack([((P_a==k)&S_a).reshape(X_,c_,Y_,c_,Z_,c_).sum((1,3,5)) for k in range(5)],-1).astype(float);r[...,4]*=2.2;r[...,0]*=1.2
    v=r.argmax(-1);v[r.sum(-1)==0]=1;return v
mdl=mon.boxes_of(5,.42,colour=colour);mu=parts['museum'];K=1/36;MO=(mu[0],mu[1]+2.55,mu[2]);o=[]
for x0,x1,y0,y1,z0,z1,v in mdl:o.append(box(*MO,['mmu.model'],COL[v],((x0-128)*K,(y0-47)*K,(z0-C)*K),((x1-x0)*K,(y1-y0)*K,(z1-z0)*K),vr=.3,extra=',teleport_duration:10'))
o.append(box(*MO,['mmu.model'],'light_blue_stained_glass',((SX-128)*K,-.14,-.14),(.5,.28,.28),vr=.3,extra=',teleport_duration:10'))
print('model ship boxes',len(o))
# ================================================================ planet above the garden fountain
PO=(52,55.2,0);R0=2.3;n=9
for k in range(n):
    y0=-R0+2*R0*k/n;y1=y0+2*R0/n;m=(y0+y1)/2;r_=math.sqrt(max(0,R0*R0-m*m))*.96
    for j in range(3):
        a=j*30;q=math.radians(a);bl='white_concrete' if k in(0,n-1) else 'blue_concrete' if (k+j)%3 else 'lime_concrete' if k%2 else 'light_blue_concrete';s_=r_*2*.9239*(1-.012*j)
        o.append(box(*PO,['mmu.planet'],bl,(-s_/2*math.cos(q)-s_/2*math.sin(q),y0+.003*j,s_/2*math.sin(q)-s_/2*math.cos(q)),(s_,y1-y0-.006*j,s_),q=f'[0f,{math.sin(q/2):.5f}f,0f,{math.cos(q/2):.5f}f]',vr=1.2,extra=',teleport_duration:4'))
for j in range(24):                            # ring
    a=2*math.pi*j/24;q=math.pi/2-a;wd=2*3.45*math.tan(math.pi/24)+.03;cx_,cz_=3.45*math.cos(a),3.45*math.sin(a);th=q
    ox=-wd/2*math.cos(th)-.35*math.sin(th);oz=wd/2*math.sin(th)-.35*math.cos(th)
    o.append(box(*PO,['mmu.planet'],'yellow_stained_glass' if j%2 else 'orange_stained_glass',(cx_+ox,-.03,cz_+oz),(wd,.05,.7),q=f'[0f,{math.sin(th/2):.5f}f,0f,{math.cos(th/2):.5f}f]',vr=1.2,extra=',teleport_duration:4'))
o.append(box(*PO,['mmu.moon'],'light_gray_concrete',(4.4,.5,-.3),(.6,.6,.6),vr=1.2,extra=',teleport_duration:4'))
o.append(box(PO[0],43.3,0,[],'light_blue_stained_glass',(-.12,0,-.12),(.24,9.4,.24),vr=1.2))
# ================================================================ star map on the conference table
SO=(112,52.1,-16.5)
for a in (0,45):o.append(box(*SO,['mmu.moon'],'yellow_concrete',(-.35*math.cos(math.radians(a))-.35*math.sin(math.radians(a)),-.35,.35*math.sin(math.radians(a))-.35*math.cos(math.radians(a))),(.7,.7,.7),q=f'[0f,{math.sin(math.radians(a)/2):.5f}f,0f,{math.cos(math.radians(a)/2):.5f}f]',vr=.4,extra=',teleport_duration:4'))
for tg,r_,s_,bl in (('mmu.moon',.85,.16,'orange_concrete'),('mmu.o2',1.25,.24,'light_blue_concrete'),('mmu.o3',1.7,.2,'red_concrete'),('mmu.planet',2.35,.36,'brown_concrete'),('mmu.o4',2.9,.28,'cyan_concrete')):
    o.append(box(*SO,[tg],bl,(r_-s_/2,-s_/2,-s_/2),(s_,s_,s_),vr=.4,extra=',teleport_duration:4'))
    for k in range(16):
        a=22.5*k;wd=2*r_*math.tan(math.pi/16);o.append(box(*SO,[],'gray_concrete',(-wd/2,-.01,r_-.01),(wd,.015,.015),yaw=a,vr=.3))
# ================================================================ destination on the route table in the 5F lounge: ringed planet with two moons
LO=(154,63.15,0);R1=.62;n=6
for k in range(n):
    y0=-R1+2*R1*k/n;m=y0+R1/n;r_=math.sqrt(max(0,R1*R1-m*m))*.97
    for j in range(2):
        a=j*45;q=math.radians(a);s_=r_*2*.88;bl='white_concrete' if k in(0,n-1) else ('cyan_concrete','light_blue_concrete','light_blue_terracotta')[(k+j)%3]
        o.append(box(*LO,['mmu.planet'],bl,(-s_/2*math.cos(q)-s_/2*math.sin(q),y0+.002*j,s_/2*math.sin(q)-s_/2*math.cos(q)),(s_,2*R1/n-.004*j,s_),q=f'[0f,{math.sin(q/2):.5f}f,0f,{math.cos(q/2):.5f}f]',vr=.6,extra=',teleport_duration:4'))
for j in range(16):
    th=math.pi/2-2*math.pi*j/16;wd=2*.98*math.tan(math.pi/16)+.01;ox=-wd/2*math.cos(th)-.12*math.sin(th);oz=wd/2*math.sin(th)-.12*math.cos(th)
    o.append(box(*LO,['mmu.planet'],'orange_stained_glass' if j%2 else 'yellow_stained_glass',(.98*math.sin(th)+ox,-.01,.98*math.cos(th)+oz),(wd,.02,.24),q=f'[0f,{math.sin(th/2):.5f}f,0f,{math.cos(th/2):.5f}f]',vr=.6,extra=',teleport_duration:4'))
o.append(box(*LO,['mmu.o3'],'light_gray_concrete',(1.3,.12,-.07),(.14,.14,.14),vr=.6,extra=',teleport_duration:4'));o.append(box(*LO,['mmu.o2'],'orange_concrete',(-1.52,-.2,-.05),(.1,.1,.1),vr=.6,extra=',teleport_duration:4'))
o.append(box(LO[0],62.02,0,[],'light_blue_stained_glass',(-.05,0,-.05),(.1,.5,.1),vr=.6))
half=len(o)//2;fn('fx/create2',o[:half]);fn('fx/create3',o[half:])
# aquarium
VAR=[1|(1<<8)|(1<<16)|(7<<24),1|(7<<16)|(7<<24),0|(1<<16),256|(11<<16)|(7<<24),1281|(14<<24),1280|(6<<16)|(3<<24),769|(10<<16)|(4<<24),513|(7<<24),768|(9<<16)|(6<<24),1|(4<<16)|(4<<24)]
VAR[0]=257|(1<<16)|(7<<24)
fn('fx/fish',[f'summon tropical_fish {loc(x-CX)} {loc(y+.3)} {loc(z)} {{Tags:{tags(P_+["mmu.fish"])},PersistenceRequired:1b,Variant:{VAR[k%len(VAR)]},DeathLootTable:"minecraft:empty"}}' for k,(x,y,z) in enumerate(parts['fish'])])
near=lambda p,r_:f'execute positioned {loc(p[0]-CX)} {loc(p[1])} {loc(p[2])} if entity @a[distance=..{r_}]'
SP=lambda t,a:f'execute as @e[type=block_display,tag={t},distance=..12] at @s run rotate @s ~{a} ~'
fn('fx/spin',[SP('mmu.planet',2.5),SP('mmu.moon',7),SP('mmu.o2',5),SP('mmu.o3',3.6),SP('mmu.o4',1.4)])
fn('fx/turn',['execute as @e[type=block_display,tag=mmu.model,distance=..6] at @s run rotate @s ~4 ~'])
fn('fx/tick',['scoreboard players operation #m mmu.v = #t mmu.v','scoreboard players operation #m mmu.v %= #4 mmu.v',f'execute if score #m mmu.v matches 0 {near(PO,48)[8:]} run function mmu:fx/spin',f'execute if score #m mmu.v matches 2 {near(SO,20)[8:]} run function mmu:fx/spin',f'execute if score #m mmu.v matches 1 {near(LO,20)[8:]} run function mmu:fx/spin',
  'scoreboard players operation #m mmu.v = #t mmu.v','scoreboard players operation #m mmu.v %= #10 mmu.v',f'execute if score #m mmu.v matches 0 {near(MO,20)[8:]} run function mmu:fx/turn',
  'execute if entity @s[tag=mmu.eoff] run return 0','execute if score #m mmu.v matches 0 as @e[type=block_display,tag=mmu.blade,distance=..200] run function mmu:spin/go',
  f'execute positioned {loc(SX+6-CX)} {loc(SY)} ^ run particle soul_fire_flame ~ ~ ~ 3 2 3 0.03 6 force',f'execute positioned {loc(SX+6-CX)} {loc(SY)} ^ run particle end_rod ~ ~ ~ 3 2 3 0.02 2 force'])
# space suits: dyed armour with a glass helmet on armour stands nobody can undress
DYE=[(0xF4F6F8,'light_blue','diamond'),(0xE06101,'orange','iron'),(0xF4F6F8,'orange','copper'),(0xF0AF15,'white','netherite'),(0x15778A,'light_blue','quartz')]
POSE=['LeftArm:[-12f,0f,-10f],RightArm:[-10f,0f,10f]','LeftArm:[-8f,0f,-12f],RightArm:[-60f,20f,5f]']
sm=[]
for k,(x,y,z,face,v) in enumerate(parts['suits']):
    c_,gl_,tr=DYE[v%5];it=lambda p,t:f'{p}:{{id:"minecraft:leather_{t}",count:1,components:{{"minecraft:dyed_color":{c_},"minecraft:trim":{{material:"minecraft:{tr}",pattern:"minecraft:silence"}}}}}}'
    sm.append(f'summon armor_stand {loc(x-CX)} {loc(y)} {loc(z)} {{Tags:{tags(P_+["mmu.suit"])},Rotation:[{FACE[face]}f,0f],Invulnerable:1b,NoGravity:1b,ShowArms:1b,NoBasePlate:1b,DisabledSlots:4144959,Pose:{{{POSE[1 if k>2 else 0]}}},equipment:{{head:{{id:"minecraft:{gl_}_stained_glass",count:1}},{it("chest","chestplate")},{it("legs","leggings")},{it("feet","boots")}}}}}')
fn('fx/suits',sm);print('suits',len(sm))

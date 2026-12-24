"""Automatic sliding doors: two leaves of block displays that disappear into the wall beside the opening."""
from pk import *
DECK={23:'G',32:'D',41:'B',50:'A',61:'H',75:'BR'};GLOW={'G':'yellow_concrete','D':'orange_concrete','B':'cyan_concrete','A':'light_blue_concrete','H':'lime_concrete','BR':'lime_concrete'}
TK=.3                                         # thickness of a leaf
def leaf(kind,w_,h,ac):
    """parts of the right-hand leaf, closed, as (block, x0,x1, y0,y1, thickness); x runs from the seam outwards"""
    hw=w_/2
    if kind=='room':
        return [('light_gray_concrete',0,hw,0,h,TK),('gray_concrete',0,hw,0,.4,TK+.04),(ac,.1,.2,.55,h-.3,TK+.06),('black_concrete',.42,hw-.2,1.5,2.2,TK+.05)]
    if kind=='cockpit':
        return [('polished_deepslate',0,hw,0,h,TK),('black_concrete',0,hw,1.05,1.95,TK+.04),(ac,0,hw,1.4,1.6,TK+.07),(ac,.1,.2,.3,h-.3,TK+.06)]
    if kind=='section':
        return [('white_concrete',0,hw,0,h,TK),('gray_concrete',0,hw,0,.5,TK+.04),('gray_concrete',0,.45,.5,h,TK+.04),(ac,.16,.28,.7,h-.4,TK+.09),('black_concrete',.85,hw-.35,1.5,2.5,TK+.05),(ac,.45,hw,2.95,3.07,TK+.05)]
    if kind=='cargo':
        return [('gray_concrete',0,hw,0,h,TK),('orange_concrete',0,hw,.3,.9,TK+.05),('orange_concrete',0,hw,h-1.0,h-.4,TK+.05),('black_concrete',.5,1.1,.3,.9,TK+.07),('black_concrete',1.7,2.3,h-1.0,h-.4,TK+.07),(ac,.08,.2,1.1,h-1.2,TK+.06)]
    if kind=='blast':
        return [('polished_deepslate',0,hw,0,h,TK+.1)]+[('yellow_concrete' if k%2 else 'black_concrete',0,.6,k*h/8,(k+1)*h/8,TK+.16) for k in range(8)]+[('red_concrete',.95,hw-.3,1.8,2.2,TK+.16)]
R_={'room':2.7,'cockpit':3.4,'section':4.3,'cargo':4.3,'blast':4.6}
KIND={}
for d in parts['doors']:KIND.setdefault(d['kind'],(d['w'],d['h']))
def prt(kind,k,s):                            # transformation of part k on side s, closed and open
    w_,h=KIND[kind];b_,x0,x1,y0,y1,t=leaf(kind,w_,h,'%')[k];g=.012
    tr=lambda sh:((x0+g+sh) if s>0 else -(x1)-sh,y0+(.01 if y0==0 else 0),-t/2)
    return b_,tr(0),tr(w_/2+.02),(x1-x0-g,y1-y0-(.02 if y0==0 else 0),t)
out=[];n=0
for q,d in enumerate(parts['doors']):
    ac=GLOW[DECK[d['y']]];ya=0 if d['axis']=='z' else 90;kd=d['kind'];small=kd in('room','cockpit')   # from afar only the plain leaf is drawn
    out.append(f'summon marker {loc(d["x"]-CX)} {loc(d["y"])} {loc(d["z"])} {{Tags:{tags(P_+["mmu.door","mmu.dk."+kd])}}}')
    for k in range(len(leaf(kd,*KIND[kd],ac))):
        for s in (1,-1):
            b_,t0,t1,sc=prt(kd,k,s);b_=ac if b_=='%' else b_
            out.append(box(d['x'],d['y'],d['z'],['mmu.leaf',f'mmu.lf{k}{"a" if s>0 else "b"}'],b_,t0,sc,yaw=ya,vr=(.8 if small else 1) if k==0 else .35 if small else .5,cull=(2*d['w']+.6,d['h']+.3)));n+=1
half=len(out)//3
fn('door/create1',out[:half]);fn('door/create2',out[half:2*half]);fn('door/create3',out[2*half:])
for kd in KIND:
    for nm,sl in (('open',1),('close',0)):
        fn(f'door/{nm}_{kd}',[f'execute if entity @s[tag=mmu.lf{k}{"a" if s>0 else "b"}] run return run data merge entity @s {{start_interpolation:0,interpolation_duration:{6 if kd in("room","cockpit") else 9},transformation:{{translation:{vec(prt(kd,k,s)[1+sl])}}}}}' for k in range(len(leaf(kd,*KIND[kd],'%'))) for s in (1,-1)])
fn('door/open',['tag @s add mmu.open']+[f'execute if entity @s[tag=mmu.dk.{k}] as @e[type=block_display,tag=mmu.leaf,distance=..0.3] run function mmu:door/open_{k}' for k in KIND]+['playsound minecraft:block.vault.open_shutter block @a[distance=..16] ~ ~1 ~ 0.7 1.5','playsound minecraft:block.piston.extend block @a[distance=..16] ~ ~1 ~ 0.25 1.9'])
fn('door/close',['tag @s remove mmu.open']+[f'execute if entity @s[tag=mmu.dk.{k}] as @e[type=block_display,tag=mmu.leaf,distance=..0.3] run function mmu:door/close_{k}' for k in KIND]+['playsound minecraft:block.vault.close_shutter block @a[distance=..16] ~ ~1 ~ 0.7 1.5'])
fn('door/tick',[l for k in KIND for l in (f'execute as @e[type=marker,tag=mmu.dk.{k},tag=!mmu.open,distance=..200] at @s if entity @a[distance=..{R_[k]},gamemode=!spectator] run function mmu:door/open',f'execute as @e[type=marker,tag=mmu.dk.{k},tag=mmu.open,distance=..200] at @s unless entity @a[distance=..{R_[k]+.6:g},gamemode=!spectator] run function mmu:door/close')])
print('doors',len(parts['doors']),'leaf parts',n)

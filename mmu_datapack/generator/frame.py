"""Decks, central hall, stairwell, cargo lifts: the load-bearing layout that every room hangs on."""
from kit import *
G,D,Bk,Ak,HO,BR=(FL[k] for k in('G','D','B','A','H','BR'))
HX0,HX1=105,119                            # central hall between the bulkheads 104 and 120
LIFTS=[                                    # x0,x1,z0,z1 = platform; stops from bottom to top
 dict(id=1,name='화물 리프트',x0=107,x1=117,z0=4,z1=9,ground=True,hull=(19,D-2),panel=dict(face='north',x=112,z=9.44),
      stops=[('2F','기관 갑판',D),('3F','주 갑판',Bk),('4F','객실 갑판',Ak),('5F','조종실 갑판',HO)]),
 dict(id=2,name='화물창 리프트',x0=89,x1=95,z0=4,z1=7,ground=False,hull=None,panel=dict(face='north',x=92,z=7.44),
      stops=[('1F','화물창',G),('2F','기관 갑판',D)]),
 dict(id=3,name='조종석 리프트',x0=181,x1=183,z0=-1,z1=1,ground=False,hull=None,panel=dict(face='west',x=183.44,z=0),
      stops=[('5F','조종실',HO),('6F','전망 조종석',BR)])]
# ---- pockets nobody can reach: fill them instead of leaving holes in the floor
close(0,17,0,39,-30,30);close(207,232,31,39,-30,30);close(185,186,60,73,-30,30)
A[I&(Y<G)]=WH
def deckfloor(f,x0,x1,mat='smooth_stone',lamps=True):
    s=I&(X>=x0)&(X<=x1);A[s&(Y==f)]=b(mat);c=s&(Y==f-1);A[c]=b('smooth_quartz')
    if lamps:A[c&(X%6==3)&(AZ%6==0)]=b('sea_lantern')
deckfloor(G,0,104,lamps=False);deckfloor(D,0,206);deckfloor(Bk,0,232);deckfloor(Ak,0,232);deckfloor(HO,100,184);deckfloor(BR,0,232,lamps=False)
A[I&(Y==G-1)]=WH
top=I&~np.roll(I,-1,1)&(Y>=54)             # lamps under the outer roof
A[top&(X%6==3)&(AZ%6==0)]=b('sea_lantern')
# ---------------------------------------------------------------- lift pads (two layers: deck plate and its underside)
def pad(L,f):
    x0,x1,z0,z1=L['x0'],L['x1'],L['z0'],L['z1']
    for x in range(x0,x1+1):
        for z in range(z0,z1+1):
            e=x in(x0,x1) or z in(z0,z1);front=z==z0 if z1-z0>2 else False
            t='yellow_concrete' if front and (x-x0)%2==0 else 'black_concrete' if front else 'light_gray_concrete' if e else 'gray_concrete'
            if not e and z1-z0>2 and x in(x0+2,x1-2) and z in(z0+2,z1-1 if z1-z0<5 else z1-2):t='sea_lantern'
            cell(x,f,z,t,over=True,force=True)
            if f>G:cell(x,f-1,z,'sea_lantern' if (x,z) in((x0+1,z0+1),(x1-1,z0+1),(x0+1,z1-1),(x1-1,z1-1)) and z1-z0>2 else 'polished_deepslate',over=True,force=True)
def shaft(L,f,h):
    box(L['x0'],L['x1'],f+1,f+h,L['z0'],L['z1'],'air')
# ---------------------------------------------------------------- stairwell: two flights round a landing, open to the hall
def stairwell(f,f2,X0=109):
    n=f2-f;n1=n//2;n2=n-n1;st=lambda face,half:f'polished_andesite_stairs[facing={face},half={half}]'
    lx=X0+n1                                # first landing column
    for z in range(-9,-3):
        for x in range(X0-1,lx+3):
            if z<=-7:
                j=lx-1-x                    # second flight, lane z -7..-9, climbs back to the bow
                if 0<=j<n2:
                    y=f+n1+1+j;box(x,x,y,min(y+3,f2+3),z,z,'air');cell(x,y,z,st('west','bottom'),over=True)
                    if j:cell(x,y-1,z,st('east','top'),over=True)
            i=x-X0                          # first flight, lane z -4..-6, climbs to the stern
            if z>=-6 and 0<=i<n1:
                y=f+1+i;cell(x,y,z,st('east','bottom'),over=True)
                if i:cell(x,y-1,z,st('west','top'),over=True)
            if lx<=x<lx+3:
                box(x,x,f+1,f+n1-1,z,z,'white_concrete');cell(x,f+n1,z,'polished_andesite' if (x+z)%2 else 'smooth_stone',over=True)
    for z in (-5,-8):cell(lx+1,f+n1,z,'sea_lantern',over=True)
    for i in range(n1):                     # rails: outer edge of flight 1 and between the flights
        rail(X0+i,f+2+i,-6,'north')
        rail(X0+i,f+2+i,-4,'south')
    for j in range(1,n2-1):rail(lx-1-j,f+n1+2+j,-7,'south')
    for x in range(lx,lx+3):rail(x,f+n1+1,-4,'south')
    for z in range(-9,-3):rail(lx+2,f+n1+1,z,'east',over=True)
    return lx
SW={}
for f,f2 in((D,Bk),(Bk,Ak),(Ak,HO)):SW[f]=stairwell(f,f2)
# opening guards on the arrival decks
for f in (Bk,Ak,HO):
    lx=SW.get(f,114)
    for z in (-7,-8,-9):
        if f==HO:rail(113,f+1,z,'west',over=True)
    if f==HO:
        for x in range(108,113):rail(x,f+1,-6,'north')
# ---------------------------------------------------------------- central hall, identical on every deck
def hall(deck,nr,title):
    f=FL[deck];top=NEXT[deck]-2 if deck!='H' else 66;ac=ACC[deck];hh=min(top-f,7)
    for x in range(HX0,HX1+1):
        for z in range(-3,4):
            r=max(abs(x-112)/2.2,abs(z))
            t='smooth_quartz'
            if abs(z)==3:t='light_gray_concrete'
            if x in(HX0,HX1):t='light_gray_concrete'
            if abs(x-112)+2*abs(z)==6:t=f'{ac}_concrete'
            if x==112 and z==0:t='sea_lantern'
            if (x in(107,117) and abs(z)==2):t='sea_lantern'
            cell(x,f,z,t,over=True)
    L=LIFTS[0]
    for z in range(4,10):                   # machine walls either side of the platform
        for x in (105,106,118,119):
            for y in range(f+1,top+1):
                h=y-f;t='white_concrete'
                if h==1:t='gray_concrete'
                if x in(106,118) and z in(5,8) and h in(2,3,4,5):t='sea_lantern'
                elif x in(106,118):t='light_gray_concrete' if h>1 else 'polished_blackstone'
                elif z==4 and h==3:t=f'{ac}_concrete'
                cell(x,y,z,t,over=True)
    wallz(f,HX0,HX1,10,top)
    for x in range(110,115):                # black backing of the control panel
        for y in range(f+1,f+5):cell(x,y,10,'polished_blackstone' if x in(110,114) or y in(f+1,) else 'black_concrete',over=True)
    pad(L,f);shaft(L,f,top-f)
    hb=f+6 if deck!='H' else f+5            # header beam over the lift front
    for x in range(105,120):
        cell(x,hb,3,'yellow_concrete' if x%2 else 'black_concrete',over=True)
        for y in range(hb+1,top+1):cell(x,y,3,'white_concrete',over=True)
    text(112,hb+.18,2.44,'north',2.2,[(f'{L["name"]}  {nr}','#ffffff')],bg=-1442840576)
for dk,nr,ti in(('D','2F','기관 갑판'),('B','3F','주 갑판'),('A','4F','객실 갑판'),('H','5F','조종실 갑판')):
    bulkhead(dk,104) if dk!='H' else None
    bulkhead(dk,120,top=66 if dk=='H' else None)
    hall(dk,nr,ti)
# behind the lift the hull is close on the engineering deck: no dead corner
close(105,119,D+1,Bk-2,10,14)
print('frame done')

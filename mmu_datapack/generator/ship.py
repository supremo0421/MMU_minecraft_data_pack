"""Whole ship: hull + decks + windows, engines, lettering; then the checks a visitor would make on foot."""
from decks_x import *
import kit,os
TXT=(181,52);EMB=(189,57)
# ---------- shelves: the game draws every item on a shelf one by one, even behind walls, and 700 of them halved the frame rate.
# So two shelves out of three show a single piece, and heavy pictures give way to light ones; in the library they become plain book cases.
LIGHT={'potion':'dragon_breath','experience_bottle':'honey_bottle','glass_bottle':'honey_bottle','enchanted_book':'book','filled_map':'map'}
for (x,y,z),v in sorted(kit.NBT.items()):
    if not v.get('id','').endswith(':shelf') or 'shelf' not in PAL[A[x,y,z]]:continue
    ids=[i['id'][10:] for i in v['Items']]
    for i,n in zip(v['Items'],ids):i['id']='minecraft:'+LIGHT.get(n,n)
    if (x+y+z)%3==0 or 'glass' in ids:continue
    if all('book' in n for n in ids):A[x,y,z]=b('bookshelf');del kit.NBT[(x,y,z)];continue
    it=v['Items'][(x+2*y+z)//3%len(ids)];it['Slot']=1;v['Items']=[it]
# ---------- windows through the hull
def window(x0,x1,ys,pat,g='light_blue_stained_glass',zmin=4):
    for x in range(x0,x1+1):
        if x%pat[1]>=pat[0]:continue
        for y in ys:
            for s in (1,-1):
                a=[z for z in range(0,W-C) if I[x,y,C+s*z]]
                if not a:continue
                z=max(a)+1;k=0
                if z<zmin:continue
                while z+k<W-C and body[x,y,C+s*(z+k)] and k<5:k+=1
                if k and k<5:
                    for q in range(k):A[x,y,C+s*(z+q)]=b(g)
window(24,102,(D+3,D+4),(2,6));window(122,184,(D+3,D+4),(2,6))
window(86,184,(Bk+3,Bk+4),(3,6));window(86,184,(Ak+3,Ak+4),(3,6))
window(104,130,(HO+3,HO+4),(3,4));window(132,170,(HO+3,HO+4,HO+5),(3,4));window(26,100,(G+4,),(1,5))
window(173,184,(BR+3,BR+4,BR+5),(5,6),'cyan_stained_glass',zmin=2)
for z in range(-4,5):              # bridge front window
    for y in (BR+3,BR+4,BR+5):
        a=[x for x in range(160,190) if I[x,y,z+C]]
        if a:
            x=min(a)-1;k=0
            while body[x-k,y,z+C] and k<5:k+=1
            if k<5:
                for q in range(k):A[x-q,y,z+C]=b('cyan_stained_glass')
# ---------- the hull closes in step by step: fill the inside corners with stairs so that it reads as a sloping wall
CL=np.array(['glass' in p or 'lantern' in p or 'bulb' in p for p in PAL]);floors=np.zeros(H,bool);floors[list(FL.values())]=1;n_sl=0
hull_=SOL&~I
for s in (1,-1):
    o='south' if s>0 else 'north'
    solid=hull_&(A>0)&~CL[A]
    out=np.roll(solid,-s,2);dn=np.roll(solid,1,1);dn[:,1:][:,floors[:-1]]=0;up=np.roll(solid,-1,1)
    fr=I&(A==0);inn=np.roll(fr,s,2);opn=I&~hull_          # the next cell inboard is open, so this is the edge of a step
    dn_in=np.roll(np.roll(opn,1,1),s,2);up_in=np.roll(np.roll(opn,-1,1),s,2);sd=(Z*s>3)
    lo_=fr&sd&out&dn&inn&dn_in;hi_=fr&sd&out&up&inn&up_in&~lo_
    A[lo_]=b(f'smooth_quartz_stairs[facing={o},half=bottom]');A[hi_]=b(f'smooth_quartz_stairs[facing={o},half=top]');n_sl+=int(lo_.sum()+hi_.sum())
print('hull slope stairs',n_sl)
# ---------- engines
info={}
S2=cnt>=4
# bow intake: free cells of the pod ring
rr=(Y>18)&(Y<33)&(AZ<9)&(X<24)&(cnt<3)
filled=np.zeros_like(rr)
for x in range(0,24):
    hf=nd.binary_fill_holes(S2[x,15:36,C-12:C+13]);filled[x,15:36,C-12:C+13]=hf&~S2[x,15:36,C-12:C+13]
fx=np.where(filled.any((1,2)))[0];xb=int(fx.max());ce=np.argwhere(filled[min(xb,8)])
cy,cz=ce.mean(0);rad=(len(ce)/np.pi)**.5;info['bow']=[int(fx.min()),xb,float(cy),float(cz-C),float(rad)]
for x in range(xb+1,xb+2):
    for y in range(15,36):
        for z in range(C-12,C+13):
            r=((y-cy)**2+(z-cz)**2)**.5
            if r<rad+.5:
                A[x,y,z]=b('sea_lantern' if r<1.6 else 'polished_blackstone' if r>rad-1 else 'black_concrete')

# stern: hot core on the recessed face
EY=46
for y in range(EY-10,EY+11):
    for z in range(-10,11):
        r=((y-EY)**2+z*z)**.5
        if r>9.3:continue
        a=np.where(S2[200:246,y,z+C])[0]
        if not len(a):continue
        x=200+a.max()
        if x<228:continue
        if x>241:A[242:248,y,z+C]=0;x=241
        A[x,y,z+C]=b('light_blue_stained_glass' if 2.2<r<7 else 'sea_lantern' if r<=2.2 else 'waxed_copper_block' if r<8.2 else 'polished_blackstone')
        if 2.2<r<7 and not I[x-1,y,z+C]:A[x-1,y,z+C]=b('sea_lantern')
        info['stern_x']=max(info.get('stern_x',0),int(x))
# fins: gold emblem + MMU lettering on the outermost skin
F={'M':['X...X','XX.XX','X.X.X','X...X','X...X'],'U':['X..X','X..X','X..X','X..X','XXXX']}
def paint(x,y,s,mat):
    a=[z for z in range(20,W-C) if body[x,y,C+s*z]]
    if a:
        z=max(a);A[x,y,C+s*z]=b(mat)
        if z+1<W-C and A[x,y,C+s*(z+1)]:A[x,y,C+s*(z+1)]=0
rows=[''.join(p)for p in zip(*[[r+'.' for r in F[c]] for c in 'MMU'])]
for s in (1,-1):
    for j,r in enumerate(rows):
        for i,ch in enumerate(r):
            x=TXT[0]+(i if s>0 else len(r)-2-i)
            if ch=='X':paint(x,TXT[1]-j,s,'polished_blackstone')
    for dx in range(-3,4):
        for dy in range(-3,4):
            r=(dx*dx+dy*dy)**.5
            if r<=3.2:paint(EMB[0]+dx,EMB[1]+dy,s,'gold_block' if r>1.5 or r<.5 else 'raw_gold_block')
# running lights: rows along the keel, flanks and under the roof overhang
nl=0
for x in range(8,236):
    if x%8!=4:continue
    for az in (0,8,16,24,31):
        for s in ((1,-1) if az else (1,)):
            ys=np.where(cnt[x,:,C+s*az]>=4)[0]
            if len(ys) and 15<ys[0]<60 and A[x,ys[0],C+s*az]!=GL:A[x,ys[0],C+s*az]=b('sea_lantern');nl+=1
    for y in (26,37,45):
        for s in (1,-1):
            zs=[z for z in range(5,45) if cnt[x,y,C+s*z]>=4]
            if zs and A[x,y,C+s*max(zs)]!=GL and not (y==45 and x>84):A[x,y,C+s*max(zs)]=b('sea_lantern');nl+=1
print('running lights',nl)
json.dump(info,open('info.json','w'));print(info)

# ================================================================ checks
# states.json/defaults.json are the full tables read out of the game; blockinfo.json is the part of them this ship uses and is enough to rebuild it
INF=json.load(open('states.json')) if os.path.exists('states.json') else {};DFL=json.load(open('defaults.json')) if INF else {}
_bi=os.path.join(os.path.dirname(os.path.abspath(__file__)),'blockinfo.json');KNOWN={} if INF or not os.path.exists(_bi) else json.load(open(_bi));USED={}
def info_of(p):
    if p not in USED:USED[p]=KNOWN[p] if p in KNOWN else look_up(p)
    return USED[p]
def look_up(p):                             # emission, light dampening, collision (lowest, highest), full cube
    n_,_,q_=p.partition('[');n_=n_ if ':' in n_ else 'minecraft:'+n_
    if n_ not in DFL:return [0,0 if p=='air' else 15,0.,0. if p=='air' else 1.,p!='air']
    pr=dict(DFL[n_]);pr.update(dict(k.split('=') for k in q_.rstrip(']').split(',') if k))
    return INF.get(f"{n_}[{','.join(sorted(f'{k}={v}' for k,v in pr.items()))}]") or [0,15,0.,1.,True]
def tables():
    t=[info_of(p) for p in PAL];return [np.array([q[k] for q in t]) for k in range(5)]
Tem,Tda,Tlo,Thi,Tfu=tables()
# ---- 1. doors: the leaves need solid wall to slide into and a clear opening
bad=[]
for x,y,z in kit.SEAL:
    if not Tfu[A[x,y,z+C]]:bad.append((x,y,z,PAL[A[x,y,z+C]]))
for d in DOORS:
    r=d['w']//2
    for k in range(-r,r+1):
        for y in range(d['y'],d['y']+d['h']):
            c=(d['x']+k,y,d['z']+C) if d['axis']=='z' else (d['x'],y,d['z']+k+C)
            if A[c]:bad.append(('blocked',)+c+(PAL[A[c]],))
print('door pockets / openings wrong:',len(bad),bad[:8])
# ---- 2. walking: feet cell free, head cell free, something to stand on, stairs and slabs one step up
hi=Thi[A];lo=Tlo[A];lad=np.array(['ladder' in p for p in PAL])[A];trap=np.array(['oak_trapdoor' in p for p in PAL])[A]
free=(hi<=.13)|(lo>=.8)|lad|trap                     # carpets, plants, signs do not stop anybody
def walk(starts):
    from collections import deque
    reach=np.zeros_like(free);q=deque(starts)
    for s in starts:reach[s]=1
    ins=I|lad|trap
    while q:
        x,y,z=q.popleft();up=[]
        if lad[x,y,z] or trap[x,y,z]:up+=[(x,y+1,z),(x,y-1,z)]
        elif free[x,y-1,z]:up.append((x,y-1,z))
        for dx,dz in((1,0),(-1,0),(0,1),(0,-1)):
            up.append((x+dx,y,z+dz))
            if not free[x,y-1,z] and free[x,y+2,z]:up.append((x+dx,y+1,z+dz))
        for n in up:
            if ins[n] and not reach[n] and free[n] and free[n[0],n[1]+1,n[2]]:reach[n]=1;q.append(n)
    return reach
pads=[((L_['x0']+L_['x1'])//2,f_+1,(L_['z0']+L_['z1'])//2+C) for L_ in LIFTS for _,_,f_ in L_['stops']]
reach=walk([(112,D+1,C)]);print('without lifts unreachable:',[r[1] for r in ROOMS if not reach[max(0,r[2]-3):r[2]+4,r[3]:r[3]+2,max(0,C+r[4]-3):C+r[4]+4].any()])
miss=[p for p in pads if not reach[p]];print('lift platforms not reached on foot',miss)
bad=[r for r in ROOMS if not reach[max(0,r[2]-3):r[2]+4,r[3]:r[3]+2,max(0,C+r[4]-3):C+r[4]+4].any()];print('rooms',len(ROOMS),'unreachable',bad)
# ---- 3. closed voids behind ceilings and walls become solid
solid_air=(A==0)
la,_=nd.label(solid_air&I);ids=np.unique(la[reach]);dead=I&solid_air&~np.isin(la,ids[ids>0]);print('sealed voids filled',int(dead.sum()));A[dead]=b('white_concrete')
# ---- 4. every deck has a floor under it
OPEN=lambda x,y,z:(y==Ak and x<=82) or (y==Ak and x>=192) or any(X0-1<=x<=X0+8 and -9<=z<=-7 for X0 in (109,)) or (y==D and 90<=x<=98 and -7<=z<=-5)
gap=[]
for k,f_ in FL.items():
    for x in range(L):
        for z in range(-31,32):
            if I[x,f_+1,z+C] and A[x,f_+1,z+C]==0 and hi[x,f_,z+C]<.4 and PAL[A[x,f_,z+C]]!='minecraft:water' and not (k=='H' and x>=186) and not OPEN(x,f_,z) and not (k in('H',) and x<100) and (reach[x,f_+1,z+C]):gap.append((k,x,z))
print('floor gaps',len(gap),gap[:10])
# ---- 5. light: no block a monster could spawn on
def lightmap():
    Tem,Tda,*_=tables();em=Tem[A];da=np.maximum(1,Tda[A]);l=em.copy()
    for k in range(15):
        mx=l.copy()
        for ax in range(3):
            for sg in(1,-1):mx=np.maximum(mx,np.roll(l,sg,ax)-da)
        l=np.maximum(mx,em)
    return l
sup=np.roll(hi>=.45,1,1)
for it in range(5):
    l=lightmap();dk=np.argwhere(reach&sup&(l<=1));print('dark floor cells',len(dk))
    if not len(dk):break
    used=np.zeros_like(I)
    for x,y,z in dk:
        if used[x,y,z] or not Tfu[A[x,y-1,z]] or not body[x,y-1,z] or surf[x,y-1,z] or A[x,y-1,z]==GL:continue
        A[x,y-1,z]=b('sea_lantern');used[max(0,x-6):x+7,y-3:y+4,max(0,z-6):z+7]=1
if len(dk):print('dark on',np.unique([PAL[A[x,y-1,z]].split('[')[0] for x,y,z in dk],return_counts=True),dk[:5].tolist())
# ---- 5b. nothing may change by itself after building: water has to be contained, grass needs light from above
nm=[p.replace('minecraft:','').split('[')[0] for p in PAL];wt=np.array([n=='water' for n in nm]);Tem,Tda,Tlo,Thi,Tfu=tables()
okw=Tfu|wt|np.array(['waterlogged=true' in p or n in('bubble_column','kelp','kelp_plant','seagrass','tall_seagrass','barrier') or any(k in n for k in('glass','coral','sea_pickle','farmland','ice')) for p,n in zip(PAL,nm)])
lk=[(int(x),int(y),int(z-C),nm[A[x+a,y+q,z+c]]) for x,y,z in np.argwhere(wt[A]) for a,q,c in((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,-1,0)) if not okw[A[x+a,y+q,z+c]]]
print('water that would spread',len(lk),lk[:8])
cv=np.array([n in('grass_block','mycelium','podzol') for n in nm])[A]&np.roll(((Thi>=.4)&~np.array(['glass' in n for n in nm])|wt)[A],-1,1);print('grass under solid blocks -> dirt',int(cv.sum()));A[cv]=b('coarse_dirt')
# ---- 6. hull stays tight
plug=(A==0)&~I&nd.binary_dilation((A==0)&I);pc=np.argwhere(plug);print('hull gaps plugged',len(pc),pc[:6].tolist())
A[plug]=b('smooth_quartz');A[plug&nd.binary_dilation(glass,B26)]=GL
ex,_=nd.label(np.pad((A==0),1,constant_values=True));ex=(ex==ex[0,0,0])[1:-1,1:-1,1:-1];lk=np.argwhere(ex&I);print('hull leak cells',len(lk),lk[:5].tolist())
# ---- 7. outside identical to the first version (apart from its two beam shafts, which are closed now)
if os.path.exists('old_ship0.npz'):
    oA=np.load('old_ship0.npz')['A'];oP=json.load(open('old_pal.json'));mp=np.array([P(p) if p!='air' else 0 for p in oP]);df=(mp[oA]!=A)&~I&(nd.binary_dilation(ex,B26))
    dc=np.argwhere(df);dc=dc[~((np.abs(dc[:,0]-112)<=2)&(np.abs(dc[:,2]-C)<=5))];print('outside blocks changed',len(dc),dc[:6].tolist())
# ---- 8. passages: narrowest free width along corridors and the hall
for k in('D','B','A','H'):
    f_=FL[k];fr=free[:,f_+1]&free[:,f_+2]&reach[:,f_+1];w=[]
    for x in range(31 if k=='D' else 28 if k in 'BA' else 106,186 if k!='H' else 167):
        z=C;
        if not fr[x,z]:continue
        a_=z
        while fr[x,a_-1]:a_-=1
        b2=z
        while fr[x,b2+1]:b2+=1
        w.append((b2-a_+1,x))
    print(k,'narrowest passage on the axis',min(w))
# ---- 9. block states exist
rep=json.load(open('blocks.json')) if os.path.exists('blocks.json') else None;err=[]
for p in PAL[1:] if rep else []:
    n_,_,pr=p.partition('[')
    if n_ not in rep:err.append(p);continue
    for kv in filter(None,pr.rstrip(']').split(',')):
        k,v=kv.split('=')
        if v not in rep[n_].get('properties',{}).get(k,[]):err.append(p)
print('invalid states',err)
# ---- 10. room lighting: invisible light blocks where the lamps leave the floor dim; cinema, reactor and garden stay moody
from collections import deque
LT=b('light[level=15]');doorc={(d['x']+k,y,d['z']+C) if d['axis']=='z' else (d['x'],y,d['z']+k+C) for d in DOORS for k in range(-(d['w']//2),d['w']//2+1) for y in range(d['y'],d['y']+d['h'])}
tgt=np.where(I,11,0).astype(int)
for name,lv in (('극장',6),('수족관',8),('천체 관측실',7),('서버실',8),('홀로 시뮬레이션실',9),('반응로실',9),('반응로 관제 통로',9),('캐노피 정원',9),('캐노피 라운지',9),('조종실',9),('선수 터빈실',9),('게임 라운지',8)):
    r=next(q for q in ROOMS if q[1]==name);x,y,z=r[2],r[3],r[4]+C;s0=min(((a,y,c) for a in range(x-9,x+10) for c in range(z-9,z+10) if reach[a,y,c] and (a,y,c) not in doorc),key=lambda p:abs(p[0]-x)+abs(p[2]-z));q=deque([s0]);seen={s0}
    while q:
        a,_,c=q.popleft()
        for n in((a+1,y,c),(a-1,y,c),(a,y,c+1),(a,y,c-1)):
            if n not in seen and n not in doorc and reach[n]:seen.add(n);q.append(n)
    for a,_,c in seen:tgt[a,y-1:y+9,c]=lv
shaft_=np.zeros_like(I)
for L_ in LIFTS:shaft_[L_['x0']:L_['x1']+1,:,L_['z0']+C:L_['z1']+C+1]=1
nl=0;LV=[0]+[b(f'light[level={k}]') for k in range(1,16)];l=lightmap();print('dim floor cells before',int((reach&sup&(l<tgt)).sum()))
def hang(c,lv):
    global nl
    if A[c]==0 and I[c] and not shaft_[c] and tuple(map(int,c)) not in doorc:A[c]=LV[min(15,lv)];nl+=1;return True
# an even layer at eye height (every second cell), so that no lamp-like patches show on the walls; what stays dim gets its own light
for x,y,z in np.argwhere(reach&sup&(l<tgt)):
    if (x+z)%2==0:hang((x,y+1,z),tgt[x,y,z]+2)
for it in range(6):
    l=lightmap();dk=np.argwhere(reach&sup&(l<tgt))
    if not len(dk):break
    k0=nl
    for x,y,z in dk:
        for h in (1,2,0,3):
            if hang((x,y+h,z),tgt[x,y,z]+h+(1 if h==0 else 0)):break
    if nl==k0:break
l=lightmap();print('light blocks',nl,'floor cells below target',int((reach&sup&(l<tgt)).sum()))
used,ct=np.unique(A,return_counts=True);print('blocks',int((A>0).sum()),'palette',len(used))
if INF:json.dump(USED,open('blockinfo.json','w'),separators=(',',':'),sort_keys=True)
np.savez_compressed('ship0.npz',A=A,I=I,SOL=body,reach=reach);json.dump(PAL,open('pal.json','w'))
NB={k:v for k,v in NBT.items() if A[k]}
json.dump([[list(map(int,k)),v] for k,v in NB.items()],open('signs.json','w'),ensure_ascii=False)
json.dump([[r[0],r[1],int(r[2]),int(r[3]),int(r[4])] for r in ROOMS],open('rooms.json','w'),ensure_ascii=False)
json.dump(dict(doors=DOORS,texts=TEXTS,lifts=LIFTS,fish=FISH,museum=MUSEUM,suits=SUITS),open('parts.json','w'),ensure_ascii=False,indent=0,default=int)

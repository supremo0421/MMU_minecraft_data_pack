"""Shared writer for the data pack: NBT, functions, display entities."""
import numpy as np,json,struct,gzip,os,shutil,math,hashlib
d=np.load('ship0.npz');A=d['A'];SOL=d['SOL'];INT=d['I'];PAL=json.load(open('pal.json'));info=json.load(open('info.json'));parts=json.load(open('parts.json',encoding='utf8'))
SG={tuple(k):v for k,v in json.load(open('signs.json',encoding='utf8'))};L,H,W=A.shape;C=W//2;CX=112
FL={'G':22,'D':31,'B':40,'A':49,'H':60,'BR':74};HO=60
OUT='pack';shutil.rmtree(OUT,ignore_errors=True)
def w(p,t):
    p=f'{OUT}/{p}';os.makedirs(os.path.dirname(p),exist_ok=True)
    open(p,'w',encoding='utf8',newline='\n').write(t if isinstance(t,str) else json.dumps(t,ensure_ascii=False,indent=1))
def fn(n,lines):w(f'data/mmu/function/{n}.mcfunction','\n'.join(lines if isinstance(lines,list) else [l.strip() for l in lines.strip().splitlines()])+'\n')
# ---- NBT
def s_(t):b=t.encode();return struct.pack('>H',len(b))+b
def tag(v):
    if isinstance(v,bool):return 1,struct.pack('>b',v)
    if isinstance(v,int):return 3,struct.pack('>i',v)
    if isinstance(v,str):return 8,s_(v)
    if isinstance(v,list):
        ts=[tag(e) for e in v];t=ts[0][0] if ts else 0;return 9,struct.pack('>bi',t,len(v))+b''.join(e[1] for e in ts)
    return 10,b''.join(struct.pack('>b',tag(e)[0])+s_(k)+tag(e)[1] for k,e in v.items())+b'\0'
def state(s):
    n,_,p=s.partition('[');r={'Name':n}
    if p:r['Properties']=dict(q.split('=') for q in p[:-1].split(','))
    return r
CW={'north':'east','east':'south','south':'west','west':'north'}
def turn(st,r):
    if 'Properties' not in st:return st
    p=dict(st['Properties'])
    for _ in range(r):
        q={}
        for a,v in p.items():
            if a=='facing':v=CW.get(v,v)
            elif a=='axis':v={'x':'z','z':'x'}.get(v,v)
            q[CW.get(a,a)]=v
        p=q
    return {'Name':st['Name'],'Properties':p}
def snbt_state(st):return st['Name']+('['+','.join(f'{k}={v}' for k,v in st['Properties'].items())+']' if 'Properties' in st else '')
# One pre-rotated template per direction: /place template tests pos+size for loaded chunks WITHOUT applying the
# rotation, so a rotated 8x123 slice would demand chunks up to 123 blocks outside the ship and fail silently.
rot=[lambda x,z:(x,z),lambda x,z:(-z,x),lambda x,z:(-x,-z),lambda x,z:(z,-x)];YAW=[0,90,180,-90]
def template(name,x0,x1,y0,y1,z0,z1,keep=None):
    """blocks of the box (ship coordinates, z already +C) as four rotated structures; returns the block count"""
    sub=A[x0:x1+1,y0:y1+1,z0:z1+1];m=sub>0
    here=sorted((k,v) for k,v in SG.items() if x0<=k[0]<=x1 and y0<=k[1]<=y1 and z0<=k[2]<=z1)
    key=hashlib.sha1(repr((sub.shape,x0,y0,z0,[PAL[i] for i in np.unique(sub)],here)).encode()+sub.astype('<i2').tobytes()).hexdigest()[:16]
    dst=lambda r:f'{OUT}/data/mmu/structure/s{r}/{name}.nbt'
    for r in range(4):os.makedirs(os.path.dirname(dst(r)),exist_ok=True)
    if all(os.path.exists(f'tcache/{key}_{r}') for r in range(4)):    # unchanged since the last run
        for r in range(4):shutil.copyfile(f'tcache/{key}_{r}',dst(r))
        return int(m.sum())
    os.makedirs('tcache',exist_ok=True)
    ids=np.unique(sub[m]);mp={int(i):j for j,i in enumerate(ids)};bl=[]
    pos=np.argwhere(m);pos=pos[np.lexsort((pos[:,2],pos[:,0],pos[:,1]))]
    for x,y,z in pos.tolist():
        e={'state':mp[int(sub[x,y,z])],'pos':[x,y,z]};k=(x+x0,y+y0,z+z0)
        if k in SG:e['nbt']=SG[k]
        bl.append(e)
    sx,sy,sz=sub.shape
    for r in range(4):
        cs=[rot[r](x,z) for x in (0,sx-1) for z in (0,sz-1)];mx=min(c[0] for c in cs);mz=min(c[1] for c in cs);rb=[]
        for e in bl:
            x,y,z=e['pos'];a_,b_=rot[r](x,z);rb.append({**e,'pos':[a_-mx,y,b_-mz]})
        rb.sort(key=lambda e:(e['pos'][1],e['pos'][0],e['pos'][2]))
        root={'DataVersion':4903,'size':[sx,sy,sz] if r%2==0 else [sz,sy,sx],'palette':[turn(state(PAL[i]),r) for i in ids],'blocks':rb,'entities':[]}
        q=gzip.compress(b'\x0a\0\0'+tag(root)[1],9,mtime=0);open(dst(r),'wb').write(q);open(f'tcache/{key}_{r}','wb').write(q)
    return len(bl)
def rel(v):return '~' if abs(v)<1e-9 else f'~{v:g}'
def at(r,x,y,z):a,b=rot[r](x-CX,z-C);return f'{rel(a)} {rel(y)} {rel(b)}'
def corner(r,x0,x1,z0,z1):
    ps=[rot[r](x-CX,z-C) for x in (x0,x1) for z in (z0,z1)];return min(p[0] for p in ps),min(p[1] for p in ps)
def place(r,name,x0,x1,y,z0,z1):a,b=corner(r,x0,x1,z0,z1);return f'place template mmu:s{r}/{name} {rel(a)} {rel(y)} {rel(b)} none none 1.0 0 strict'
def bydir(line):return [f'execute if score @s mmu.v matches {r} {line(r)}' for r in range(4)]
# ---- entities, written in ship axes: run them at the ship marker, which carries the ship's yaw
MSG='{text:"[MMU] ",color:"aqua"}'
def say(sel,t,c='white'):return f'tellraw {sel} [{MSG},{{text:"{t}",color:"{c}"}}]'
f3=lambda v:f'{v:.3f}'.rstrip('0').rstrip('.') if '.' in f'{v:.3f}' else f'{v:.3f}'
vec=lambda v:'['+','.join(f3(q)+'f' for q in v)+']'
def loc(v):v=f3(v);return '^' if v in('0','-0') else '^'+v
def tags(t):return '['+','.join('"'+a+'"' for a in t)+']'
P_=['mmu.part','mmu.new']
FACE={'south':0,'west':90,'north':180,'east':-90}
def body(t,s,q='[0f,0f,0f,1f]'):return f'transformation:{{translation:{vec(t)},left_rotation:{q},scale:{vec(s)},right_rotation:[0f,0f,0f,1f]}}'
def bstate(b):
    st=state(b if ':' in b else 'minecraft:'+b);return '{Name:"'+st['Name']+'"'+(',Properties:{'+','.join(f'{k}:"{v}"' for k,v in st['Properties'].items())+'}' if 'Properties' in st else '')+'}'
def extent(t,s,q='[0f,0f,0f,1f]'):
    """width and height around the origin that hold the box however the entity is turned; None if it hangs below the origin"""
    x,y,z,w=[float(v.rstrip('f')) for v in q.strip('[]').split(',')];R=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]
    c=[[t[i]+sum(R[i][j]*s[j]*u[j] for j in range(3)) for i in range(3)] for u in ((a,b,d) for a in (0,1) for b in (0,1) for d in (0,1))]
    return None if min(p[1] for p in c)<-.45 else (2*max(math.hypot(p[0],p[2]) for p in c)+.2,max(0,max(p[1] for p in c))+.2)
def size(c):return f'width:{f3(c[0])}f,height:{f3(c[1])}f,' if c else ''   # a display without a size is drawn even when it is behind the camera
def box_nbt(tg,b,t,s,yaw=0,extra='',vr=.8,lit=True,q='[0f,0f,0f,1f]',cull=None):
    if cull is None and vr<=2 and 'interpolation_duration' not in extra:cull=extent(t,s,q)
    return f'{{Tags:{tags(tg)},Rotation:[{f3(yaw)}f,0f],{size(cull)}block_state:{bstate(b)},{"brightness:{sky:15,block:15}," if lit else ""}view_range:{f3(vr)}f,{body(t,s,q)}{extra}}}'
def box(x,y,z,tg,b,t,s,**k):return f'summon block_display {loc(x-CX)} {loc(y)} {loc(z)} '+box_nbt(P_+tg,b,t,s,**k)
def esc(t):return t.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')
def comp(lines,bold=False):
    """[(text,colour)] -> SNBT component list; {name} inside a text becomes the score #name"""
    import re
    out=[]
    for i,(t,c) in enumerate(lines):
        if i:out.append('"\\n"')
        for p in re.split(r'(\{\w+\})',t):
            if not p:continue
            if p=='{clock}':out+=[f'{{score:{{name:"#hh",objective:"mmu.v"}},color:"{c}"}}',f'{{text:":",color:"{c}"}}',f'{{nbt:"mm",storage:"mmu:hud",interpret:true,color:"{c}"}}']
            elif p=='{moon}':out.append(f'{{nbt:"moon",storage:"mmu:hud",interpret:true,color:"{c}"}}')
            elif p[0]=='{' and p[-1]=='}':out.append(f'{{score:{{name:"#{p[1:-1]}",objective:"mmu.v"}},color:"{c}"}}')
            else:out.append(f'{{text:"{esc(p)}",color:"{c}"}}')
    return '['+','.join(['""']+out)+']'
def px(c):                                     # upper bound for the longest line of a component list, in font pixels
    import re
    w,m=0,0
    for t in re.findall(r'"\\n"|text:"(?:[^"\\]|\\.)*"|score:|nbt:',c):
        if t=='"\\n"':w=0
        else:w+=60 if t[-1]==':' else sum(9 if ord(q)>0x2e80 else 7 for q in t[6:-1]);m=max(m,w)
    return m+8
def text(x,y,z,tg,comp_,s,face='south',align='center',width=400,bg=0,vr=.5,extra='',cull=None):
    if cull is None:cull=(min(width,px(comp_))*.025*s+.5,(comp_.count('\\n')+3)*.25*s+.3)
    return f'summon text_display {loc(x-CX)} {loc(y)} {loc(z)} {{Tags:{tags(P_+tg)},Rotation:[{FACE[face] if isinstance(face,str) else face}f,0f],{size(cull)}text:{comp_},alignment:"{align}",line_width:{width},background:{bg},brightness:{{sky:15,block:15}},view_range:{f3(vr)}f,{body((0,0,0),(s,s,s))}{extra}}}'
def click(x,y,z,wd,h,act,grp=()):return f'summon interaction {loc(x-CX)} {loc(y)} {loc(z)} {{Tags:{tags(P_+list(grp)+["mmu.btn","mmu.a."+act])},width:{f3(wd)}f,height:{f3(h)}f,response:1b}}'
YAWS=[f'execute if score @s mmu.v matches {r} as @e[tag=mmu.new] at @s run rotate @s ~{YAW[r]} ~' for r in (1,2,3)]
ADOPT=['scoreboard players operation @e[tag=mmu.new] mmu.id = @s mmu.id','tag @e[tag=mmu.new] remove mmu.new']

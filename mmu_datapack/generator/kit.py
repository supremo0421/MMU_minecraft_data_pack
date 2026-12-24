"""Building kit for the interior: rooms, walls, sliding doors, screens and furniture.

Coordinates are ship coordinates (x bow->stern, y up, zz = z-C).  Inside a Room the axes are
u = bow->stern, v = corridor->hull, h = height above the floor block (1 = first free layer).
Direction tokens in block strings: {o} towards the hull, {i} towards the corridor, {f} bow, {a} stern.
"""
from hull import *
NBT={}                                     # (x,y,z) -> block entity data
DOORS=[];TEXTS=[];ROOMS=[];SEAL=[]         # sliding doors, text panels, room list, cells that must stay solid
OP={'north':'south','south':'north','east':'west','west':'east'}
def tok(s,side):
    o='south' if side>0 else 'north'
    return s.replace('{o}',o).replace('{i}',OP[o]).replace('{f}','west').replace('{a}','east')
def items(kind,txt):
    out=[]
    for k,t in enumerate(txt.split(',')):
        if t:
            n,_,q=t.partition('*');out.append({'Slot':k,'id':'minecraft:'+n,'count':int(q or 1)})
    return {'id':'minecraft:'+kind,'Items':out}
def cell(x,y,zz,t,over=False,force=False):
    """one block; 'name[props]@item,item*3' also fills a shelf, barrel or chest"""
    if not (force or I[x,y,zz+C]):return False
    if A[x,y,zz+C] and not (over or force):return False
    t,_,it=t.partition('@');n_=t.split('[')[0]
    if n_ in('decorated_pot','pink_petals') and 'facing=' not in t:t=f'{n_}[facing=north,{t.partition("[")[2] or "]"}'.replace(',]',']')   # stated, so that it turns with the ship
    if t=='air':A[x,y,zz+C]=0;return True
    A[x,y,zz+C]=b(t);NBT.pop((x,y,zz+C),None)
    if it:
        n=t.split('[')[0];NBT[(x,y,zz+C)]=items('shelf' if n.endswith('_shelf') else 'chest' if 'chest' in n else n,it)
    return True
def sign(x,y,zz,facing,lines,hang=False):
    t=f'pale_oak_wall_hanging_sign[facing={facing}]' if hang else f'pale_oak_wall_sign[facing={facing}]'
    if cell(x,y,zz,t,over=True):
        m=(([''] if len(lines)<4 else [])+list(lines)+['','',''])[:4]
        txt={'messages':m,'color':'cyan','has_glowing_text':True}
        NBT[(x,y,zz+C)]={'id':'minecraft:hanging_sign' if hang else 'minecraft:sign','front_text':txt,'back_text':txt,'is_waxed':True}
def text(x,y,zz,face,scale,lines,kind='',align='center',width=400,bg=0):
    """floating text panel; lines = [(text,colour) | [parts]]; y is the bottom edge"""
    TEXTS.append(dict(x=x,y=y,z=zz,face=face,scale=scale,lines=lines,kind=kind,align=align,width=width,bg=bg))
# ---------------------------------------------------------------- walls and doors
def wallz(f,x0,x1,zz,top,mat='white_concrete',base='gray_concrete'):
    for x in range(x0,x1+1):
        for y in range(f+1,top+1):cell(x,y,zz,base if y==f+1 else mat,over=True)
def wallx(f,x,z0,z1,top,mat='white_concrete',base='gray_concrete'):
    for zz in range(min(z0,z1),max(z0,z1)+1):
        for y in range(f+1,top+1):cell(x,y,zz,base if y==f+1 else mat,over=True)
def door(axis,f,x,zz,w=3,h=3,kind='room',frame='polished_blackstone',lamp='sea_lantern'):
    """sliding door; axis 'z' = wall across z (corridor wall), 'x' = bulkhead. (x,zz) is the centre of the opening"""
    r=w//2
    for k in range(-r-1,r+2):
        for y in range(f+1,f+h+2):
            a,c=(x+k,zz) if axis=='z' else (x,zz+k)
            if abs(k)<=r and y<=f+h:cell(a,y,c,'air',over=True)
            else:cell(a,y,c,lamp if k==0 else frame,over=True)
        if abs(k)<=r:
            a,c=(x+k,zz) if axis=='z' else (x,zz+k);cell(a,f,c,'polished_andesite',over=True)
    # the leaves slide into the wall: those cells have to stay full blocks
    for k in range(r+1,2*r+2):
        for s in (1,-1):
            for y in range(f+1,f+h+1):SEAL.append((x+s*k,y,zz) if axis=='z' else (x,y,zz+s*k))
    DOORS.append(dict(axis=axis,x=x,y=f+1,z=zz,w=w,h=h,kind=kind))
def bulkhead(deck,x,top=None,kind='section',w=5,h=4,z0=-40,z1=40):
    f=FL[deck];top=top or NEXT[deck]-2
    wallx(f,x,z0,z1,top)
    if kind:door('x',f,x,0,w,h,kind)
# ---------------------------------------------------------------- corridor
def corridor(deck,x0,x1,sides=(1,-1),lamps=True):
    f=FL[deck];ac=ACC[deck];top=NEXT[deck]-2
    for x in range(x0,x1+1):
        rib=x%6==0
        for zz in range(-2,3):
            cell(x,f,zz,'white_concrete' if abs(zz)<2 else 'sea_lantern' if x%8==4 else 'light_gray_concrete',over=True)
            for y in range(f+5,top+1):
                cell(x,y,zz,('polished_andesite' if rib else 'sea_lantern' if zz==0 and x%6 in(2,3,4) and lamps else 'smooth_quartz') if y==f+5 else 'white_concrete',over=True)
        for s in sides:
            o='south' if s>0 else 'north'
            cell(x,f+4,2*s,f'{"polished_andesite" if rib else "smooth_quartz"}_stairs[facing={o},half=top]')
            cell(x,f,3*s,'gray_concrete',over=True)
            for y in range(f+1,top+1):
                h=y-f;cell(x,y,3*s,'polished_andesite' if rib else 'gray_concrete' if h==1 else f'{ac}_concrete' if h==3 else 'white_concrete',over=True)
# ---------------------------------------------------------------- rooms
class Room:
    def __init__(s,deck,name,x0,x1,side=1,z0=4,h=5,z1=40,mark=None):
        s.deck,s.name,s.x0,s.x1,s.side,s.z0,s.z1,s.h=deck,name,x0,x1,side,z0,z1,h
        s.f=FL[deck];s.w=x1-x0+1;s.C='dark_prismarine'
        if name:ROOMS.append((deck,name,(x0+x1)//2 if mark is None else mark[0],s.f+1,side*(z0+2) if mark is None else mark[1]))
    def xyz(s,u,v,h):return s.x0+u,s.f+h,s.side*(s.z0+v)
    def depth(s,u,h=1):
        v=0
        while s.z0+v<=s.z1 and I[s.x0+u,s.f+h,C+s.side*(s.z0+v)]:v+=1
        return v
    def p(s,u,v,h,t,over=False):
        x,y,z=s.xyz(u,v,h);return cell(x,y,z,tok(t,s.side),over)
    def fill(s,u0,u1,v0,v1,h0,h1,t,over=False):
        for u in range(u0,u1+1):
            for v in range(v0,v1+1):
                for h in range(h0,h1+1):s.p(u,v,h,t(u,v,h) if callable(t) else t,over)
    def floor(s,t):
        for u in range(s.w):
            for v in range(0,s.z1-s.z0+1):
                x,y,z=s.xyz(u,v,0)
                if I[x,y,z+C]:cell(x,y,z,tok(t(u,v) if callable(t) else t,s.side),over=True)
        return s
    def ceil(s,h=None,base='white_concrete',rib='light_gray_concrete',lamp='sea_lantern',du=4,dv=4,ou=2,ov=2):
        """dropped ceiling: free height h, light grid"""
        h=h or s.h;s.h=h
        for u in range(s.w):
            for v in range(0,s.z1-s.z0+1):
                t=lamp if (u%du==ou and v%dv==ov) else rib if (rib and (u%du==(ou+2)%du or v%dv==(ov+2)%dv)) else base
                s.p(u,v,h+1,t)
        return s
    def plan(s,art,lg,u0=0,v0=0):
        """art: one text row per v, one character per u; lg[char] = 'h1|h2|h3...' (empty = skip)"""
        rows=[r for r in art.strip('\n').split('\n')]
        for v,r in enumerate(rows):
            for u,ch in enumerate(r.rstrip()):
                if ch in ' .':continue
                t=lg.get(ch) or LG.get(ch)
                if t is None:raise KeyError(f'{s.name}: no legend for {ch!r}')
                if ch=='#':
                    for h in range(1,s.h+1):s.p(u0+u,v0+v,h,t)
                    continue
                for h,q in enumerate(t.replace('{C}',s.C).split('|'),1):
                    if q:s.p(u0+u,v0+v,h,q)
        return s
    def text(s,u,v,h,face,scale,lines,**k):
        """face: o,i,f,a = the direction the panel looks at"""
        d=tok('{'+face+'}',s.side);text(s.x0+u,s.f+h,s.side*(s.z0+v),d,scale,lines,**k)
LG={                                       # shared furniture symbols
 '#':'white_concrete',
 '^':'{C}_stairs[facing={o},half=bottom]','v':'{C}_stairs[facing={i},half=bottom]',   # chairs: which way the sitter looks
 '<':'{C}_stairs[facing={a},half=bottom]','>':'{C}_stairs[facing={f},half=bottom]',
 'T':'smooth_quartz_slab[type=top]','L':'smooth_quartz_slab[type=top]|white_candle[candles=3,lit=true]',
 'n':'polished_blackstone_stairs[facing={i},half=top]|light_blue_stained_glass_pane[east=true,west=true]',     # desk against the corridor side
 'u':'polished_blackstone_stairs[facing={o},half=top]|light_blue_stained_glass_pane[east=true,west=true]',     # desk against the hull side
 '[':'polished_blackstone_stairs[facing={f},half=top]|light_blue_stained_glass_pane[north=true,south=true]',
 ']':'polished_blackstone_stairs[facing={a},half=top]|light_blue_stained_glass_pane[north=true,south=true]',
 'p':'chiseled_quartz_block|potted_fern','q':'chiseled_quartz_block|potted_flowering_azalea_bush',
 'B':'barrel[facing=up]','b':'barrel[facing=up]|barrel[facing=up]',
}
def bed(R,u,v,h,col,d):
    """bed with its foot at (u,v) and head one further towards d (o,i,f,a)"""
    du,dv={'o':(0,1),'i':(0,-1),'f':(-1,0),'a':(1,0)}[d]
    x,y,z=R.xyz(u,v,h);x2,y2,z2=R.xyz(u+du,v+dv,h)
    if I[x,y,z+C] and I[x2,y2,z2+C] and not A[x,y,z+C] and not A[x2,y2,z2+C]:
        R.p(u,v,h,f'{col}_bed[facing={{{d}}},part=foot]');R.p(u+du,v+dv,h,f'{col}_bed[facing={{{d}}},part=head]');return True
def tree(R,u,v,h=4,log='oak_log',leaf='oak_leaves',r=2,base=1):
    for k in range(h):R.p(u,v,base+k,log+'[axis=y]')
    for a in range(-r,r+1):
        for c in range(-r,r+1):
            for k in range(-1,r+1):
                if (a*a+c*c+(k*1.25)**2)**.5<=r+.25:R.p(u+a,v+c,base+h-1+k+(1 if r>1 else 0),f'{leaf}[persistent=true,distance=1]')
def container(x,y,zz,col,lx=6,lz=3,h=3,door='west'):
    """shipping container, min corner (x,y,zz)"""
    for a in range(lx):
        for c in range(lz):
            for k in range(h):
                end=(a==0 and door=='west') or (a==lx-1 and door=='east')
                edge=(a in(0,lx-1))+(c in(0,lz-1))+(k in(0,h-1))
                if edge==0:continue
                t=f'{col}_terracotta' if edge>=2 else ('iron_block' if end and k==1 and c==1 else f'{col}_concrete')
                if edge==1 and not end and a%2==1 and k==1:t=f'{col}_terracotta'
                cell(x+a,y+k,zz+c,t)
def crates(x,y,zz,seed,w=3,d=3,hmax=3):
    rng=np.random.default_rng(seed);K=['barrel[facing=up]','spruce_planks','light_gray_concrete','barrel[facing=up]','orange_concrete','cyan_concrete','oak_planks']
    for a in range(w):
        for c in range(d):
            for k in range(int(rng.integers(1,hmax+1))):cell(x+a,y+k,zz+c,K[int(rng.integers(len(K)))])
def pane(kind,*d):return kind+'['+','.join(f'{k}=true' for k in sorted(d))+']'
def rail(x,y,zz,edge,over=False):
    """thin guard rail: an open iron trap door on one edge (north/south/west/east) of the cell"""
    cell(x,y,zz,f'iron_trapdoor[facing={OP[edge]},half=bottom,open=true]',over)

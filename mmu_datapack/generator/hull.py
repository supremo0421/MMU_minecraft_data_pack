"""Outer hull of the MMU ship as a block array. x: bow(0)->stern(255), y up, z centred (zz = z-C)."""
import numpy as np, json, sys
from scipy import ndimage as nd
d=np.load('vox.npz');L,H,W,R=[int(v) for v in d['dims']];C=R
O=np.load('oct.npz')['O'];cnt=O.sum((3,4,5));B26=np.ones((3,3,3))
full=cnt==8;body=cnt>=4
# ---------- colours: symmetrised, per block, nearest surface sample
n1,n2=d['g1'].astype(float),d['g2'].astype(float);n=n1+n2
hc=d['c1']*n1[...,None]+d['c2']*n2[...,None]
def toblk(a):                      # half grid (|z|) -> full block grid
    f=np.concatenate([a[:,:,::-1],a],2);return f.reshape(L,2,H,2,W,2).sum((1,3,5))
N=toblk(n);RGB=np.stack([toblk(hc[...,k]) for k in range(3)],-1)
def blur(a):return nd.uniform_filter(a,3,mode='constant')
wN=N+.35*27/27*blur(N);RGB=np.stack([RGB[...,k]+.35*blur(RGB[...,k]) for k in range(3)],-1)
idx=nd.distance_transform_edt(wN<=1e-6,return_distances=False,return_indices=True)
RGB=(RGB/np.maximum(wN,1e-6)[...,None])[tuple(idx)]
lum=RGB.mean(-1);X,Y,Z=np.meshgrid(np.arange(L),np.arange(H),np.arange(W)-C,indexing='ij');AZ=np.abs(Z)
blue=(RGB[...,2]>RGB[...,0]+14)&(X<100)&(Y>=39)&(Y<=59)&(lum<150)
blue=nd.binary_opening(nd.binary_closing(blue,np.ones((5,5,5))),B26)
MAT=['smooth_quartz','polished_diorite','polished_andesite','polished_deepslate','polished_blackstone']
m=np.digitize(lum,[52,88,135,178]);m=4-m
# despeckle: majority vote over the neighbouring surface
surf=body&nd.binary_dilation(~full,B26)
votes=np.stack([nd.uniform_filter(((m==k)&surf).astype(float),3)*27+((m==k)*1.6) for k in range(5)],-1);m=votes.argmax(-1)
# ---------- shapes for stairs / slabs from the 8 octants
def shapes():
    D={'east':(1,0),'west':(-1,0),'south':(0,1),'north':(0,-1)};left={'north':'west','west':'south','south':'east','east':'north'}
    out=[('full','',np.ones((2,2,2),bool))]
    s=np.zeros((2,2,2),bool);s[:,0]=1;out.append(('slab','type=bottom',s));s=np.zeros((2,2,2),bool);s[:,1]=1;out.append(('slab','type=top',s))
    def hs(f,a,b):return D[f][0]*(a*2-1)+D[f][1]*(b*2-1)>0
    for half in ('bottom','top'):
        for f in D:
            l=left[f];r=left[left[l]]
            for sh in ('straight','outer_left','outer_right','inner_left','inner_right'):
                s=np.zeros((2,2,2),bool);s[:,0 if half=='bottom' else 1]=1
                for a in (0,1):
                    for b in (0,1):
                        F_=hs(f,a,b);Lf=hs(l,a,b);Rt=hs(r,a,b)
                        v={'straight':F_,'outer_left':F_ and Lf,'outer_right':F_ and Rt,'inner_left':F_ or Lf,'inner_right':F_ or Rt}[sh]
                        if v:s[a,1 if half=='bottom' else 0,b]=1
                out.append(('stairs',f'facing={f},half={half},shape={sh}',s))
    return out
SH=shapes();SB=np.stack([s[2].reshape(8) for s in SH]).astype(int)
bits=O.reshape(L,H,W,8).astype(int);code=bits@(1<<np.arange(8))
best=np.zeros(256,int)
for k in range(256):
    b=(k>>np.arange(8))&1;df=np.abs(SB-b);best[k]=np.argmin(df.sum(1)*10+(SB.sum(1)<b.sum())*1+np.arange(len(SB))*.001)
# ---------- palette array
PAL=['air'];PI={'air':0}
def P(s):
    if s not in PI:PI[s]=len(PAL);PAL.append(s)
    return PI[s]
A=np.zeros((L,H,W),np.int32)
sh=best[code];keep=(cnt>=3)|((cnt>=2)&(nd.uniform_filter((cnt>0).astype(float),3)*27<14))
for k in range(5):
    for s in range(len(SH)):
        q=keep&(m==k)&(sh==s)
        if not q.any():continue
        kind,props,_=SH[s];b=MAT[k]
        A[q]=P('minecraft:'+(b if kind=='full' else f'{b}_{kind}[{props}]'))
GL=P('minecraft:blue_stained_glass')
glass=blue&surf&(cnt>=4);A[blue&(cnt<4)]=0;A[glass]=GL
# ---------- interior volume (2-thick hull, 1-thick at the canopy)
E1=nd.binary_erosion(full,B26);E2=nd.binary_erosion(E1,B26)
near=nd.binary_dilation(glass,B26,iterations=2)
I=E2|(E1&near)
WH=P('minecraft:white_concrete');lab,_=nd.label(I);I=lab==lab[60,52,C]
I[(X>104)&(Y<31)]=0;I[X>232]=0
inner=body&~surf&~I;A[inner]=WH                      # hull lining
A[I]=0
SOL=A>0
def b(s):return P('minecraft:'+s)
def put(x,y,zz,s,force=False):
    z=zz+C
    if force or I[x,y,z]:A[x,y,z]=b(s) if isinstance(s,str) else s;return True
    return False
def box(x0,x1,y0,y1,z0,z1,s,force=False):
    sl=(slice(x0,x1+1),slice(y0,y1+1),slice(z0+C,z1+C+1));v=(b(s) if s!='air' else 0) if isinstance(s,str) else s
    if force:A[sl]=v
    else:A[sl][I[sl]]=v

def close(x0,x1,y0,y1,z0,z1,s='white_concrete'):
    """fill leftover pockets and take them out of the interior volume"""
    sl=(slice(x0,x1+1),slice(y0,y1+1),slice(z0+C,z1+C+1));k=I[sl];A[sl][k]=b(s);I[sl]=0
FL={'G':22,'D':31,'B':40,'A':49,'H':60,'BR':74}
NEXT={'G':31,'D':40,'B':49,'A':60,'H':74,'BR':86}
ACC={'G':'yellow','D':'orange','B':'cyan','A':'light_blue','H':'lime','BR':'lime'}

from mesh import *
from scipy import ndimage as nd
L=256
p,n,c,e=sample(.0011)
pitch=(V[:,0].max()-V[:,0].min())/(L-.2)
X=(p[:,0]-V[:,0].min())/pitch+.1; Y=(p[:,1]-V[:,1].min())/pitch+.1; Z=p[:,2]
zc=0.0
# find symmetry plane
zz=[(np.percentile(Z[(X>a)&(X<a+20)],.5)+np.percentile(Z[(X>a)&(X<a+20)],99.5))/2 for a in range(0,240,20)]
zc=np.median(zz);print('zc',zc/pitch,[round(q/pitch,2) for q in zz])
Z=(Z-zc)/pitch
R=int(np.ceil(np.abs(Z).max()));H=int(np.ceil(Y.max()));W=2*R+1;print('LHW',L,H,W)
# push points slightly inward to offset surface inflation
q=np.stack([X,Y,Z],1)-n*.2
side=q[:,2]>=0
def grid(sel,flip):
    a=q[sel].copy()
    if flip:a[:,2]*=-1
    ix=(a*2).astype(int);ix=np.clip(ix,0,[2*L-1,2*H-1,2*R])
    g=np.zeros((2*L,2*H,2*R+1),np.int32);np.add.at(g,tuple(ix.T),1)
    col=np.zeros(g.shape+(3,));np.add.at(col,tuple(ix.T),c[sel]);return g,col
g1,c1=grid(side,0);g2,c2=grid(~side,1)
print('occ halves',(g1>1).sum(),(g2>1).sum(),((g1>1)&(g2>1)).sum())
def solid(g):
    s=g>1
    full=np.concatenate([s[:,:,::-1],s],2);full=np.pad(full,2)
    lab,_=nd.label(~full);out=lab==lab[0,0,0]
    inn=~out;return inn[2:-2,2:-2,2:-2][:,:,2*R+1:],s
s1,_=solid(g1);s2,_=solid(g2);print('solid',s1.sum(),s2.sum())
np.savez_compressed('vox.npz',g1=g1,g2=g2,c1=(c1/np.maximum(g1,1)[...,None]).astype(np.uint8),c2=(c2/np.maximum(g2,1)[...,None]).astype(np.uint8),s1=s1,s2=s2,dims=[L,H,W,R])
def im(a):return np.repeat(np.repeat(np.asarray(a,np.uint8)*255,2,0),2,1)
for nme,s,g in(('1',s1,g1),('2',s2,g2)):
    side=np.where(g[:,:,0]>1,2,s[:,:,0]*1).T[::-1]*100
    rows=[side.astype(np.uint8)]
    for y in (30,38,46,54,62,70,78,86,94,102,110,118,126):
        lay=np.where(g[:,y]>1,2,s[:,y]*1).T;rows.append((np.vstack([lay[::-1],lay])*100)[60:-60].astype(np.uint8));rows.append(np.full((3,2*L),255,np.uint8))
    Image.fromarray(np.vstack(rows)).save(f'sec{nme}.png')

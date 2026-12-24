import numpy as np
from scipy import ndimage as nd
d=np.load('vox.npz');L,H,W,R=d['dims']
S=np.load('solid2.npy')[6:-6,6:-6,6:-6]            # half cells, z idx center=2R
print(S.shape,L,H,W)
m=S.shape[2]//2
# blocks: z block k covers half cells: |2z|: cells m+2k-? center cell shared
P=np.pad(S,((0,0),(0,0),(1,1)))
# widen: duplicate centre cell so width even = 2*W
h=S[:,:,m:]                                         # 0..2R
half=h[:, :, :2*R+1]
ful=np.concatenate([half[:,:,::-1],half],2)         # 2*(2R+1)=2W
O=ful.reshape(L,2,H,2,W,2).transpose(0,2,4,1,3,5)
cnt=O.sum((3,4,5));np.savez_compressed('oct.npz',O=O)
full=cnt==8
E2=nd.binary_erosion(full,np.ones((3,3,3)),iterations=2)
print('blocks',(cnt>=4).sum(),'interior',E2.sum())
c=R
print('x   '+' '.join(f'y{y:3d}' for y in (24,33,42,51,62,72,80)))
for x in range(4,252,8):
    r=[]
    for f in (24,33,42,51,62,72,80):
        ok=E2[x,f:f+5].all(0)
        k=0
        while c+k<W and ok[c+k]:k+=1
        r.append(2*k-1 if k else 0)
    col=np.where(full[x,:,c])[0];ec=np.where(E2[x,:,c])[0]
    print(f'{x:3d} '+' '.join(f'{v:4d}' for v in r),'solid y',col.min() if len(col) else None,col.max() if len(col) else None,'int',(ec.min(),ec.max()) if len(ec) else None)
g=d['g1']+d['g2'];col=(d['c1'].astype(float)*d['g1'][...,None]+d['c2'].astype(float)*d['g2'][...,None])/np.maximum(g,1)[...,None]
k=g>0;lum=col[k].mean(1);print(np.histogram(lum,bins=range(0,261,20)))
bl=(col[k][:,2]>col[k][:,0]+18);xs=np.array(np.where(k)).T[bl]//2
print('blue',bl.sum(),np.histogram(xs[:,0],bins=range(0,257,16))[0],np.histogram(xs[:,1],bins=range(0,92,5))[0])
go=(col[k][:,0]>col[k][:,2]+30);xg=np.array(np.where(k)).T[go]/2;print('gold',go.sum(),np.histogram(xg[:,0],bins=range(0,257,16))[0]);t=xg[(xg[:,0]>176)];print(np.percentile(t,[5,50,95],axis=0))

import numpy as np
from scipy import ndimage as nd
from PIL import Image
d=np.load('vox.npz');s=(d['g1']>0)|(d['g2']>0)
full=np.pad(np.concatenate([s[:,:,:0:-1],s],2),6)
st=nd.generate_binary_structure(3,1)
for r in (0,1,2,3,4):
    b=nd.binary_dilation(full,st,iterations=r) if r else full
    lab,_=nd.label(~b);o=lab==lab[0,0,0]
    if r:o=nd.binary_dilation(o,st,iterations=r)&~full
    print(r,'solid',(~o).sum(),'surf',full.sum())
    np.save(f'solid{r}.npy',~o)
    if r in(2,3):
        S=~o;m=S.shape[2]//2
        rows=[(S[:,:,m]*90+full[:,:,m]*120).T[::-1]]
        rows+=[(S[:,:,m+k]*90+full[:,:,m+k]*120).T[::-1] for k in (16,)]
        for x in range(30,500,40):pass
        rows+=[np.hstack([(S[x]*90+full[x]*120)[::-1] for x in (40,90,140)])[:, :524]]
        tiles=[(S[x]*90+full[x]*120)[::-1] for x in range(20,510,36)]
        A=np.vstack(rows[:2]);B=np.vstack([np.hstack(tiles[i:i+5]) for i in range(0,14,5) if len(tiles[i:i+5])==5]);w=max(A.shape[1],B.shape[1])
        A=np.pad(A,((0,0),(0,w-A.shape[1])));B=np.pad(B,((0,0),(0,w-B.shape[1])))
        Image.fromarray(np.vstack([A,B]).astype(np.uint8)).save(f'sol{r}.png')

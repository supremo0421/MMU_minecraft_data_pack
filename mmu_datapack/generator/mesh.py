import json,struct,io,os,numpy as np
from PIL import Image
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','Meshy_AI_Spacecraft_Hull_3D_Re_0719161633_image-to-3d-texture.glb')
f=open(P,'rb');f.read(12);n,_=struct.unpack('<II',f.read(8));J=json.loads(f.read(n));n,_=struct.unpack('<II',f.read(8));B=f.read(n)
def bv(i):
    b=J['bufferViews'][i];o=b.get('byteOffset',0);return B[o:o+b['byteLength']]
V=np.frombuffer(bv(1),'<f4').reshape(-1,3).astype(float);UV=np.frombuffer(bv(2),'<f4').reshape(-1,2)
F=np.frombuffer(bv(0),'<u4').reshape(-1,3).astype(np.int64)
tex=[np.asarray(Image.open(io.BytesIO(bv(i))).convert('RGB').resize((2048,2048),Image.BOX)) for i in (4,7)]
def sample(sp,rng=np.random.default_rng(1)):
    """points on surface with approx spacing sp (model units)"""
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]
    cr=np.cross(b-a,c-a);ar=np.linalg.norm(cr,axis=1)/2
    k=np.maximum(1,np.ceil(ar/sp**2)).astype(int);ix=np.repeat(np.arange(len(F)),k)
    r=rng.random((len(ix),2));s=np.sqrt(r[:,0:1]);u=1-s;v=s*(1-r[:,1:]);w=s*r[:,1:]
    p=u*a[ix]+v*b[ix]+w*c[ix];uv=u*UV[F[ix,0]]+v*UV[F[ix,1]]+w*UV[F[ix,2]]
    nn=cr[ix]/np.maximum(2*ar[ix][:,None],1e-12)
    t=(np.clip(uv,0,.9999)*2048).astype(int)
    return p,nn,tex[0][t[:,1],t[:,0]],tex[1][t[:,1],t[:,0]]

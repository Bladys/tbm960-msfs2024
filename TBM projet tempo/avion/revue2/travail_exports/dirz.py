from gl import *;from rast import *
from PIL import Image
L=[]
for s in (1,-1):
    r=[]
    for l in (0,1,2):
        P=[p for p in G('FUSELAGE',l).prims({},lambda n:n.startswith('QUEUE') or n.startswith('FUSELAGE_MESH') or n.startswith('IMMAT'))]
        c=cam((s*9,1.45,-9.35),(0,1.45,-9.35),11.5,900,900);im=rendre(P,c,tt=4096);im=im[0] if isinstance(im,tuple) else im;r.append(np.clip(np.asarray(im)[...,:3],0,1))
    L.append(np.concatenate(r,1))
A=(np.concatenate(L,0)*255).astype(np.uint8);Image.fromarray(A).save('img/dirz.png');print(A.shape)

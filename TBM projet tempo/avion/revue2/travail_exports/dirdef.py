# vue exterieure par defaut : 13,7 m, 1920 x 1080, niveau 1 du fuselage, et le meme avec le niveau 0
from gl import *;from rast import *
from PIL import Image
o=np.array([10.5,3.2,-14.5]);t=np.array([0,.6,-5.2]);r=[]
for l in (0,1):
    P=[p for m in ('FUSELAGE','CAPOT') for p in G(m,l).prims({})];c=cam(o,t,45,1920,1080);im=rendre(P,c,tt=4096);im=im[0] if isinstance(im,tuple) else im;r.append(np.clip(np.asarray(im)[...,:3],0,1))
print('distance',np.linalg.norm(o-t).round(1))
A=(np.concatenate(r,0)*255).astype(np.uint8);Image.fromarray(A).save('img/dirdef.png')

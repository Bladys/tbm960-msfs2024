import sys
from PIL import Image, ImageOps, ImageEnhance
S='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/roue_princ/ref/'; T='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/photos/'
im=Image.open(T+'daher_trappe_basse_b.jpg').convert('RGB'); print(im.size)
# b_pneu a ete taille dans cette photo : retrouver l'echelle par correlation simple
b=Image.open(S+'b_pneu.png'); print(b.size)
import numpy as np
g=np.asarray(ImageOps.grayscale(im),float); best=None
for w in (500,600,750,1000,1200,1500):
    h=round(w*b.height/b.width); q=np.asarray(ImageOps.grayscale(b.resize((w//4,h//4),Image.LANCZOS)),float); G=np.asarray(ImageOps.grayscale(im.resize((im.width//4,im.height//4),Image.LANCZOS)),float)
    if q.shape[0]>G.shape[0] or q.shape[1]>G.shape[1]: continue
    from scipy.signal import fftconvolve
    z=q-q.mean(); c=fftconvolve(G,z[::-1,::-1],'valid'); n=fftconvolve(G*G,np.ones_like(q),'valid')-fftconvolve(G,np.ones_like(q),'valid')**2/q.size; r=c/np.sqrt(np.maximum(n,1)*(z*z).sum()); i=np.unravel_index(r.argmax(),r.shape); print(w,r.max(),i[1]*4,i[0]*4)
    if best is None or r.max()>best[0]: best=(r.max(),w,i[1]*4,i[0]*4)
print(best); k=best[1]/b.width; x0,y0=best[2],best[3]
box=[x0+k*560,y0+k*370,x0+k*910,y0+k*1080]; print(box)
c=im.crop([round(v) for v in box]); c=c.resize((round(c.width*1400/c.height),1400),Image.LANCZOS); c=ImageOps.autocontrast(c,cutoff=.5); c=ImageEnhance.Brightness(c).enhance(1.35); c.save(S+'b_jante.png'); print(c.size)

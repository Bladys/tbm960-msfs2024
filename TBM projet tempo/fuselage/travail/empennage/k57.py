# k57.py : contour bas-droit du cône de N2PD (vue arrière) : intersection des rayons avec des plans a = cste, comparée à la coque du modèle
import numpy as np
from sansblender import E
from k39 import cam,J
C=J["bl"]; R=np.array(C["R"]); pos=np.array(C["pos"]); f=C["f"]; print("camera",pos.round(1),"w",C["w"],C["h"],"k1",C.get("k1"))
from PIL import Image
im=Image.open("../../recherche/empennage/photos/bl7c0508_orig.jpg"); K=im.size[0]/C["w"]; print("echelle",K)
P,_=cam("bl")
def rayon(uv):
    # inverse numérique de P (distorsion comprise)
    g=np.array([(uv[0]/K-C["w"]/2)/f,(uv[1]/K-C["h"]/2)/f]); t=g.copy()
    for _ in range(12):
        d=np.array([t[0],t[1],1.])@R; q=P((pos+d*100)[None])[0]; e=np.array(uv)/K-q; t=t+e/f
    d=np.array([t[0],t[1],1.])@R; return d/np.linalg.norm(d)
def demi(y,a): s=E._section(a); m=s[:,1]; o=np.argsort(m); return np.interp(y,m[o],s[o,0])
px=lambda X,Y,b=(3800,1650),z=12,k=1.383: (b[0]+X*k/z,b[1]+Y*k/z)
pts={"debut":(210,985),"b1":(300,905),"b2":(390,830),"b3":(500,775),"b4":(600,720),"joint":(735,628),"bosse":(757,515),"creux":(700,465),"apres1":(740,425),"apres2":(830,340),"apres3":(930,245),"apres4":(1080,95)}
for n,(X,Y) in pts.items():
    uv=px(X,Y); d=rayon(uv); s="%-7s px (%.1f,%.1f)"%(n,*uv)
    for a in (-376,-380,-384,-386,-388,-390,-392,-396):
        t=(a-pos[2])/d[2]; q=pos+t*d; w=demi(q[1],a); s+=" | %d: %.2f %.2f (%.2f)"%(a,q[0],q[1],-w)
    print(s)

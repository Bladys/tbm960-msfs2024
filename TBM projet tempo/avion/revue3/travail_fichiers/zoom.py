# usage : zoom.py sortie.png "x,y,a|dx,dy,da|large|ouvert 0/1|lod" ... ; a gauche ce que montre le simulateur, a droite les faces de dos en magenta
import sys
from faces import *
IN=.0254;cache={}
def S(ouv,lod):
    if (ouv,lod) not in cache: cache[(ouv,lod)]=scene(dict(O1) if ouv else dict(F0),lod,bool(ouv))
    return cache[(ouv,lod)]
L=[]
for s in sys.argv[2:]:
    c,d,l,ou,lod=s.split('|');c=np.array([float(v) for v in c.split(',')]);d=np.array([float(v) for v in d.split(',')]);d/=np.linalg.norm(d);l=float(l)
    f=2.2*l;haut=(0,1,0) if abs(d[1])<.95 else (0,0,1)
    C=cam((c+d*f)*IN,c*IN,np.degrees(2*np.arctan(.5*.75*l/f)),800,600,haut);pr=S(int(ou),int(lod))
    a=rendre(pr,C,tt=2048,near=.01,amb=.7);b=rendre(pr,C,tt=64,cull=False,near=.01)
    m=np.isfinite(b[2])&(~np.isfinite(a[2])|(a[2]>b[2]+.0008));g=a[0].copy();g[m]=(1,0,1)
    L.append(np.concatenate([a[0],g],1));print(s,int(m.sum()),flush=True)
sauver(np.concatenate(L,0),sys.argv[1])

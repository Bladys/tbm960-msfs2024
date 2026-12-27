# planche des niveaux du fuselage, vue agrandie d'un meme cadre : usage lods.py sortie.png "x,y,a|dx,dy,da|large" ...
import sys
from faces import *
IN=.0254;P={}
for l in (0,1,2,3,4): P[l]=scene(dict(F0),l,False,sans=('GPU_CABLE',))
L=[]
for s in sys.argv[2:]:
    c,d,la=s.split('|');c=np.array([float(v) for v in c.split(',')]);d=np.array([float(v) for v in d.split(',')]);d/=np.linalg.norm(d);la=float(la);f=2.5*la;haut=(0,1,0) if abs(d[1])<.95 else (0,0,1)
    li=[]
    for l in (0,1,2,3,4):
        C=cam((c+d*f)*IN,c*IN,np.degrees(2*np.arctan(.5*.62*la/f)),760,471,haut);li.append(rendre(P[l],C,tt=2048,near=.05,amb=.6)[0])
    L.append(np.concatenate(li,1));print(s,flush=True)
sauver(np.concatenate(L,0),sys.argv[1])

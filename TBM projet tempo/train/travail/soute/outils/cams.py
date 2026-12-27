# cameras calees de la video, mises en JSON pour Blender : position, rotation (lignes : droite, bas, avant), focale en pixels d'une image 1920 x 1080, distorsion
import sys, json, numpy as np; sys.dont_write_bytecode=True
SP="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path[:0]=[SP+"/train/travail/soute/outils",SP+"/train/src"]
import rayons as r; from pnp import Cam
D={}
def pose(n,c,R,I): D[n]=dict(c=[float(x) for x in c],R=np.asarray(R,float).tolist(),I=[float(x) for x in I])
pose("z1ljcq",r.CA[:3],r.R,r.I)
for n in ("1872","1899","1820"): k=Cam(np.load(SP+"/train/travail/soute/outils/cam%s.npy"%n)); pose(n,k.c,k.R,k.I)
json.dump(D,open(SP+"/train/travail/soute/outils/cams.json","w"),indent=1)
for n,d in D.items(): print(n,np.round(d["c"],2),np.round(d["I"],3))

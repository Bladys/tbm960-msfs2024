import sansbl, sys, numpy as np
import pieces_fus_porte_pilote as M
M.X.lisse=lambda p,*a:p
import types
sys.modules["mathutils.geometry"].tessellate_polygon=lambda B:[(0,1,2)]
A={}
def garde(p): return p
M.arbre_=lambda p:None
for f in ("habillage","seuil"):
    for o in getattr(M,f)():
        V=np.asarray(o["p"].v,float); print(o["nom"],"x",V[:,0].min().round(2),V[:,0].max().round(2),"sommets",len(V))
        k=(V[:,0]<21.06)&(V[:,0]>18.75)&(V[:,1]>-12.1)&(V[:,1]<11.7)&(V[:,2]>-143.8)&(V[:,2]<-126.8); print("   dans la boite du siege",int(k.sum()), V[k][:4].round(2).tolist())
L=M.cadre(); V=np.asarray(L[0]["p"].v,float); k=(abs(V-[21.4,17.4,-117.8]).max(1)<1.2); print("cadre pres de la casquette",V[k].round(2).tolist()[:20], V[:,0].min())

# essai.py : importe la copie de travail hors de Blender ; sections du conduit, garde a la peau, distances aux volumes du train
import sys, math, numpy as np
from unittest.mock import MagicMock
import types
class _M:
    @staticmethod
    def Rotation(a,n,axe):
        c,s=math.cos(a),math.sin(a); R=np.eye(4); i,j={"X":(1,2),"Y":(2,0),"Z":(0,1)}[axe]; R[i,i]=c; R[j,j]=c; R[i,j]=-s; R[j,i]=s; return R
    @staticmethod
    def Translation(t): R=np.eye(4); R[:3,3]=t; return R
mu=types.ModuleType("mathutils"); mu.Matrix=_M; mu.Vector=lambda v: v; mg=types.ModuleType("mathutils.geometry"); mg.tessellate_polygon=lambda B:[(0,i,i+1) for i in range(1,sum(len(b) for b in B)-1)]; mu.geometry=mg
sys.modules["mathutils"]=mu; sys.modules["mathutils.geometry"]=mg
for m in ("bpy","bmesh","mathutils.bvhtree","mathutils.kdtree"): sys.modules.setdefault(m, MagicMock())
sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/capot/src")
import pieces_alentour as PA, pieces_capot as PC, cotes_moteur as KM, cotes_train as KT
from formes import *
if __name__=="__main__":
    print("s   aire  plancher  toit0  toitw  w")
    for s in (28,29.9,31,32,33,34,35,35.66,36,36.5,37,37.5,38,38.6,39.3,40,40.7,42.4):
        w,yb,R,m,rb,rt=PA._forme_conduit(s); print("%5.2f %6.1f  %6.2f %6.2f %6.2f %5.2f"%(s,PA.section_conduit(s),yb,PA.toit(0,s),PA.toit(w,s),w))
    print("plancher exterieur a a=-44 :",PA.plancher(40.15)-.12)
    # garde de la boite a air et du radiateur a la peau
    def garde(P):
        P=np.asarray(P); s=A_S-P[2]; d,L=PC._coupe(min(s,73.5)); q=d; a=q[:-1]; b=q[1:]; p=np.array([abs(P[0]),P[1]]); t=np.clip(((p-a)*(b-a)).sum(1)/((b-a)**2).sum(1),0,1); return float(np.linalg.norm(a+(b-a)*t[:,None]-p,axis=1).min())
    p=PA.radiateur_huile(); v=p.v; g=np.array([garde(x) for x in v]); k=np.argsort(g)[:12]; print("radiateur : garde min a la face exterieure",np.round(g[k],2)); print(np.round(np.c_[v[k],A_S-v[k,2]],2)); print("boite",np.round(v.min(0),2),np.round(v.max(0),2),"triangles",sum(len(f)-2 for f in p.f))
    # gaines du separateur contre les pattes
    def capsules():
        for c in (1,-1):
            for n,a,b,r in (("A",KT.PATTE_A["depart"],KT.PATTE_A["chape"],KT.PATTE_A["r"]),("B",KT.PATTE_B["depart"],KT.PATTE_B["bout"],KT.PATTE_B["r"]),("C",KT.PATTE_C["depart"],KT.PATTE_C["bout"],KT.PATTE_C["r"])):
                yield n+("G" if c>0 else "D"),np.array([c*a[0],a[1],a[2]]),np.array([c*b[0],b[1],b[2]]),r
    for nom,fn in (("sorties",lambda:None),("radiateur",lambda:p),("durites",lambda:sum((q for q in PA.durites()),Piece()) if False else None)):
        pass
    P={c:allege(souple([PA.V(*q) for q in PA.CHEMIN_SORTIE[c]],.55),7.0,5.0) for c in (1,-1)}
    for c in P:
        for n,a,b,r in capsules():
            t=np.clip(((P[c]-a)@(b-a))/((b-a)@(b-a)),0,1); d=np.linalg.norm(a+(b-a)*t[:,None]-P[c],axis=1); i=int(d.argmin()); print("gaine",c,n,"jeu %.2f en"%(d[i]-r-1.72),np.round(P[c][i],1))
        L=longueur(P[c]); print(" longueur %.1f"%L[-1], "points",len(P[c])); 
        T=np.diff(P[c],axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; ang=np.degrees(np.arccos(np.clip((T[1:]*T[:-1]).sum(1),-1,1))); l=np.linalg.norm(np.diff(P[c],axis=0),axis=1); print(" coudes max",np.round(ang.max(),1),"R min",np.round(min((l[:-1]+l[1:])/2/np.maximum(np.radians(ang),1e-3)),2))
    for n,a,b,r in capsules():
        t=np.clip(((v-a)@(b-a))/((b-a)@(b-a)),0,1); d=np.linalg.norm(a+(b-a)*t[:,None]-v,axis=1); print("radiateur",n,"jeu %.2f"%(d.min()-r))

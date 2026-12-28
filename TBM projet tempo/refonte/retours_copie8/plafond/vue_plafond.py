import sys, json, struct, numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/exterieur/travail"); SUF=sys.argv[1]; PR=T+("refonte/retours_copie6/lumiere/projet_final9/" if SUF=="avant" else "cockpit_d/integration/final/projet/"); A=sys.argv[2:]; sys.argv=sys.argv[:1]
import rendu; rendu.PROJET=PR
from rendu import Scene, rend, regarde, camera
S=Scene(["COCKPIT"],{},livree=None,niveau=0,dossier=PR+"model",q=4096); nm=[str(p["noeud"]) for p in S.pieces]; k=[i for i,n in enumerate(nm) if n=="COCKPIT_PLAFOND"]; print(len(nm),nm[:4],[nm[i] for i in k]); m=np.isin(S.M,k); V=S.P[m].reshape(-1,3); c=V.mean(0); print("centre",c.round(3),V.min(0).round(3),V.max(0).round(3)); e=[i for i,n in enumerate(nm) if "SUP_022" in n]; Ve=S.P[np.isin(S.M,e)].reshape(-1,3); ce=Ve.mean(0) if len(e) else c; print("elt",ce.round(3))
SU=[i for i,n in enumerate(nm) if n.startswith("SUP_") and not n.startswith("SUP_03")]; X=S.P[np.isin(S.M,SU)].reshape(-1,3); print("sup",X.min(0).round(3),X.max(0).round(3))
QUI=dict(tout=((0,.36,-3.95),(0,.77,-3.39),.42),gauche=((.17,.50,-3.72),(.175,.765,-3.39),.27),milieu=((0,.50,-3.74),(0,.78,-3.39),.27),droite=((-.17,.50,-3.72),(-.175,.765,-3.39),.27))
for n in A:
    o,t,f=QUI[n]; o,t=np.array(o,float),np.array(t,float); a=(t-o)/np.linalg.norm(t-o); r=np.array([-1.,0,0]); r-=a*(a@r); r/=np.linalg.norm(r); rend(S,camera(o,a,r,f),1300,760,T+"refonte/retours_copie8/plafond/%s_%s.jpg"%(SUF,n),soleil=(.2,-.9,-.4),mode="jeu",ombres=False); print(n,flush=True)

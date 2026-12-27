import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cab_faux; from cab_faux import T
import numpy as np, peau as K, pieces_fus_cabine as CA
try:
    import pieces_fus_vitrage as V; print("vitrage importe")
    A_P=V.A_P; P=np.asarray(V.KI.point([(-28.70,A_P+.75)],-2.6)); q,e=K.vers_carte(P); print("EXIT",P.round(2),q.round(2),e.round(1),"dist issue mm",K.C("issue").proche(q)[1])
    L=np.asarray(V.KI.point(np.array(V.LOGE)+[0,A_P],-2.6)); q,e=K.vers_carte(L); print("LOGE",q.round(2),"R2 dist",K.C("R2").proche(q)[1].round(0),"issue",K.C("issue").proche(q)[1].round(0))
    c=np.asarray(V.KI.point([(u,A_P+s) for u in V.CACHE_U for s in (-V.CACHE_A,V.CACHE_A)],-2.87)); print("CACHE e",K.vers_carte(c)[1].round(1),K.vers_carte(c)[0].round(1))
except Exception as ex: import traceback; traceback.print_exc()
c=K.C("issue"); P=K.point(c.q); i=np.argsort(P[:,1])[:5]; print("bas issue y",P[i,1].round(2),"a a y 9.6",[P[(abs(P[:,1]-9.6)<.15)&(c.q[:,1]<-180),2].mean().round(2),P[(abs(P[:,1]-9.6)<.15)&(c.q[:,1]>-180),2].mean().round(2)],"a y7",sorted(P[abs(P[:,1]-7)<.1,2].round(2))[::20])
from rendu import Modele
D=T+"cockpit_d/integration/final/projet/model/"
def noeud(m,cle):
    d=Modele(D+"TBM960_%s_LOD0.gltf"%m); R=[]
    for n,(i,k),ma,X_,I in d.morceaux(None):
        if cle in n: R.append((n,ma.get("name"),X_/.0254))
    return R
for n,m,X_ in noeud("COCKPIT","SUP_028")+noeud("COCKPIT","SUP_029"): q,e=K.vers_carte(X_); print(n,m,X_.min(0).round(2),X_.max(0).round(2),"e",e.min().round(1),e.max().round(1))
Q=K.C("porte_cabine").decale(66)
for n,p in (("trappe g",[(11.9,-186.0),(16.35,-185.2),(16.5,-194.2),(12.0,-194.7)]),("trappe d",[(-16.25,-211.9),(-11.9,-211.4),(-11.55,-218.9),(-16.05,-219.6)])):
    q=np.concatenate([K.dessus(np.array([x]),np.array([a])) if np.ndim(K.dessus(np.array([x]),np.array([a])))==2 else [[float(K.dessus(x,a)),a]] for x,a in p]); print(n,q.round(2),"F2/R3/R4",[K.C(h).proche(q)[1].round(0).tolist() for h in (("F2",) if "g" in n[-1:] else ("R3","R4"))],"porte66",Q.proche(q)[1].round(0).tolist(),"plafond",K.C("plafond_g" if n[-1]=="g" else "plafond_d").proche(q)[1].round(0).tolist())
print("Q66 s",Q.q[:,0].min(),Q.q[:,0].max(),"a",Q.q[:,1].min(),Q.q[:,1].max(),"F2 gap",Q.proche(K.C("F2").q)[1].min())
q,e=K.vers_carte([(22.7554,15.80,-192.10)]); print("couronne e",e,q)
for y in (9.5,5,0,-5,-10,-15): print(y,[(a,round(abs(K.point(K.flanc(np.array([y]),np.array([float(a)]),1))[0,0]),2)) for a in (-152,-160,-172,-186,-195,-215,-235,-243)] if y else "")

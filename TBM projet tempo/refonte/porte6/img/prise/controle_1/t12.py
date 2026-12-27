import sys,numpy as np
sys.dont_write_bytecode=True
T="H:/TBM 980/TBM 960/TBM projet tempo/"; D=T+"refonte/porte6/img/prise/controle_1/"
sys.path[:0]=[T+"cockpit_d/integration/outils",T+"cockpit_d/socle",T+"refonte/porte6/src",D]
import tablette as TB, peau as K
from scipy.spatial import cKDTree
exec(open(D+"m.py",encoding="utf-8").read())
cls=[v for k,v in vars(TB).items() if isinstance(v,type) and "pose" in vars(v)][0]
s=cls()
o=a["PP_GARNITURE_HAUT"]; P=H(o["V"]); F=o["F"]
C=np.array([P[f].mean(0) for f in F]); q,_=K.vers_carte(C); l,d=K.C("vitre_porte").proche(q)
sel=np.where((l>325)&(l<505)&(d<25))[0]
pts=[]
for i in sel:
    X=P[F[i]]
    for k in range(1,len(X)-1):
        for u in np.linspace(0,1,4):
            for v in np.linspace(0,1-u,4): pts.append(X[0]+(X[k]-X[0])*u+(X[k+1]-X[0])*v)
B=np.array(pts)*25.4; tb=cKDTree(B)
def samp(T_):
    return np.concatenate([T_.reshape(-1,3),T_.mean(1),(T_[:,[0,1,2]]+T_[:,[1,2,0]]).reshape(-1,3)/2])*25.4
def _old(T_):
    out=[]
    for u in np.linspace(0,1,9):
        for v in np.linspace(0,1-u,int(round((1-u)*8))+1): out.append(T_[:,0]+(T_[:,1]-T_[:,0])*u+(T_[:,2]-T_[:,0])*v)
    return np.concatenate(out)*25.4
for n in ("TAB_SUPPORT","TAB_GRIFFES","TAB_CORPS","TBM960_ECRAN_T"):
    res=[]
    for p in range(0,101,10):
        V=samp(s.pose(n,p)); d_=tb.query(V,k=1,distance_upper_bound=400)[0].min(); res.append((d_,p))
    print(n,"distance mini au bossage, porte fermee, course 0..100 : %.1f mm (a %d %%)"%min(res), "| bbox mm a 100%",np.round(samp(s.pose(n,100)).min(0)),np.round(samp(s.pose(n,100)).max(0)))
print("bossage bbox",np.round(B.min(0)),np.round(B.max(0)))

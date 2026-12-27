# reconstruction 3D de l'attache reelle a partir des huit photos (gauche : telles quelles ; droite : image retournee en miroir, meme piece)
import sys, itertools, json, math
sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
import cotes_train as K
W_=950.; H_=712.
# points releves (pixels de la vue 950x712) ; P = cote platine a rotule, Q = cote des deux boulons
OBS={
"lh1":dict(RC=(698,436),AQ=(271.5,439),C=(847,69.5),B=(73,559.5),Sa=(627,406.5),Sb=(671,469),DBb=(328.5,407.5),BS1=(316,439),BS2=(362,438),GH=(743,404.5)),
"lh2":dict(B=(65,111),APi=(192.5,525),Sb=(755,410),P1=(268,538),P2=(379,521),AQ=(185,481.5),BS1=(257,458),BS2=(328,448),C=(730,341)),
"lh3":dict(RF=(630.5,189.5),AP=(74,365),DB=(174.5,361),SS=(234,310),P1=(156.5,324),P2=(276,287),C=(900,526.5),B=(40,501.5),Sa=(577,241),Sb=(577.3,157),GH=(691,198.5)),
"lh4":dict(Sa=(581,335),B=(27.5,419),C=(925,548),LH=(314,200),P1=(288,151),P2=(366,190),GH=(678,372)),
"rh1":dict(RF=(680,502),AP=(117.5,565),B=(159.5,424),C=(819,38),DB=(184,537),SS=(253.5,553),P1=(181.5,571),P2=(287,561),Sa=(595,478.5),Sb=(646,549)),
"rh2":dict(RC=(641,318),AQ=(203,331),APi=(212,354),B=(41,102),C=(891.5,585),DBb=(260,368),BS1=(250,330.5),BS2=(299,327),Sa=(575,346.5),Sb=(605,294)),
"rh3":dict(RC=(584,203),AQ=(194,417),BS1=(237.5,397.5),BS2=(281,374),C=(914,478),B=(16,555),Sa=(537.5,261),Sb=(540.5,183)),
"rh4":dict(RF=(830,419),AP=(240.5,116),SS=(404,197),P1=(337,138),P2=(457,197),B=(19,434),C=(780,305),Sa=(745.7,353),Sb=(804.5,449.5)),
}
def h(X,Y,Z): return np.array(K.t(X,Y,Z))
c=np.array([6.9,-20.81,-51.76])
X0=dict(RC=c.copy(),RF=c.copy(),Sa=h(7.2,30.28,-.75),Sb=h(7.2,26.42,-.75),A=np.array(K.PATTE_A["chape"]),B=np.array(K.PATTE_B["bout"]),C=np.array(K.PATTE_C["bout"]))
def proj(R,t,f,P): q=P@R.T+t; return np.stack([f*q[:,0]/q[:,2]+W_/2,f*q[:,1]/q[:,2]+H_/2],1)
def pose(noms,P,U,f,essais=60,graine=0):
    rng=np.random.default_rng(graine); best=(1e9,None)
    for k in range(essais):
        r0=Rot.random(random_state=int(rng.integers(1<<30))).as_rotvec(); m=P.mean(0); s=np.ptp(P,0).max(); u=U.mean(0); d=f*s/max(np.ptp(U,0).max(),1); R=Rot.from_rotvec(r0).as_matrix(); t=np.array([(u[0]-W_/2)*d/f,(u[1]-H_/2)*d/f,d])-R@m
        def g(v):
            q=P@Rot.from_rotvec(v[:3]).as_matrix().T+v[3:6]; z=np.maximum(q[:,2],1.0); return np.r_[(f*q[:,0]/z+W_/2-U[:,0]),(f*q[:,1]/z+H_/2-U[:,1])]
        try: s_=least_squares(g,np.r_[r0,t],loss="soft_l1",f_scale=10,max_nfev=200)
        except Exception: continue
        if s_.cost<best[0]:
            q=P@Rot.from_rotvec(s_.x[:3]).as_matrix().T+s_.x[3:6]
            if (q[:,2]>2).all(): best=(s_.cost,s_.x,np.sqrt((g(s_.x)**2).mean()*2))
    return best
if __name__=="__main__":
    alias=dict(AQ="A",AP="A",APi="A")
    for f in (720.,900.):
        for miroir in (1,-1):
            tot=0
            for v,o in OBS.items():
                n=[k for k in o if alias.get(k,k) in X0]; U=np.array([o[k] for k in n],float)
                if v.startswith("rh"): U[:,0]=W_-U[:,0]
                P=np.array([X0[alias.get(k,k)] for k in n])*np.array([miroir,1,1])
                b=pose(n,P,U,f,40); tot+=b[2]; print(f,miroir,v,n,"ecart %.1f px"%b[2])
            print("--- f",f,"miroir",miroir,"total",tot)

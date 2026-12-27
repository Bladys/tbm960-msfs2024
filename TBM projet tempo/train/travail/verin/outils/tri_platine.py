# triangulation de points de la platine et de la chape, puis passage dans le repere de la platine (origine rotule, w le long de la patte vers l'avant, v vers le haut, x vers l'exterieur)
import sys,math,json; sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/verin/outils")
import repere_anneau as A, numpy as np
from scipy.optimize import least_squares
P={k:A.loc(p) for k,p in A.PT.items()}
def tri(o,x0=(2,9,-15)):
    s=least_squares(lambda q:np.concatenate([(A.pj(v,A.glob(q),False)[0]-np.array(u)) for v,u in o.items()]),x0); r=s.fun.reshape(-1,2); return s.x,np.hypot(*r.T)
O=dict(avant_ext=dict(lh1=(578.8,425.4),rh2=(304.5,342.8),lh4=(621.9,221.7)),arriere_ext=dict(lh1=(637.5,425.4),rh2=(241.5,345.4),lh4=(687.8,185.9)),
 trou=dict(lh1=(590.9,415.7),lh4=(633.1,196.4)),bec=dict(lh1=(545.2,412.3),lh4=(580.5,202.7)),boulon_av=dict(lh1=(585.3,436.5),rh2=(298.3,325.9)),boulon_ar=dict(lh1=(630.9,436.5),rh2=(248.9,328.3)),
 rotule=dict(lh1=(617.9,406.7),rh2=(259.2,367.4),rh1=(183.7,530.6)),nerv_ext=dict(lh4=(661.7,195.5),rh2=(180+468/.8945/6,305+243/.8945/6)),nerv_int=dict(lh4=(645.4,166.9),rh2=(180+488/.8945/6,305+372/.8945/6)))
R={k:tri(o) for k,o in O.items()}
CA=(P["AP"]+P["AQ"])/2; b1,b2=R["boulon_ar"][0],R["boulon_av"][0]; w=(b2-b1)/np.linalg.norm(b2-b1); x=np.array([1.,0,0]); x-=(x@w)*w; x/=np.linalg.norm(x); v=np.cross(w,x); o=R["rotule"][0]
F=lambda q:np.round([(q-o)@x,(q-o)@v,(q-o)@w],2)
print("w",np.round(w,3),"v",np.round(v,3)); print("                 anneau                 platine (x ext, v haut, w avant)   ecarts px")
for k,(q,e) in R.items(): print("%-12s"%k,np.round(q,2),F(q),np.round(e,1))
for k in ("AP","AQ","DB","DBb","BS1","BS2","P1","P2","SS"): print("%-12s"%k,np.round(P[k],2),F(P[k]))

# triangulation du tube deploye : bouts visibles sur F-HAHF et N960DH, racine sur N2PD
import sys; sys.path.insert(0,".")
import numpy as np
from scipy.optimize import least_squares
import pj, mouv_fus_escalier as K
AX={"fhahf651":(8.42,-3.75,-.62,18.70),"n960dh":(8.99,-2.76,.25,19.55)}
def pt(ph,s):
    a,b,_,_=AX[ph]; A,B=np.array([25.86,a,K.A_R]),np.array([41.40,b,K.A_R]); d=(B-A)/np.linalg.norm(B-A); return pj.px(ph,A+s*d)[0]
OBS=[(ph,i,pt(ph,AX[ph][2+i])) for ph in AX for i in (0,1)]
from plan_n2 import v,k
n2=np.array([705,178.])/k+(v["x0"],v["y0"])
for ph in ("fhahf651","n960dh","n2_H"):
    c=pj.C[ph]; o=np.array(c["pos"]); d=np.array([26,8,-196.7])-o; print(ph,"camera",np.round(o,1),"distance %.0f"%np.linalg.norm(d),"direction",np.round(d/np.linalg.norm(d),3),"f %.0f w %d"%(c["f"],c["w"]))
def sol(avec_n2,sig=1.0):
    f=lambda q:np.r_[[ (pj.px(ph,q[3*i:3*i+3])[0]-u)/sig for ph,i,u in OBS]].ravel()
    g=(lambda q:np.r_[f(q),(pj.px("n2_H",q[:3])[0]-n2)/6.]) if avec_n2 else f
    r=least_squares(g,[25.86,8.69,K.A_R,41.4,-2.62,K.A_R]); J=np.linalg.inv(r.jac.T@r.jac); print("avec N2PD" if avec_n2 else "deux 960","racine",np.round(r.x[:3],2),"bout",np.round(r.x[3:],2),"L %.2f"%np.linalg.norm(r.x[3:]-r.x[:3]),"sigmas (1 px)",np.round(np.sqrt(np.diag(J)),2),"residus px",np.round(g(r.x),1)); return r.x
for a in (0,1): q=sol(a)
print("projection N2PD de la racine :",np.round((pj.px("n2_H",q[:3])[0]-(v["x0"],v["y0"]))*k,0),"mesuree (705,178) sur 1200")
print("---- plan a = constante")
def plan(a=None,w2=6.):
    X=lambda q:(np.r_[q[0],q[1],q[4] if a is None else a],np.r_[q[2],q[3],q[4] if a is None else a])
    def g(q):
        r,b=X(q); P=(r,b); return np.r_[np.array([pj.px(ph,P[i])[0]-u for ph,i,u in OBS]).ravel(),(pj.px("n2_H",r)[0]-n2)/w2]
    r=least_squares(g,[25.86,8.69,41.4,-2.62]+([K.A_R] if a is None else [])); q=r.x; print("a",a if a else round(q[4],2),"racine",np.round(q[:2],2),"bout",np.round(q[2:4],2),"L %.2f pente %.1f"%(np.hypot(q[2]-q[0],q[3]-q[1]),np.degrees(np.arctan2(q[1]-q[3],q[2]-q[0]))),"residus px",np.round(g(q)[:8],1),"n2",np.round(g(q)[8:]*w2,1),"cout %.1f"%r.cost); return q
for a in (None,-196.9,-196.68,-196.5,-196.3): plan(a)
def ecarts(R,B):
    for ph,i,u in OBS: print("  ",ph,("racine","bout")[i],np.round(pj.px(ph,(R,B)[i])[0]-u,1),"px (3840)")
print("modele actuel (bouts visibles : racine -> col, bout = embout)"); ecarts(np.r_[K.R_RAC,K.A_R],np.r_[K.R_BOUT,K.A_R])

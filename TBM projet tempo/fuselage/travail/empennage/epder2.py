# epder2.py : comme epder.py, avec le nez de la gouverne (bout avant du flanc f0, devant l'axe) et un recul possible de l'axe ; profil de depart : 63A012 x .858 (KC remis a 0)
import sys, numpy as np
sys.path.insert(0,"../../src"); sys.dont_write_bytecode=True
from k39 import cam
from scipy.optimize import least_squares
import mouv_fus_empennage as K, cotes_fuselage as F
P,ca=cam("bl"); Y=np.linspace(29.6,101,120)
def h(y,a,k):
    K.KC=k; return K.x_derive(y,a)
def lig(x,y,a,m=None,t=None):
    x,y,a=np.broadcast_arrays(np.asarray(x,float),y,a); q=np.stack([x,y,a],1); q=F.applique(m,q) if m is not None else q; return np.asarray(P(q+t if t is not None else q))
def interp(q,v):
    o=np.argsort(q[:,1]); return np.interp(v,q[o,1],q[o,0],left=np.nan,right=np.nan)
def flanc(sg,m,t,f0,k,v,c):
    B=np.full(len(v),-1e9)
    for u in np.linspace(0,1,30):
        a=(K.axe_dir(Y)+f0)*(1-u)+(K.bf_derive(Y)+.05)*u; B=np.fmax(B,c*interp(lig(sg*h(Y,a,k),Y,a,m,t),v))
    return c*B
def lignes(p,V):
    d,tb,k,f0,D=p; M=K.pose({},dict(direction=d,profondeur=0,tab_dir=tb,tab_prof=0)); R,Tb=M["QUEUE_DIRECTION"],M["QUEUE_TAB_DIR"]; I=(np.eye(3)-np.asarray(R)[:3,:3])@np.array([0,0,-D]); r={}
    af=K.fente(Y); r["L"]=interp(lig(h(Y,af,k),Y,af),V["L"]); r["S"]=flanc(-1,R,I,f0,k,V["S"],1); r["G"]=flanc(1,R,I,f0,k,V["G"],-1)
    y=Y[Y<55.7]; a=K.ligne_tab_dir(y); r["A"]=interp(lig(h(y,a,k),y,a,R,I),V["A"]); a=K.bf_derive(y)+.01; r["B"]=interp(lig(h(y,a,k),y,a,Tb,I),V["B"]); r["B2"]=interp(lig(-h(y,a,k),y,a,Tb,I),V["B2"])
    y=Y[Y>55.8]; a=K.bf_derive(y)+.01; r["T"]=interp(lig(h(y,a,k),y,a,R,I),V["T"]); r["T2"]=interp(lig(-h(y,a,k),y,a,R,I),V["T2"]); return r
from epder import OBS as O0
# lectures absolues : les ecarts avaient ete lus sur les lignes de l'ancien profil a -17,3 / -5, flanc prolonge jusqu'a la levre
import epder
V={k:np.array([q[0] for q in L],float) for k,L in O0.items()}; VG=np.array([700.,900,1100,1300]); K.KC=0.0
r0=epder.lignes((-17.3,-5,0,0),{**V,"G":VG}); U={k:r0[k]+[q[1] for q in L] for k,L in O0.items()}; l0=epder.lignes((-17.3,-5,0,0),{**V,"G":VG,"L":VG})["L"]; U["G"]=l0+np.array([7.2,7.5,8.0,8.9]); V["G"]=VG
SG=dict(L=.5,S=.5,A=.8,B=.8,B2=.8,T=.6,T2=.6,G=1.5)
def aj(lib,init,nom):
    noms=("d","tb","k","f0","D","du","dv")
    def tot(x): p=dict(init); p.update(zip(lib,x)); return p
    def res(x,det=False):
        p=tot(x); r=lignes([p[n] for n in noms[:5]],V); e={k:(r[k]+p["du"]+p["dv"]*(V[k]-1000)/500-U[k])/SG[k] for k in U}; return e if det else np.concatenate(list(e.values()))
    q=least_squares(res,[init[n] for n in lib],diff_step=1e-3); p=tot(q.x); print("==",nom," cout %.1f "%q.cost," ".join("%s=%.3f"%(n,p[n]) for n in noms)); e=res(q.x,True); print("    "+" ; ".join("%s %s"%(k,(e[k]*SG[k]).round(1).tolist()) for k in e)); return p
b=dict(d=-17.5,tb=-3,k=0.0,f0=0.0,D=0.0,du=2.0,dv=0.0)
aj(("d","tb","du","dv"),b,"ancien profil, nez rond sur l'axe")
aj(("d","tb","k","du","dv"),b,"epaisseur libre, nez rond sur l'axe")
aj(("d","tb","k","du","dv"),dict(b,f0=1.7),"epaisseur libre, flanc jusqu'a la levre")
aj(("d","tb","D","du","dv"),b,"axe libre, nez rond, epaisseur ancienne")
aj(("d","tb","D","du","dv"),dict(b,f0=1.7),"axe libre, flanc jusqu'a la levre, epaisseur ancienne")
aj(("d","tb","k","D","du","dv"),b,"epaisseur et axe libres, nez rond")
aj(("d","tb","k","D","du","dv"),dict(b,f0=1.7),"epaisseur et axe libres, flanc jusqu'a la levre")

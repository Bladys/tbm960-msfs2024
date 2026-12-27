# epder.py : epaisseur de la derive et de la direction a la charniere, ajustee sur la photo N2PD de derriere (levre gauche, jour, fente du tab, bords de fuite, silhouette droite)
import sys, numpy as np
sys.path.insert(0,"../../src"); sys.dont_write_bytecode=True
from k39 import cam
from scipy.optimize import least_squares
import mouv_fus_empennage as K, cotes_fuselage as F
P,ca=cam("bl"); Y=np.linspace(29.6,101,120)
def h(y,a,kh,kt):
    y,a=np.broadcast_arrays(np.asarray(y,float),np.asarray(a,float)); s=(K.ba_derive(y)-a)/(K.ba_derive(y)-K.bf_derive(y)); f=np.interp(s,[.35,.60,.70,.87,1],[0,kh,kh,kt,0]); return K.x_derive(y,a)*(1+f)
def lig(x,y,a,m=None):
    x,y,a=np.broadcast_arrays(np.asarray(x,float),y,a); q=np.stack([x,y,a],1); return np.asarray(P(F.applique(m,q) if m is not None else q))
def interp(q,v):
    o=np.argsort(q[:,1]); return np.interp(v,q[o,1],q[o,0],left=np.nan,right=np.nan)
def silh(sg,m,f0,f1,kh,kt,v,c):
    B=np.full(len(v),-1e9)
    for t in np.linspace(0,1,40):
        a=np.array([f0(y) for y in Y])*(1-t)+np.array([f1(y) for y in Y])*t; u=c*interp(lig(sg*h(Y,a,kh,kt),Y,a,m),v); B=np.fmax(B,u)
    return c*B
def lignes(p,V):
    d,t,kh,kt=p; M=K.pose({},dict(direction=d,profondeur=0,tab_dir=t,tab_prof=0)); R,Tb=M["QUEUE_DIRECTION"],M["QUEUE_TAB_DIR"]; r={}
    af=K.fente(Y); r["L"]=interp(lig(h(Y,af,kh,kt),Y,af),V["L"]); r["S"]=silh(-1,R,lambda y:float(K.fente(y))-.2,lambda y:float(K.bf_derive(y))+.02,kh,kt,V["S"],1)
    r["G"]=silh(1,R,lambda y:float(K.axe_dir(y))+1.0,lambda y:float(K.bf_derive(y))+.02,kh,kt,V["G"],-1)
    y=Y[Y<55.7]; a=K.ligne_tab_dir(y); r["A"]=interp(lig(h(y,a,kh,kt),y,a,R),V["A"]); a=K.bf_derive(y)+.01; r["B"]=interp(lig(h(y,a,kh,kt),y,a,Tb),V["B"]); r["B2"]=interp(lig(-h(y,a,kh,kt),y,a,Tb),V["B2"])
    y=Y[Y>55.8]; a=K.bf_derive(y)+.01; r["T"]=interp(lig(h(y,a,kh,kt),y,a,R),V["T"]); r["T2"]=interp(lig(-h(y,a,kh,kt),y,a,R),V["T2"]); return r
OBS=dict(L=[(450,-.9),(700,-1.5),(900,-1.3),(1100,-1.5),(1300,-1.6),(1450,-1.6)],S=[(500,4.8),(600,5.3),(800,6.4),(900,7.2),(1000,7.5),(1100,8.1),(1200,8.8),(1300,9.5),(1400,10.0),(1480,10.1)],
 A=[(1080,-1.0),(1200,-1.2),(1300,-1.2)],B=[(1360,4.5),(1450,4.5)],B2=[(1360,7.8-3),(1450,7.8-3)],T=[(550,-1.3),(800,-.3),(950,-.1)],T2=[(550,-.7),(800,-.7),(950,-.7)])
SG=dict(L=.5,S=.5,A=.8,B=.8,B2=.8,T=.6,T2=.6)
if __name__=="__main__":
    V={k:np.array([q[0] for q in L],float) for k,L in OBS.items()}; V["G"]=np.array([500.,700,900,1100,1300,1400]); ref=lignes((-17.3,-5,0,0),V); U={k:ref[k]+[q[1] for q in L] for k,L in OBS.items()}
    def res(p,det=False):
        r=lignes((p[0],p[1],p[2],p[3]),V); e={k:(r[k]+p[4]+p[5]*(V[k]-1000)/500-U[k])/SG[k] for k in OBS}; return e if det else np.r_[np.concatenate(list(e.values())),p[3]/.15]
    for fixe in (False,True):
        q=least_squares(lambda p: res(np.r_[p[:2],0,0,p[2:]]) if fixe else res(p),[-17.3,-3,0,2,0] if fixe else [-17.3,-3,.1,.05,3,0]); p=np.r_[q.x[:2],0,0,q.x[2:]] if fixe else q.x
        print("epaisseur fixe" if fixe else "epaisseur libre","direction %.2f tab %.2f kh %.3f kt %.3f du %.1f %.1f cout %.1f"%(*p,q.cost)); e=res(p,True)
        for k in e: print("   ",k,(e[k]*SG[k]).round(1).tolist())
        r=lignes(p[:4],V); print("    jour, bord droit predit",(r["G"]+p[4]+p[5]*(V["G"]-1000)/500-ref["L"]).round(1).tolist()," lu depuis la levre calculee :",[5.3,7.2,7.5,8,8.9,8.7])

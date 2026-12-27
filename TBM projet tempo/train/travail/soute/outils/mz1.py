# nouvelle pose de l'image z1ljcq (410 s), calee sur les TRAPPES de cotes_train.py (charniere arriere, bout arriere, lignes de charniere), sans la jambe
import sys, math, numpy as np; sys.dont_write_bytecode=True
SP="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path[:0]=[SP+"/train/travail/soute/outils",SP+"/train/src"]
from scipy.optimize import least_squares
from pnp import *; import rayons as r0
np.set_printoptions(precision=2,suppress=True)
ch=lambda s,a,h=.15:np.array([s*K.x_charniere(a),YV(a)+h,a])
P2=[(1400,393),(1590,292),(1747,203),(1830,262)]; P3=[ch(-1,-81.39,0),ch(-1,-85.19,0),porte(-1,0,-87.3,1.0),porte(-1,1.8,-87.3,1.0)]; S2=[4,4,6,14]
LD=[(960,697),(1035,660),(1110,617),(1140,597),(1200,560),(1290,505),(1380,452)]; LG=[(480,300),(496,345),(510,390),(517,420)]
def res(w,det=False):
    k=Cam(w); a=((k.px(P3)-np.array(P2,float))/np.array(S2)[:,None]).ravel(); b=[]
    for pts,s in ((LD,-1),(LG,1)):
        Q=k.px([ch(s,a_) for a_ in np.linspace(-46,-88,60)]); 
        for m in pts: d=np.linalg.norm(Q-np.array(m),axis=1); i=int(np.clip(d.argmin(),1,len(Q)-2)); t=Q[i+1]-Q[i-1]; t/=np.linalg.norm(t)+1e-9; e=np.array(m)-Q[i]; b.append((e[0]*t[1]-e[1]*t[0])/3.)
    r=np.r_[a,b,(w[6]-826)/25.]
    return r
def rv(R):
    from scipy.spatial.transform import Rotation as Ro
    return Ro.from_matrix(R).as_rotvec()
w0=np.r_[r0.CA[:3],rv(r0.R),826.5]; best=None
for da in (0,1.5,3,4.5):
    for dy in (0,1.,-1.):
        w=w0.copy(); w[2]+=da; w[1]+=dy; s=least_squares(res,w,x_scale=[1,1,1,.05,.05,.05,20],loss="soft_l1",max_nfev=300)
        if best is None or s.cost<best.cost: best=s
w=best.x; k=Cam(w); 
if __name__=="__main__":
    print("cout",round(best.cost,2),"camera",w.round(3),"  ancienne",w0.round(3)); print("ecarts",(k.px(P3)-np.array(P2)).round(0).tolist())
    print("residus lignes",(best.fun[8:]*3).round(1))
    J=best.jac; C=np.linalg.pinv(J.T@J); print("ecart type camera",np.sqrt(np.diag(C)).round(2))
    for n,(u,v) in dict(bourrelet_h=(780,210),bourrelet_b=(780,258),bourrelet_g_h=(577,177),bourrelet_g_b=(577,262),bout_d=(985,228),plafond_pli1=(900,28),plafond_pli2=(780,99),gaine_g=(578,350),gaine_d=(768,350),gaine_b=(672,440)).items(): print("  %-13s"%n," ".join("a=%.1f:%s"%(a,k.pl(u,v,2,a)) for a in (-71,-73,-75.2)))
    for n,(u,v) in dict(fente_h=(1165,185),fente_m=(1250,270),fente_b1=(1285,345),fente_b2=(1330,405),panneau1=(1215,0),panneau2=(1220,105),panneau3=(1160,150),coin_hg=(985,170),coin_hg2=(1070,10),ch2=(1055,85),ch3=(1015,160)).items(): print("  %-13s x=-7.4"%n,k.pl(u,v,0,-7.4))
    for n,(u,v) in dict(arbre=(860,368),levier=(832,465),oeil=(1020,215),tube1=(1100,435),tube2=(1470,195),poutre_joint=(1105,600),chape=(985,725),aaC=None or (0,0)).items(): 
        if u: print("  %-13s a=-69.3"%n,k.pl(u,v,2,-69.3)," a=-79.4",k.pl(u,v,2,-79.4)," x=-6.5",k.pl(u,v,0,-6.5))
    np.save(SP+"/train/travail/soute/outils/camz1.npy",w)

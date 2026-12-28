# la forme du contour : camera de chaque photo re-ajustee sur le tour de glace SEUL (cas le plus favorable), ecart restant en mm ; puis avec la camera tenue pres de la calee
import sys, numpy as np; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]; import peau as K; from scipy.optimize import least_squares
def rot(r): t=np.linalg.norm(r)+1e-12; k=r/t; X=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*X+(1-np.cos(t))*X@X
def pr(w,X): c=(X-w[3:6])@rot(w[:3]).T; return np.stack([w[6]*c[:,0]/c[:,2]+w[7],w[6]*c[:,1]/c[:,2]+w[8]],1)
c_=K.verre("vitre_porte")
for nom in ("fh","p14","n964"):
    z=np.load("refonte/retours_copie8/porte/fen3_%s.npz"%nom); l,ok,va,vb,w=[z[k] for k in ("l","ok","va","vb","w")]; L_=l[-1]+12
    e=va[:,1]-.8; bas=(l>1150)&(l<1690); g=ok&~bas&(np.abs(e)<18)          # bas exclu : le rebord cache le joint
    if nom=="fh": g&=l<700
    q=c_.a(l); n=c_.normale(l); X=K.exterieur(q,12.); X1=K.exterieur(q+n*(1/2.54),12.); u=pr(w,X); d=(pr(w,X1)-u)/10; mm=np.linalg.norm(d,axis=1); nn=d/mm[:,None]; V=u+d*e[:,None]                          # points vrais dans la photo
    def ec(x,s): return ((V-pr(x,X))*nn).sum(1)[g]/mm[g]
    for lib,sg in (("camera libre",1e3),("camera tenue",1.0)):
        sc=np.array([.03]*3+[1.5]*3+[w[6]*.04,15,15])*sg; r=least_squares(lambda x:np.r_[ec(w+x*sc/sg if sg==1 else w+x*sc/1e3,0),x*(.6 if sg==1 else .002)],np.zeros(9),loss="soft_l1",f_scale=2.); x=w+r.x*(sc/sg if sg==1 else sc/1e3); res=ec(x,0)
        print(nom,lib,"points",g.sum(),"| ecart median abs %.1f mm, max %.1f"%(np.median(abs(res)),abs(res).max()),"| oeil bouge de",(x-w)[3:6].round(1),"f x%.2f"%(x[6]/w[6]))
        print("    ",*("%d:%+.1f"%(a,b) for a,b in list(zip(l[g],res))[::max(1,g.sum()//16)]))

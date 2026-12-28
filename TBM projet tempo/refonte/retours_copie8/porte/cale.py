# calage de la photo p14 (vraie porte ouverte, vue de l'interieur) dans le repere de la porte : on peut ensuite lire (y, a) sur la photo
import sys, numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.dont_write_bytecode=True; sys.path[:0]=[T+"refonte/porte6/src"]
import peau as K, pieces6_porte as PP
from scipy.optimize import least_squares
def rot(r):
    t=np.linalg.norm(r)+1e-12; k=r/t; X=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*X+(1-np.cos(t))*X@X
def proj(w,P): R=rot(w[:3]); c=(np.asarray(P,float)-w[3:6])@R.T; return np.stack([w[7]+w[6]*c[:,0]/c[:,2],w[8]+w[6]*c[:,1]/c[:,2]],1)
def rayon(w,uv): R=rot(w[:3]); d=np.stack([(uv[:,0]-w[7])/w[6],(uv[:,1]-w[8])/w[6],np.ones(len(uv))],1)@R; return w[3:6],d/np.linalg.norm(d,axis=1)[:,None]
B=PP.relief_bas(1); S=lambda y,a,e=0.: K.point(K.flanc(y,a,1)[0],e)[0]
c=PP.K.C("vitre_porte"); fa=PP.fente_air(1); fp=fa.p(np.linspace(0,fa.longueur_mm,400)[:-1]); hb=fp[fp[:,1].argmax()],fp[fp[:,1].argmin()]
v=K.verre("vitre_porte"); q=v.a(np.linspace(0,v.longueur_mm,2000)[:-1]); E=K.exterieur(q,9.)
fr=E[E[:,2].argmax()]; hc=E[(E[:,1]*1.0+E[:,2]*.75).argmax()]
G=[("disque",(200,1730),S(5.12,-136.1,B(K.flanc(5.12,-136.1,1)[0])),1),("bouton",(521,1515),PP.BOUTON,1),("bouche",(708,1472),PP.BUSE[1][0],1),("rep haut",(503,523),S(24.9,-130.2),1),("rep avant",(640,985),S(15.6,-116.6),1),("fente h",(615,1135),hb[0],.5),("fente b",(583,1255),hb[1],.5),("glace avant",(572,1125),fr,.4),("tirette",(672,1597),PP.TIRETTE[:3,3],.6),("ceinture bord",(785,1367),S(float(K._y_ceinture(np.array([-116.2]))[0]),-116.2),.5)]
import os; G=[g for g in G if g[0] not in os.environ.get("SANS","").split(",")]; P=np.array([g[2] for g in G]); U=np.array([g[1] for g in G],float); W=np.array([g[3] for g in G])
def res(w): return np.r_[((proj(w,P)-U)*W[:,None]).ravel(),(w[7]-585)/60,(w[8]-1290)/60,(w[6]-1500)/250]
if __name__=="__main__":
    best=None
    for ex,ey,ea in ((-15,20,-160),(-5,15,-165),(-25,20,-150),(5,20,-170),(-30,10,-140)):
        o=np.array([ex,ey,ea],float); z=np.array([22.,8,-124])-o; z/=np.linalg.norm(z); h=np.array([0,1.,0]); x=np.cross(z,h); x/=np.linalg.norm(x); y=np.cross(z,x)
        for sx in (1,-1):
            R=np.array([x*sx,y*sx if sx<0 else y,z]); 
            if np.linalg.det(R)<0: R[0]*=-1
            t=np.arccos(np.clip((np.trace(R)-1)/2,-1,1)); r=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])/(2*np.sin(t)+1e-9)*t; s=least_squares(res,np.r_[r,o,1500,585,1290],loss="soft_l1",f_scale=8,x_scale=[.1]*3+[2]*3+[100]*3,max_nfev=300)
            if best is None or s.cost<best.cost: best=s
    w=best.x; np.save(T+"refonte/retours_copie8/porte/cale.npy",w); print("cout",best.cost,"oeil H",w[3:6].round(1),"f",w[6:9].round(0))
    for g,e in zip(G,proj(w,P)-U): print("%-14s ecart px %6.1f %6.1f"%(g[0],*e))

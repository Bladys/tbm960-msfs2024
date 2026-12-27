# -*- coding: utf-8 -*-
"""camera de la photo N910ZB (usine de Tarbes, 1024 px, OBJECTIF FISHEYE, vue de l'arriere gauche au-dessus, volets sortis), d'apres les pieces fixes ; range cam_n910.npz
modele : r = f (th + k3 th^3), point principal au centre de l'image ; c = centre (3), vecteur de rotation (3), ln f, k3"""
import sys; sys.dont_write_bytecode=True
sys.path[:0]=["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile","C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet"]
import numpy as np, cotes_aile as G, calage_dga as CD
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
np.set_printoptions(suppress=True,precision=2,linewidth=170)
coin=CD.coin; h=CD.h; W,H=1024,697; O=CD.O
def proj(c,X):
    d=(np.atleast_2d(X)-c[:3])@Ro.from_rotvec(c[3:6]).as_matrix().T; f=np.exp(c[6]); r=np.hypot(d[:,0],d[:,1]); th=np.arctan2(r,d[:,2]); q=f*(th+c[7]*th**3)/np.maximum(r,1e-9); return np.stack([W/2+q*d[:,0],H/2+q*d[:,1]],1)
yr=G.Y_ESSIEU_POSE
F={"levre_int":(coin("fixe_i",G.LEVRE),(471.7,473.7),.6),"levre_ext":(coin("fixe_e",G.LEVRE),(125.0,424.3),.6),"ail_av":(coin("aileron_i",G.AILERON_H),(122.8,423.6),.8),"ail_bf":(coin("aileron_i",G.a_bf),(116,432.6),.7),
   "ail_ext_bf":(coin("aileron_e",G.a_bf),(47.5,413.6),1.0),"bouchon":(h(G.BOUCHON["x"],G.BOUCHON["a"]),(126.7,410),2.0),"clo_ar":(h(G.CLOISON["x"],G.CLOISON["a"][1]),(236.4,445.5),.8),
   "pneu_bas":(G.P3(G.X_JAMBE,yr-7.6,G.A_JAMBE),(371.0,534.5),1.5),"pneu_ar":(G.P3(G.X_JAMBE,yr,G.A_JAMBE-8.8),(372.0,519.0),2.0)}
N=list(F); X=np.array([F[n][0] for n in N]); U=np.array([F[n][1] for n in N]); S=np.array([F[n][2] for n in N])
def coin_bf(nom):
    x=200. if nom=="volet_e" else 31.
    for _ in range(30): a=float(G.a_bf(x)); x=float(G.x_plan(nom,G.y_haut(x,a),a))
    return h(x,a)
if __name__=="__main__":
    best=None
    for dist in (150,250,400):
        for az in (0,20,40,60):
            for si in (0,8,18):
                a,e=np.radians(az),np.radians(si); vis=np.array([-np.sin(a)*np.cos(e),-np.sin(e),np.cos(a)*np.cos(e)]); C=np.array([110,-10,-165.])-dist*vis; xd=np.cross(vis,[0,1,0.]); xd/=np.linalg.norm(xd); yb=np.cross(vis,xd); R=np.stack([xd,yb,vis])
                q=least_squares(lambda c:np.r_[((proj(c,X)-U)/S[:,None]).ravel(),(c[6]-np.log(440))/.08,c[7]/.05],np.r_[C,Ro.from_matrix(R).as_rotvec(),np.log(440.),0.0],x_scale=[50,50,50,.1,.1,.1,.1,.05],loss="soft_l1",f_scale=3,max_nfev=600)
                if best is None or q.cost<best.cost-1e-3: best=q; print("dist",dist,"az",az,"site",si,"cout %.2f"%q.cost,q.x[:3])
    c=best.x; np.savez(O+"cam_n910.npz",c=c); e=proj(c,X)-U
    print("camera",c[:3],"f",np.exp(c[6]),"k3",c[7]); print({n:v.round(1).tolist() for n,v in zip(N,e)}); print("ecart moyen quadratique %.2f px"%np.sqrt((e**2).sum(1).mean()))
    for deg in (10.,30.,34.,36.):
        M=G.tourne_volet(deg); f=lambda P:proj(c,G.applique(M,np.atleast_2d(P)))[0]
        print(deg,"BF ext",f(coin_bf("volet_e")),"photo (112.8,448.6) ; BF int",f(coin_bf("volet_i")),"photo (484.3,506.3)")

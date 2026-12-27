# -*- coding: utf-8 -*-
"""camera de la photo DGA 1372 (3488 px, volet gauche a 34 deg) dans le repere H, d'apres les pieces FIXES de l'aile ; range cam_dga.npz"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile")
import numpy as np, cotes_aile as G
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
np.set_printoptions(suppress=True,precision=2,linewidth=160)
O="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet/"
W,H=3488,2128
def proj(c,X):
    """c : centre (3), vecteur de rotation (3), ln f, pp (2), k1 -> pixels ; camera : x droite, y bas, z avant"""
    d=(np.atleast_2d(X)-c[:3])@Ro.from_rotvec(c[3:6]).as_matrix().T; f=np.exp(c[6]); u,v=d[:,0]/d[:,2],d[:,1]/d[:,2]; g=1+c[9]*(u*u+v*v); return np.stack([W/2+c[7]+f*g*u,H/2+c[8]+f*g*v],1)
h=lambda x,a,d=0.0:G.peau(x,a,"h",d)[0]
def coin(nom,ligne):                                          # coin entre un plan de bout et une ligne de la peau d'extrados
    x=200. if not nom.endswith("fixe_i") else 31.
    for _ in range(30):
        a=float(ligne(x)); x=float(G.x_plan(nom,G.y_haut(x,a),a))
    return h(x,float(ligne(x)))
FIXES={"levre_ext":(coin("fixe_e",G.LEVRE),(714.2,1529.7),1.5),"levre_int":(coin("fixe_i",G.LEVRE),(1689.5,1185.8),2.5),"ail_av":(coin("aileron_i",G.AILERON_H),(683,1495.5),1.5),"ail_bf":(coin("aileron_i",G.a_bf),(741.5,1567.5),2),
 "spo_ar_e":(h(G.X_SPOILER[1],float(G.SPOILER_AR(G.X_SPOILER[1]))),(710.8,1485.5),2),"spo_av_e":(h(G.X_SPOILER[1],float(G.SPOILER_AV(G.X_SPOILER[1]))),(700.3,1472.5),2),"spo_ar_i":(h(G.X_SPOILER[0],float(G.SPOILER_AR(G.X_SPOILER[0]))),(1027.8,1372),2.5),
 "clo_av":(h(G.CLOISON["x"],G.CLOISON["a"][0]),(917.5,1254),4),"clo_ar":(h(G.CLOISON["x"],G.CLOISON["a"][1]),(1084.7,1398),3),"bouchon":(h(G.BOUCHON["x"],G.BOUCHON["a"]),(585.3,1427.1),3),
 "marche_ae":(h(G.MARCHE["x"][1],G.MARCHE["a"][1]),(1430.5,1078.8),4),"marche_ai":(h(G.MARCHE["x"][0],G.MARCHE["a"][1]),(1504.7,1049.8),4),"joint":(h(G.X_JOINT_PEAU,43.25-5.37/.0254),(1222.5,1275.2),6),
 "ail_ext_av":(coin("aileron_e",G.AILERON_H),(386.2,1602.3),3),"ail_ext_bf":(coin("aileron_e",G.a_bf),(436.2,1670),3)}
N=list(FIXES); X=np.array([FIXES[n][0] for n in N]); U=np.array([FIXES[n][1] for n in N]); S=np.array([FIXES[n][2] for n in N])
def resout():
    best=None
    for dist in (300,450,650):                                # l'appareil est en arriere, a gauche et au-dessus
        for az in (130,150,170):                              # azimut de visee
            for si in (25,35):
                a,e=np.radians(az),np.radians(si); vis=np.array([-np.sin(a)*np.cos(e),-np.sin(e),-np.cos(a)*np.cos(e)]); C=np.array([110,-10,-165.])-dist*vis; z=vis/np.linalg.norm(vis); xd=np.cross(z,[0,1,0.]); xd/=np.linalg.norm(xd); yb=np.cross(z,xd); R=np.stack([xd,yb,z]); 
                if np.linalg.det(R)<0: continue
                c0=np.r_[C,Ro.from_matrix(R).as_rotvec(),np.log(dist*9.)]
                q=least_squares(lambda c:((proj(np.r_[c,0,0,0],X)-U)/S[:,None]).ravel(),c0,x_scale=[50,50,50,.1,.1,.1,.1],loss="soft_l1",f_scale=3,max_nfev=300)
                if best is None or q.cost<best.cost: best=q
    q=least_squares(lambda c:np.r_[((proj(c,X)-U)/S[:,None]).ravel(),c[7]/300,c[8]/300,c[9]/.05],np.r_[best.x,0,0,0],x_scale=[50,50,50,.1,.1,.1,.1,50,50,.05],loss="soft_l1",f_scale=2,max_nfev=500); return q.x,q
if __name__=="__main__":
    c,q=resout(); np.savez(O+"cam_dga.npz",c=c); e=proj(c,X)-U
    print("camera",c[:3],"f",np.exp(c[6]),"pp",c[7:9],"k1",c[9]); print({n:v.round(1).tolist() for n,v in zip(N,e)}); print("ecart moyen quadratique %.2f px"%np.sqrt((e**2).sum(1).mean()))
    M=G.tourne_volet(34.); f=lambda P:proj(c,G.applique(M,np.atleast_2d(P)))
    def cb(nom): return coin(nom,G.a_bf)
    def coin_bf(nom):
        x=200. if nom=="volet_e" else 31.
        for _ in range(30):
            a=float(G.a_bf(x)); x=float(G.x_plan(nom,G.y_haut(x,a),a))
        return h(x,a)
    print("BF bout ext",f(coin_bf("volet_e")),"photo (757.5,1636)"); print("BF bout int",f(coin_bf("volet_i")),"photo (1754.5,1306)")
    p=G.applique(M,coin_bf("volet_e")[None])[0]; print("echelle : 1 px =",25.4*np.linalg.norm(p-c[:3])/np.exp(c[6]),"mm au bout externe ;",25.4*np.linalg.norm(G.applique(M,coin_bf("volet_i")[None])[0]-c[:3])/np.exp(c[6]),"mm au bout interne")

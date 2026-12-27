# cale la camera de la photo officielle "garantie" (686x440) sur les points connus de la jambe (repere T, pouces vrais)
import sys,json,math,numpy as np
sys.path.insert(0,"src")
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
import cotes_train as K
c0=np.array([343.,220.])
F=[((-3.80,21.87,3.0),(171.8,130.2),1),((-1.86,14.82,2.85),(178,188),1.5),((1.86,14.82,2.85),(221.3,188),1.5)]                     # fixes
Rr=[((0,14.89,3.22),(198,184.7),1),((1.862,13.35,2.23),(220.5,205),1.2)]                                                             # tournants
Cc=[((1.88,8.875,2.47),(208.5,265),1),((-1.88,8.875,2.47),(154.5,266),1),((0,8.95,3.32),(180,262),1),((4.47,.04,1.53),(226,385),1),((4.95,0,.286),(234.5,388),1.2),((2.18,3.25,.286),(203.5,344.5),2)]
G=[(1.28,(196.5,204),1.2),(-.86,(165.5,204),1.2)]                                                                                    # genou
def pts(c,s):
    q=math.radians(s); Rz=np.array([[math.cos(q),0,math.sin(q)],[0,1,0],[-math.sin(q),0,math.cos(q)]]); O=[]
    for P,m,w in F: O.append((np.array(P,float),m,w))
    for P,m,w in Rr: O.append((Rz@np.array(P,float),m,w))
    for P,m,w in Cc: O.append((Rz@(np.array(P,float)+[0,c,0]),m,w))
    k,_,_=K._compas(c)
    for x,m,w in G: O.append((Rz@np.array([x,k[0],k[1]]),m,w))
    return O
def proj(p,X):
    R=Rot.from_rotvec(p[:3]).as_matrix(); Y=(R@np.asarray(X,float).T).T+p[3:6]; return c0+p[6]*Y[...,:2]/Y[...,2:3]
def res(p):
    O=pts(p[7],p[8]); P=proj(p,np.array([o[0] for o in O])); r=(P-np.array([o[1] for o in O]))/np.array([o[2] for o in O])[:,None]; return np.r_[r.ravel(),(p[7]-0)/1.5,(p[8])/6,(p[6]-600)/250]
best=None
# depart : camera devant, a gauche, plus bas. axes image : x droite = gauche avion (+X), y bas = -Y, z profondeur = -Z
for az in (10,25,40):
    for el in (-10,0,15,30):
        B=np.array([[1,0,0],[0,-1,0],[0,0,-1.]]); R=Rot.from_euler("yx",[az,el],degrees=True).as_matrix(); R0=B@R
        for d in (40,60): 
            p0=np.r_[Rot.from_matrix(R0).as_rotvec(),-10,10,d,600,0,0]; s=least_squares(res,p0,loss="soft_l1",x_scale=np.r_[.1,.1,.1,5,5,10,100,1,5],max_nfev=400)
            if best is None or s.cost<best.cost: best=s
p=best.x; print("cout",best.cost); print("f %.1f  compression %.2f  braquage %.1f"%tuple(p[6:9])); R=Rot.from_rotvec(p[:3]).as_matrix(); C=-R.T@p[3:6]; print("camera dans T",np.round(C,1),"dans H",np.round(K.t(*C),1))
O=pts(p[7],p[8]); P=proj(p,np.array([o[0] for o in O]))
for (X,m,w),q in zip(O,P): print(np.round(X,2),"mesure",m,"calcul",np.round(q,1),"ecart",np.round(q-np.array(m),1))
# camera dans H : Xc = R (T^-1 X_H) + t
T=K.H2T; RH=R@T[:3,:3]; tH=R@T[:3,3]+p[3:6]; cam=dict(R=RH.tolist(),t=tH.tolist(),f=float(p[6]),c=[343.,220.],taille=[686,440],compression=float(p[7]),braquage=float(p[8])); json.dump(cam,open("cam_garantie.json","w"))
pj=lambda X:proj(p,np.array([K.h(*X)]))[0]
for n,X,m in [("porte D bas av",(-5.45,-30.2,-44.9),(135.5,145)),("porte G bas av",(5.9,-30.2,-44.9),(258,141)),("ouverture av D",(-6.2,-24,-44.9),(140,89)),("ouverture av G",(6.2,-24,-44.9),(265,91)),("porte G bas ar",(5.9,-31.8,-88.0),(307.5,254)),("ouverture ar G",(6.6,-25.15,-88.1),(290,229.5)),("ovale G",(10.8,-24.45,-62.8),(325,178)),("ouie1 G int av",(7.35,-24.2,-49),(288,118)),("ouie1 G ext av",(11.35,-23.9,-49),(329,112))]: print(n,np.round(pj(X),1),m)

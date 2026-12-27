# k89.py : déperditeur de la direction : points dans le repère de la gouverne, moindres carrés sur les deux photos de N2PD ; contrôle sur N14NX
import numpy as np
from sansblender import E
from k39 import cam
import mouvement_fus as K
from scipy.optimize import least_squares
P,_=cam("bl"); P2,_=cam("p2"); PN,_=cam("nx"); m=lambda d: np.array(K.etat(direction=float(d))["QUEUE_DIRECTION"]); A,B=m(-16.5),m(2.78); f=lambda M,q: M[:3,:3]@q+M[:3,3]
PT=dict(avant=((3848.1,113.8),None),collier=((3853.9,73.6),(3624.5,163.1)),laiton=((3858.8,49.5),(3684.3,150.2)),pointe=((3859.1,46.6),(3689.7,149.0)))
Q={}
for k,(u,v) in PT.items():
    if v is None: continue
    r=least_squares(lambda q: np.r_[P(f(A,q)[None])[0]-u,P2(f(B,q)[None])[0]-v],[-.5,102.,-402.]); Q[k]=r.x; print(k,r.x.round(2).tolist(),"residus px",r.fun.round(1).tolist(),"N14NX",PN(r.x[None]).round(1).tolist())
d=Q["laiton"]-Q["collier"]; print("direction collier -> laiton",(d/np.linalg.norm(d)).round(3).tolist(),np.linalg.norm(d).round(2))
for y in (101.5,102,102.5,103): print(y,"bf",float(E.bf_derive(y)).__round__(2),"x peau a -399",float(E.x_haut(y,-399.)).__round__(3))
print("N14NX mesure : fin du corps (3503.6,802.1), laiton (3567.4,819.5), passage au bord de fuite (3485,796.7)")
# le bout avant est derrière la gouverne de profil : cherché sur la droite du corps
q=Q["collier"]; 
for L in (3.8,4.2,4.57,5.0):
    for dd in ((0,.03,1),(0,.06,1),(0,.1,1),(.05,.06,1)): w=np.array(dd)/np.linalg.norm(dd); print(L,dd,(q+L*w).round(2).tolist(),P(f(A,q+L*w)[None]).round(1).tolist(),"photo (3848.1,113.8)")
print("---- rayon du bout avant et de points du corps, dans le repère de la gouverne")
c=J=None
from k88 import ray
I=np.linalg.inv(A)
for nom,u in (("bout avant",(3848.1,113.8)),("fin du gros corps, avant",(3800+400/7.7,20+(1255-587.5)/7.7)),("milieu",(3800+402/7.7,20+(1170-587.5)/7.7)),("socle avant, a gauche",(3800+345/7.7,20+(1240-587.5)/7.7)),("socle arriere",(3800+345/7.7,20+(1060-587.5)/7.7))):
    p,d=ray("bl",u); p=I[:3,:3]@p+I[:3,3]; d=I[:3,:3]@d; o=[]
    for a in (-394,-395,-396,-397,-398,-399,-400): s=(a-p[2])/d[2]; q=p+s*d; o.append("a %d x %.2f y %.2f peau %.2f"%(a,q[0],q[1],-float(E.x_haut(q[1],a))))
    print(nom,"\n   ","\n    ".join(o))

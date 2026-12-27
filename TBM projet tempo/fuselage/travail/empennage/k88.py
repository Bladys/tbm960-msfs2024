# k88.py : déperditeur de profondeur de N2PD : trois points triangulés sur les deux photos, ramenés au neutre
import numpy as np
from sansblender import E
from k39 import cam
import mouvement_fus as K
def ray(n,u):
    P,c=cam(n); R=np.array(c["R"]); d=np.array([(u[0]-c["w"]/2)/c["f"],(u[1]-c["h"]/2)/c["f"],1.0])@R; return np.array(c["pos"]),d/np.linalg.norm(d)
def tri(a,b):
    (p,d),(q,e)=a,b; A=np.array([[d@d,-d@e],[d@e,-e@e]]); s,t=np.linalg.solve(A,[(q-p)@d,(q-p)@e]); m,n=p+s*d,q+t*e; return .5*(m+n),np.linalg.norm(m-n)
PT=dict(avant=((2120.1,1461.1),(2564.8,1081.6)),collier=((2112.8,1471.3),(2614.0,1092.1)),laiton=((2106.7,1487.5),(2662.1,1105.2)))
for d in (-9.3,-10):
    M=np.array(K.etat(profondeur=float(d),direction=0,tab_dir=0,tab_prof=0)["QUEUE_PROFONDEUR_G"]); I=np.linalg.inv(M); L=[]
    for k,(u,v) in PT.items():
        p,e=tri(ray("bl",u),ray("p2",v)); q=I[:3,:3]@p+I[:3,3]; L.append(q); print(d,k,"photo",p.round(2).tolist(),"ecart %.2f"%e,"neutre",q.round(2).tolist(),"au-dessus de la peau %.2f"%(q[1]-float(E.y_plan(q[0],q[2],1))) if q[2]>E.bf_plan(q[0]) else "derriere le bord de fuite de %.2f"%(E.bf_plan(q[0])-q[2]))
    v=L[2]-L[0]; print("  direction",(v/np.linalg.norm(v)).round(3).tolist(),"longueurs",np.linalg.norm(L[1]-L[0]).round(2),np.linalg.norm(L[2]-L[1]).round(2),"BF a x=94 : %.2f"%E.bf_plan(94))
# N14NX : rayon de la naissance de la tige et du laiton, coupés par le plan x = const de N2PD
for u in ((5077.7,1889.9),(5178.6,1925.7)):
    p,d=ray("nx",u)
    for x in (93,94,95): s=(x-p[0])/d[0]; print("nx",u,"x",x,(p+s*d).round(2).tolist())

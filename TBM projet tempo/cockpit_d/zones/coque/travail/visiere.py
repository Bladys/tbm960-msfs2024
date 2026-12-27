"""visiere.py : le pare-soleil gauche, baisse de 0 a 62 degres, contre le reste de la coque, les voisins, la vitre et la tete du pilote"""
import json, numpy as np
from croise import *
F=np.load("nappes.npz"); I=json.loads(bytes(F["info"]).decode()); T={}
for k,m in enumerate(I):
    if "%d_b_v"%k in F.files:
        v=F["%d_b_v"%k]; q=F["%d_b_q"%k]; T.setdefault((m["noeud"],m["ile"]),[]).append(v[np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])])
T={k:np.concatenate(v) for k,v in T.items()}; J=json.load(open("pivots.json"))["PS"]; e=np.array(J["axe"],float); p=np.array(J["pivot"],float); print("axe",e.round(3),"pivot",p.round(2))
B={k:v for k,v in T.items() if k[0] in("COQ_PLAFOND","COQ_CAPOT_MONTANT","SUP_032_01_FIXE","COQ_PAROI_G","SUP_032_02")}
for d in (0,-31,-62):
    a=np.radians(d); K=np.array([[0,-e[2],e[1]],[e[2],0,-e[0]],[-e[1],e[0],0]]); R=np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
    A={k:(v-p)@R.T+p for k,v in T.items() if k[0]=="SUP_032_01"}; print("---",d,"deg ; etendue",np.concatenate(list(A.values())).reshape(-1,3).min(0).round(1),np.concatenate(list(A.values())).reshape(-1,3).max(0).round(1)); rapport(A,B,"")

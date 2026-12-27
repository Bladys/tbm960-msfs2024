"""visiere2.py : place libre autour de la feuille du pare-soleil : pour chaque angle, part de la feuille (u, v en mm) qui touche les pieces fixes ou la garniture"""
import json, numpy as np
from croise import *
F=np.load("nappes.npz"); I=json.loads(bytes(F["info"]).decode()); T={}
for k,m in enumerate(I):
    if "%d_b_v"%k in F.files: v=F["%d_b_v"%k]; q=F["%d_b_q"%k]; T.setdefault((m["noeud"],m["ile"]),[]).append(v[np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])])
T={k:np.concatenate(v) for k,v in T.items()}; J=json.load(open("pivots.json"))["PS"]; e=np.array(J["axe"],float); p=np.array(J["pivot"],float); n=np.array(J["n"],float); w=np.cross(n,e)
B=np.concatenate([aretes(v) for k,v in T.items() if k[0] in("COQ_PLAFOND","COQ_CAPOT_MONTANT","SUP_032_01_FIXE")]); A=np.concatenate([v for k,v in T.items() if k[0]=="SUP_032_01" and k[1].startswith("feuille")])
P=(A.reshape(-1,3)-p); print("feuille u %.1f a %.1f mm (0 = pivot), v %.1f a %.1f"%((P@e).min()*25.4,(P@e).max()*25.4,(P@w).min()*25.4,(P@w).max()*25.4))
for d in range(0,-81,-10):
    a=np.radians(d); K=np.array([[0,-e[2],e[1]],[e[2],0,-e[0]],[-e[1],e[0],0]]); R=np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K; Q=coupe(((B-p)@R),A-p); u=(Q@np.stack([e,w],1))*25.4      # pieces fixes ramenees dans le repere de la feuille
    if len(u): g=u[:,0]<-40; [print("%4d deg %-8s %3d points, u %.0f/%.0f v %.0f/%.0f"%(d,t,h.sum(),*u[h][:,0][[u[h][:,0].argmin(),u[h][:,0].argmax()]],u[h][:,1].min(),u[h][:,1].max())) for t,h in (("coin",g),("milieu",~g)) if h.any()]
    else: print(d,"deg libre")

"""axe.py PIECE x y s : points de l'axe des tubes de la piece au plus pres de (x ; y ; s)"""
import sys; A=sys.argv[1:]; sys.argv=["atelier.py"]; import atelier as AT, numpy as np
D,E=AT.tout([A[0]]); p=np.array([float(v) for v in A[1:4]]); L=[]
for t in D[A[0]].tubes:
    Q=np.c_[t["P"][:,:2],-3.85-t["P"][:,2]]; S=np.concatenate([np.linspace(a,b,20) for a,b in zip(Q,Q[1:])]); d=np.linalg.norm(S-p,axis=1); i=d.argmin(); L.append((d[i],S[i],t["r"][0],np.linalg.norm(S-Q[0],axis=1)[i]))
for d,s,r,_ in sorted(L,key=lambda q:q[0])[:5]: print("%.2f  (%.2f;%.2f;s %.2f) r %.3f"%(d,*s,r))

import os,sys,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cab_faux; from cab_faux import T
import numpy as np, peau as K
Z=np.load(T+"refonte/porte6/essai_montage/avant.npz"); P=Z["P"]/.0254; meta=json.loads(str(Z["meta"]))
g=lambda n:np.concatenate([P[p["deb"]:p["deb"]+p["n"]] for p in meta if p["noeud"]==n]).reshape(-1,3)
for sx,n in ((1,"SIE_023_02"),(-1,"SIE_023_01")):
    X=g(n); q,e=K.vers_carte(X); q=q*[sx,1]
    for nom,m,o in (("coupe",q[:,1]>-155.5,(22.95,-150.95)),("boite",q[:,1]<-156,(20.45,-159.5))):
        Q,E=q[m],e[m]; U=Q-o; t=np.degrees(np.arctan2(U[:,1],U[:,0])); r=np.hypot(*U.T); print(n,nom)
        for k in range(-180,180,20):
            s=(t>=k)&(t<k+20)
            if not s.any(): continue
            R=r[s]; F=E[s]; j=np.argmax(R); hi=F>-15
            print("  %4d : bord dehors r %.2f e %.1f ; tous e>-15 : r %.2f..%.2f e %.1f..%.1f ; profil"%(k,R[j],F[j],R[hi].min(),R[hi].max(),F[hi].min(),F[hi].max()), sorted({(round(float(a),1),round(float(b))) for a,b in zip(R,F)},reverse=True)[:9] if k in(-180,-100,-60,0,80,160) else "")
A=g("SIE_023_02"); B=g("SIE_023_01")*[-1,1,1]; print("symetrie",np.abs(A.min(0)-B.min(0)).max(),np.abs(A.max(0)-B.max(0)).max())

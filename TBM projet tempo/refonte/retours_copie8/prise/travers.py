# travers.py <npz> : ce qui traverse la garniture haute autour de la prise de main, cote pilote (et le montant copilote)
import sys, numpy as np
d=np.load("refonte/retours_copie8/porte/%s.npz"%sys.argv[1]); no=d["noms"].astype(str); mt=d["mats"].astype(str); A=d["P"].astype(float); Ob,T=d["O"],d["T"]
for piece,s in (("PP_GARNITURE_HAUT",1),("PP6_MONTANT_D",-1)):
    b0,b1=np.array((18.5,16.5,-137.)),np.array((24.8,27.5,-120.)); Q=A*np.array((s,1,1)); dans=((Q>b0-.3)&(Q<b1+.3)).all(2).any(1); i0=list(no).index(piece); H=Q[(Ob==i0)&dans]; H=H if s>0 else H[:,::-1]; mh=mt[T[(Ob==i0)&dans]]; k=mh!="noir_mat"; H=H[k]; G=np.cross(H[:,1]-H[:,0],H[:,2]-H[:,0]); G/=np.linalg.norm(G,axis=1)[:,None]+1e-12
    for j in np.unique(Ob[dans]):
        if j==i0 or no[j] in ("PP_VOYANTS","PP_VOYANTS_VERRE","PP_REPERES","PP_JOINT_GLACE","PP6_JOINTS_D","PP_PLACARD") or "VITRE" in no[j]: continue
        X=np.unique(Q[(Ob==j)&dans].reshape(-1,3).round(3),axis=0); X=X[((X>b0)&(X<b1)).all(1)]; m=-99; ou=None; n=0
        for x in X:
            v=x-H[:,0]; dn=(v*G).sum(1); c=np.flatnonzero(abs(dn)<.9)
            if not len(c): continue
            pj=x-G[c]*dn[c][:,None]; a,b,cc=H[c,0],H[c,1],H[c,2]; ok=((np.cross(b-a,pj-a)*G[c]).sum(1)>=-1e-6)&((np.cross(cc-b,pj-b)*G[c]).sum(1)>=-1e-6)&((np.cross(a-cc,pj-cc)*G[c]).sum(1)>=-1e-6)
            if ok.any(): z=dn[c][ok]; z=z[np.argmin(abs(z))]*25.4; n+=z>-.5; m,ou=(z,x) if z>m else (m,ou)
        if m>-3: print(piece,"<-",no[j],"max %.1f mm (>0 = visible) en"%m,ou.round(2),"points > -0,5 mm :",int(n))
print("fini")

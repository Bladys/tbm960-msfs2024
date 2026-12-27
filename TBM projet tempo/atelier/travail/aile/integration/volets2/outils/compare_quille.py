import sys; sys.dont_write_bytecode=True
W0="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0]=[W0+"commun",W0+"aile"]
import numpy as np, cotes_aile as G
np.set_printoptions(suppress=True,precision=1,linewidth=230)
A,B=np.load(sys.argv[1]),np.load(sys.argv[2])
def H(k,X): o=np.array(G.RAILS[k].pt(0,0,0)); E=np.stack([np.array(G.RAILS[k].pt(*e))-o for e in np.eye(3)],1); return np.linalg.solve(E,(np.asarray(X)-o).T).T
for k in "ECI":
    for nom in ("FIXE","MOBILE"):
        n="CARENAGE_%s_%s"%(nom,k); 
        for lab,Z in (("avant",A),("apres",B)):
            P=H(k,Z[n]); T=Z[n+"__t"]; ss=np.linspace(P[:,0].min()+2,P[:,0].max()-2,12); L=[]
            for s in ss:
                q=[]
                for t in T:
                    v=P[t]
                    for a,c in ((0,1),(1,2),(2,0)):
                        if (v[a][0]-s)*(v[c][0]-s)<=0 and v[a][0]!=v[c][0]: u=(s-v[a][0])/(v[c][0]-v[a][0]); q.append(v[a]+(v[c]-v[a])*u)
                q=np.array(q); i=q[:,1].argmin(); L.append((s,q[i,1],q[i,2],q[:,2].min(),q[:,2].max()))
            L=np.array(L); print(k,nom,lab); print("   s",L[:,0]); print("   h bas",L[:,1]); print("   t du bas",L[:,2]); print("   t min",L[:,3]); print("   t max",L[:,4])

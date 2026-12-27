# uvsup.py <u.npz> [NOM] : etirement par objet et recouvrements d'UV par atlas (pixels couverts par deux ilots de places differentes)
import sys, numpy as np
Z=np.load(sys.argv[1]); N=[tuple(map(str,x)) for x in Z["noms"]]; R=2048
def aire(U): a=U[:,1]-U[:,0]; b=U[:,2]-U[:,0]; return abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])/2
for at in sorted({a for _,_,a in N}):
    G=np.zeros((R,R),np.int32); K=np.full((R,R),-1,np.int64); rec={}
    for i,(n,g,a) in enumerate(N):
        if a!=at: continue
        U=Z["u_"+n]*R; P=Z["p_"+n]; f=Z["f_"+n]
        for t in np.where(aire(U)>.3)[0]:
            u=U[t]; lo=np.floor(u.min(0)).astype(int); hi=np.ceil(u.max(0)).astype(int); 
            if (hi-lo).max()>R or lo.min()<0 or hi.max()>R: continue
            X,Y=np.meshgrid(np.arange(lo[0],hi[0])+.5,np.arange(lo[1],hi[1])+.5); d=(u[1,0]-u[0,0])*(u[2,1]-u[0,1])-(u[1,1]-u[0,1])*(u[2,0]-u[0,0]); w1=((X-u[0,0])*(u[2,1]-u[0,1])-(Y-u[0,1])*(u[2,0]-u[0,0]))/d; w2=((u[1,0]-u[0,0])*(Y-u[0,1])-(u[1,1]-u[0,1])*(X-u[0,0]))/d
            m=(w1>.02)&(w2>.02)&(w1+w2<.98)
            if not m.any(): continue
            ys,xs=np.where(m); ys+=lo[1]; xs+=lo[0]; pris=K[ys,xs]; id_=i*10**6+int(f[t]); q=(pris>=0)&(pris!=id_)
            if q.any():
                for k in np.unique(pris[q]//10**6): rec[(N[k][0],n)]=rec.get((N[k][0],n),0)+int((pris[q]//10**6==k).sum())
            K[ys,xs]=id_; G[ys,xs]+=1
    print("== atlas",at,"couverture %.1f %%"%(100*(G>0).mean()),"recouvrements entre objets differents :",sorted([(v,k) for k,v in rec.items() if k[0]!=k[1]],reverse=True)[:14]); print("   dans un meme objet :",sorted([(v,k[0]) for k,v in rec.items() if k[0]==k[1]],reverse=True)[:14])

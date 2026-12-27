import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
from ras import *
M=Modele().geo(); V=M.V; F=M.F; P=V[F]; A_,N_,O_=(tex("TBM960_EMPENNAGE",q) for q in ("ALBD","NORM","COMP"))
def haut(xs,as_,cote):
    k=np.nonzero((P[:,:,0]*cote).max(1)>xs.min())[0]; k=k[((P[k][:,:,0]*cote).min(1)<xs.max())&(P[k][:,:,2].max(1)>as_.min())&(P[k][:,:,2].min(1)<as_.max())&(P[k][:,:,1].min(1)>15)&(P[k][:,:,1].max(1)<34)]; T=P[k]; R=[]
    for a in as_:
        L=[]
        for x in xs:
            X=x*cote; A,B,C=T[:,0],T[:,1],T[:,2]; d=(B[:,0]-A[:,0])*(C[:,2]-A[:,2])-(B[:,2]-A[:,2])*(C[:,0]-A[:,0]); d=np.where(np.abs(d)<1e-9,1e-9,d); u=((X-A[:,0])*(C[:,2]-A[:,2])-(a-A[:,2])*(C[:,0]-A[:,0]))/d; v=((B[:,0]-A[:,0])*(a-A[:,2])-(B[:,2]-A[:,2])*(X-A[:,0]))/d; m=np.nonzero((u>=0)&(v>=0)&(u+v<=1))[0]
            y=A[m,1]+u[m]*(B[m,1]-A[m,1])+v[m]*(C[m,1]-A[m,1]); j=m[np.argmax(y)]; w=np.array([1-u[j]-v[j],u[j],v[j]]); uv=(M.UV[F[k[j]]].T@w)[None]; n=M.NO[F[k[j]]].T@w; L.append((lire(A_,uv)[0,:3].mean(),lire(N_,uv)[0,:2],lire(O_,uv)[0,:3],n/np.linalg.norm(n),uv[0]))
        R.append(L)
    return R
xs=np.arange(43.6,46.2,.2); as_=np.arange(-358.7,-357.1,.15)
for c in (1,-1):
    R=haut(xs,as_,c); print("cote",c,"x",np.round(xs,1).tolist())
    for a,L in zip(as_,R): print("a %.2f"%a,"coul"," ".join("%3d"%round(l[0]*255) for l in L),"| rug"," ".join("%.2f"%l[2][1] for l in L),"| relief x"," ".join("%.2f"%l[1][0] for l in L),"| normale y"," ".join("%.2f"%l[3][1] for l in L))

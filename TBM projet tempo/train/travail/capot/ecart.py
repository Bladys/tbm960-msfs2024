# ecart.py : la ou une piece validee du capot a vraiment bouge (distance point-triangle entre les deux versions, seuil 0,02 in)
import sys, numpy as np
from scipy.spatial import cKDTree
from carte import points
A=np.load(sys.argv[1]); B=np.load(sys.argv[2])
def dist_tri(P,T):
    # distance de chaque point P[i] au triangle T[i]
    a,b,c=T[:,0],T[:,1],T[:,2]; ab,ac,ap=b-a,c-a,P-a; d1=(ab*ap).sum(1); d2=(ac*ap).sum(1); bp=P-b; d3=(ab*bp).sum(1); d4=(ac*bp).sum(1); cp=P-c; d5=(ab*cp).sum(1); d6=(ac*cp).sum(1)
    vc=d1*d4-d3*d2; vb=d5*d2-d1*d6; va=d3*d6-d5*d4; den=va+vb+vc; den=np.where(np.abs(den)<1e-15,1e-15,den); v=vb/den; w=vc/den; dedans=(va>=0)&(vb>=0)&(vc>=0); q=a+ab*v[:,None]+ac*w[:,None]
    def seg(p,u,v_): d=v_-u; t=np.clip(((p-u)*d).sum(1)/np.maximum((d*d).sum(1),1e-15),0,1); return u+d*t[:,None]
    D=np.min([np.linalg.norm(P-seg(P,x,y),axis=1) for x,y in ((a,b),(b,c),(c,a))],axis=0); return np.where(dedans,np.minimum(D,np.linalg.norm(P-q,axis=1)),D)
def surf(Z,n): return Z["v_"+n].astype(float)[Z["t_"+n]]
def echant(T,pas):
    ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; k=np.maximum(1,np.ceil(ar/pas**2).astype(int)); i=np.repeat(np.arange(len(T)),k); r=np.random.default_rng(1).random((len(i),2)); m=r.sum(1)>1; r[m]=1-r[m]; t=T[i]; return t[:,0]+(t[:,1]-t[:,0])*r[:,:1]+(t[:,2]-t[:,0])*r[:,1:],i
for n in sys.argv[3].split(","):
    for a,b,mot in ((A,B,"disparu"),(B,A,"apparu")):
        Ta,Tb=surf(a,n),surf(b,n); P,_=echant(Ta,.15); Q,iq=echant(Tb,.10); K=cKDTree(Q); best=np.full(len(P),9e9)
        d,j=K.query(P,k=24); 
        for k in range(24): best=np.minimum(best,dist_tri(P,Tb[iq[j[:,k]]]))
        q=P[best>.02]; print("%-18s %-8s %5.2f %% de la surface"%(n,mot,100*len(q)/len(P)),end=" ")
        if len(q):
            s=-3.85-q[:,2]; h,e=np.histogram(s,bins=np.arange(0,76,3)); print(" x %.1f/%.1f y %.1f/%.1f  par tranche de s :"%(q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max()),{int(e[i]):int(h[i]) for i in range(len(h)) if h[i]},end="")
        print()

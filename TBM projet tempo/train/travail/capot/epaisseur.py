# epaisseur.py : epaisseur de la paroi du conduit entre le volume exterieur et le volume interieur (lofts), du nez au bac
import numpy as np
exec(open("essai.py",encoding="utf-8").read().split('if __name__')[0])
import pieces_alentour as PA
sc=KM.S_COL+.09
def tri(d,s0,s1):
    p=PA.gaine_conduit(d,"x",s0,s1); v=np.array(p.v); T=[]
    for f in p.f:
        if len(f)>4: continue
        for i in range(1,len(f)-1): T.append((f[0],f[i],f[i+1]))
    return v[:, :3],np.array(T)
vo,to=tri(.12,sc,52.62); vi,ti=tri(0,sc-.3,52.5)
A=vi[ti]; 
def haut(P,sens):
    # rayon vertical depuis P vers le bas (sens -1) : premiere paroi interieure
    out=np.full(len(P),np.nan)
    a,b,c=A[:,0],A[:,1],A[:,2]; X=lambda q:q[:,[0,2]]
    d=(X(b)-X(a)); e=(X(c)-X(a)); det=d[:,0]*e[:,1]-d[:,1]*e[:,0]; ok=np.abs(det)>1e-9
    for k,p in enumerate(P):
        w=p[[0,2]]-X(a); u=(w[:,0]*e[:,1]-w[:,1]*e[:,0])/np.where(ok,det,1); v=(d[:,0]*w[:,1]-d[:,1]*w[:,0])/np.where(ok,det,1); q=ok&(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)
        if q.any(): y=a[q,1]+u[q]*(b[q,1]-a[q,1])+v[q]*(c[q,1]-a[q,1]); out[k]=(p[1]-y.max()) if sens>0 else (y.min()-p[1])
    return out
B=vo[to]; n=np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0]); m=B.mean(1)
ar=np.linalg.norm(n,axis=1)/2; k=np.maximum(1,np.ceil(ar/.06).astype(int)); i=np.repeat(np.arange(len(B)),k); r=np.random.default_rng(0).random((len(i),2)); z=r.sum(1)>1; r[z]=1-r[z]; Q=B[i,0]+(B[i,1]-B[i,0])*r[:,:1]+(B[i,2]-B[i,0])*r[:,1:]; nn=n[i]/np.linalg.norm(n[i],axis=1)[:,None]
s=-3.85-Q[:,2]; 
for nom,q in (("toit",(np.abs(nn[:,1])>.5)&(Q[:,1]>-16.5)),("plancher",(np.abs(nn[:,1])>.5)&(Q[:,1]<-17))):
    P=Q[q]; sel=np.random.default_rng(1).permutation(len(P))[:14000]; P=P[sel]; h=haut(P,1 if nom=="toit" else -1); g=np.isfinite(h); P=P[g]; h=h[g]; sp=-3.85-P[:,2]; print(nom,len(P),"epaisseur verticale min %.3f"%h.min())
    for a in np.arange(9,52,1.0):
        w=(sp>=a)&(sp<a+1)
        if w.any(): j=np.where(w)[0][h[w].argmin()]; print("  s %4.1f  min %.3f en x %.2f y %.2f s %.2f"%(a,h[j],P[j,0],P[j,1],sp[j]),end="" if h[j]>.08 else "   <<<"); print()

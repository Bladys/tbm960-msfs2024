import numpy as np; Z=np.load("zone.npz")
for k in Z.files:
    if "COQUE" in k.upper() or k.startswith("COC"):
        T=Z[k]; T=T.reshape(-1,3,3); c=T.mean(1); g=(c[:,0]<-21.8)&(c[:,0]>-23.2)&(c[:,1]>11)&(c[:,1]<16)&(c[:,2]>-115.2)&(c[:,2]<-113.6)
        if g.any(): print(k,int(g.sum()),T[g].reshape(-1,3).min(0).round(2),T[g].reshape(-1,3).max(0).round(2))
z=np.load("essai.npz"); T=z["T"].astype(float); F=z["F"]
o=np.array([.40,.75,-3.2])/.0254;t=np.array([.50,.45,-2.92])/.0254;f=t-o;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f)
for sx,sy in ((.0,.45),(-.15,.35)):
    d=f+.45*(sx*r+sy*u); print("a y=17.5", (o+d*(17.5-o[1])/d[1]).round(2))

for sx,sy in ((.0,.45),(-.15,.35),(.1,.3)):
    d=f+.45*(sx*r+sy*u);e1=T[:,1]-T[:,0];e2=T[:,2]-T[:,0];h=np.cross(d,e2);A=(e1*h).sum(1);A[np.abs(A)<1e-15]=np.nan;s=o-T[:,0];a=(s*h).sum(1)/A;q=np.cross(s,e1);v=(q@d)/A;w=(e2*q).sum(1)/A;g=np.flatnonzero((a>=0)&(v>=0)&(a+v<=1)&(w>0))
    print(sx,sy,[(round(float(w[i]),1),int(F[i]),(T[i]).round(1).tolist()) for i in g[np.argsort(w[g])][:3]])

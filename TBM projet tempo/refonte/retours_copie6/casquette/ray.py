import numpy as np; z=np.load("essai.npz"); T,F,N=z["T"].astype(float)*.0254,z["F"],z["N"]
o=np.array([.40,.75,-3.2]);t=np.array([.52,.45,-2.9]);f=t-o;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f)
for sx,sy in ((.0,.45),(-.15,.35),(0.1,.35),(0.2,.0)):
    d=f+.45*(sx*r+sy*u);e1=T[:,1]-T[:,0];e2=T[:,2]-T[:,0];h=np.cross(d,e2);A=(e1*h).sum(1);A[np.abs(A)<1e-15]=np.nan;s=o-T[:,0];a=(s*h).sum(1)/A;q=np.cross(s,e1);v=(q@d)/A;w=(e2*q).sum(1)/A;g=np.flatnonzero((a>=0)&(v>=0)&(a+v<=1)&(w>0))
    print(sx,sy,[(round(float(w[i]),3),int(F[i]),int(i),round(float(np.cross(e1[i],e2[i])@d*1e6),1),(T[i]/.0254).round(2).tolist(),N[i].round(2).tolist()) for i in g[np.argsort(w[g])][:3]])

import numpy as np; z=np.load("essai.npz"); T,F=z["T"],z["F"]
# faces vues de haut, rayon vertical descendant sur le dessus gauche
for x,a in ((20,-108),(21,-109),(20,-112),(18,-109),(21,-113),(19,-106)):
    e1=T[:,1]-T[:,0];e2=T[:,2]-T[:,0];d=np.array([0,-1.,0]);o=np.array([x,40,a.__float__()]);h=np.cross(d,e2);A=(e1*h).sum(1);A[np.abs(A)<1e-12]=np.nan;s=o-T[:,0];u=(s*h).sum(1)/A;q=np.cross(s,e1);v=(q@d)/A;t=(e2*q).sum(1)/A
    g=(u>=0)&(v>=0)&(u+v<=1)&(t>0);n=np.cross(e1,e2)
    print(x,a,sorted([(round(float(40-t[i]),2),int(F[i]),"face" if n[i,1]>0 else "DOS") for i in np.flatnonzero(g)],reverse=True))

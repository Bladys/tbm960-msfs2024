import sys; sys.path[:0]=[sys.argv[1]]; sys.dont_write_bytecode=True
exec(open(sys.argv[2]+"/partie1_surface.py",encoding="utf-8").read())
import numpy as np
D=np.load(sys.argv[3]); c,t=D["c"],D["t"]
from scipy.spatial import cKDTree
q=np.arange(230,267,.08); v=np.linspace(-1,1,1201); v=np.sign(v)*np.abs(v)**1.6; Q,V=np.meshgrid(q,v,indexing="ij"); X=brut(Q,V); T=cKDTree(X.reshape(-1,3)); N=normale_brute(Q,V).reshape(-1,3)
C=c[t].mean(1); m=np.stack([(c[t[:,i]]+c[t[:,(i+1)%3]])/2 for i in range(3)],1).reshape(-1,3); d,i=T.query(m); e=np.abs(((m-X.reshape(-1,3)[i])*N[i]).sum(1)); L=np.linalg.norm(c[t]-c[t][:,[1,2,0]],axis=2).reshape(-1); qq=Q.reshape(-1)[i]; tt=V.reshape(-1)[i]
print("RES sommets",len(c),"triangles",len(t))
for a,b in ((230,236),(236,240),(240,243),(243,246),(246,249),(249,252),(252,256),(256,266)):
    s=[]
    for ta,tb in ((-1,-.5),(-.5,-.2),(-.2,-.06),(-.06,.06),(.06,.2),(.2,.5),(.5,1)):
        k=(qq>=a)&(qq<b)&(tt>=ta)&(tt<tb); s.append("%4d/%.2f/%.1f"%(k.sum()//3,e[k].max()*25.4 if k.any() else 0,np.median(L[k]) if k.any() else 0))
    print("RES q %d-%d  (triangles / ecart max mm / longueur mediane in) par tau -1 -.5 -.2 -.06 .06 .2 .5 1 :"%(a,b),"  ".join(s))

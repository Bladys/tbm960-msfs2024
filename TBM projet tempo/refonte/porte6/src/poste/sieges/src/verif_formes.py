import sys; sys.path.insert(0,'.')
import sans_blender, numpy as np; from assemblage import *; import quincaillerie as Q, masque as M
p=Q.jupe(); V=p.v; vol=0; E={}; k=np.unique(np.round(V*100).astype(int),axis=0,return_inverse=True)[1].ravel()
for f in p.f:
    q=V[list(f)]
    for i in range(1,len(f)-1): vol+=np.dot(q[0],np.cross(q[i],q[i+1]))/6
    for i in range(len(f)): e=(k[f[i]],k[f[(i+1)%len(f)]]); E[e]=E.get(e,0)+1
print("jupe faces",len(p.f),"tri",sum(len(f)-2 for f in p.f),"volume L",vol/1e6,"boite",V.min(0),V.max(0),"aretes ouvertes",sum((b,a) not in E for a,b in E))
c=M.coupelle(); v=c.v[132*3:132*4]; d=np.roll(v,-1,0)-v; a=np.degrees(np.arctan2(d[:,1],d[:,0])); a=np.abs((np.diff(np.r_[a,a[0]])+180)%360-180); print("coupelle tri",sum(len(f)-2 for f in c.f),"angle max entre segments",a.max().round(1),"boite",v.min(0),v.max(0))

import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src")
import sans_blender, numpy as np, assemblage, quincaillerie as Q
from assemblage import ilots_piece
ar,na,b=Q.dos_rigide(); tri=sum(len(f)-2 for f in ar.f); print("dos",tri,"pied",sum(len(f)-2 for f in b.f)); print("ilots",set(ilots_piece(ar)))
bad=0; am=[]
for f,n,uv in zip(ar.f,na,ar.uv):
    v=ar.v[list(f)]; c=np.cross(v[1]-v[0],v[2]-v[0]); 
    if len(f)==4: c=c+np.cross(v[2]-v[0],v[3]-v[0])
    bad+= (n@(c/np.linalg.norm(c))).min()<.5
    u=np.array(uv); A=sum(np.cross(np.r_[u[k]-u[0],0],np.r_[u[k+1]-u[0],0])[2] for k in range(1,len(f)-1)); am.append((v[:,0].mean()>0,np.sign(A),A))
print("normales mauvaises",bad); s=np.array([(x,y) for x,y,_ in am]); print("sens uv droite",set(s[s[:,0]==1][:,1]),"gauche",set(s[s[:,0]==0][:,1]), "plus petite", min(abs(a[2]) for a in am))
print("bout normale", [np.cross(b.v[f[1]]-b.v[f[0]],b.v[f[2]]-b.v[f[0]]) [1]<0 for f in b.f]); print("haut", ar.v[:,1].max(), "largeur", np.ptp(ar.v[:,0])); u=np.array([x for q in ar.uv for x in q]); print("uv",u.min(0),u.max(0))

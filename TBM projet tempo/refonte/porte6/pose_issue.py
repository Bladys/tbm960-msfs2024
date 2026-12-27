# pose finale de l'issue de secours sur les assises : equilibre (centre au plus bas, aucun point traverse)
import sys,numpy as np; sys.path[:0]=["refonte/avion/src","refonte/avion/src/fuselage"]; import gltf_np as G; from scipy.optimize import linprog
P="cockpit_d/integration/final/projet/model/TBM960_%s_LOD0.gltf"; m=G.Modele(P%"PORTES"); par=lambda i:[m.N[i]["name"]]+m.ancetres(i)[1:]
Q=[X[I] for n,(i,k),mat,X,I in m.morceaux({"ISSUE_SECOURS":4.0}) if "ISSUE" in par(i)]; Q=np.vstack(Q)
B=[X[I] for n,k,mat,X,I in G.Modele(P%"CABINE").morceaux() if n=="CABINE_MESH"]; B=np.vstack(B)
lo=Q.reshape(-1,3).min(0)-.05; hi=Q.reshape(-1,3).max(0)+.05; pas=.003; nx,nz=int((hi[0]-lo[0])/pas)+1,int((hi[2]-lo[2])/pas)+1; print("panneau",Q.reshape(-1,3).min(0).round(3),Q.reshape(-1,3).max(0).round(3))
g=((B.max(1)>lo)&(B.min(1)<hi)).all(1)&(B[...,1].min(1)<.12); B=B[g]
def champ(T,haut):
    H=np.full((nx,nz),-9. if haut else 9.)
    for t in T:
        a=(t[:,0]-lo[0])/pas; b=(t[:,2]-lo[2])/pas; i0,i1=max(0,int(np.ceil(a.min()))),min(nx-1,int(a.max())); j0,j1=max(0,int(np.ceil(b.min()))),min(nz-1,int(b.max()))
        if i0>i1 or j0>j1: continue
        d=(a[1]-a[0])*(b[2]-b[0])-(a[2]-a[0])*(b[1]-b[0])
        if abs(d)<1e-9: continue
        x,z=np.meshgrid(np.arange(i0,i1+1),np.arange(j0,j1+1),indexing="ij"); u=((x-a[0])*(b[2]-b[0])-(a[2]-a[0])*(z-b[0]))/d; v=((a[1]-a[0])*(z-b[0])-(x-a[0])*(b[1]-b[0]))/d; k=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6); y=t[0,1]+u*(t[1,1]-t[0,1])+v*(t[2,1]-t[0,1]); s=H[i0:i1+1,j0:j1+1]; s[k]=np.maximum(s[k],y[k]) if haut else np.minimum(s[k],y[k])
    return H
Hs=champ(B,True); C=np.eye(4); Q0=Q; w=np.linalg.norm(np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]),axis=1); cg=(Q.mean(1)*w[:,None]).sum(0)/w.sum()
gx,gz=np.meshgrid(lo[0]+pas*np.arange(nx),lo[2]+pas*np.arange(nz),indexing="ij")
for tour in range(8):
    Qt=Q0@C[:3,:3].T+C[:3,3]; Hp=champ(Qt,False); k=(Hp<8)&(Hs>-8); e=(Hp-Hs)[k]; c=cg@C[:3,:3].T+C[:3,3]; X_,Z_=gx[k]-c[0],gz[k]-c[2]; print("tour",tour,"ecart mini %.1f mm"%(e.min()*1e3),"cellules sous 2 mm",int((e<.002).sum()),"centre",c.round(3))
    if tour==7: break
    r=linprog([1,0,0],A_ub=-np.c_[np.ones(len(e)),X_,Z_],b_ub=e-.001,bounds=[(-.2,.2),(-.12,.12),(-.12,.12)]); dy,a,b=r.x       # y' = y + dy + a x + b z
    n=np.array([-a,1,-b]); n/=np.linalg.norm(n); v=np.cross([0,1,0],n); s=np.linalg.norm(v); K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); R=np.eye(3)+K+K@K/(1+n[1]); D=np.eye(4); D[:3,:3]=R; D[:3,3]=c+[0,dy,0]-R@c; C=D@C; print("    dy %.1f mm, inclinaisons %.2f %.2f deg"%(dy*1e3,np.degrees(a),np.degrees(b)))
q=np.nonzero(k); ii=np.argsort(e)[:400]; print("appuis",np.unique(np.c_[gx[k][ii].round(1),gz[k][ii].round(1)],axis=0).tolist()); np.save("refonte/porte6/img/c6b/issue_C.npy",C); print(C.round(5).tolist())
from scipy.spatial.transform import Rotation as Ro
v=Ro.from_matrix(C[:3,:3]).as_rotvec(); d=C[:3,:3]@cg+C[:3,3]-cg; print("REPOSE vecteur (deg)",np.degrees(v).round(3).tolist(),"deplacement (pouces)",(d/.0254).round(3).tolist(),"centre final (pouces)",(cg/.0254).round(3).tolist())

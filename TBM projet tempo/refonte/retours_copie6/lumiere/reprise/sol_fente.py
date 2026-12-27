# sol_fente.py : au sol, bord arriere du poste et bord avant de la cabine (a = -151,62), dans le modele de la copie 6
import sys, numpy as np; sys.path[:0]=["refonte/avion/src"]; import gltf_np as G, glob
for f in sorted(glob.glob("cockpit_d/integration/final/projet/model/*LOD0*.gltf")):
    d=G.Modele(f)
    for nn,(i,k),mat,X,I in d.morceaux():
        H=X/.0254; t=H[I]; c=t.mean(1); n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-20
        g=(n[:,1]>.9)&(t[...,2].min(1)<-151)&(t[...,2].max(1)>-152.3)&(np.abs(c[:,0])<12)&(c[:,1]<-8)
        if g.sum():
            v=np.unique(np.round(t[g].reshape(-1,3),4),axis=0); e=v[np.abs(v[:,2]+151.62)<.35]
            print(nn,mat["name"],int(g.sum()),"y %.3f a %.3f"%(v[:,1].min(),v[:,1].max()),"bord:",len(e),"a de %.4f a %.4f"%(e[:,2].min(),e[:,2].max()) if len(e) else "", "y %.4f %.4f"%(e[:,1].min(),e[:,1].max()) if len(e) else "", "x",np.unique(e[:,0].round(2))[:14] if len(e) else "")

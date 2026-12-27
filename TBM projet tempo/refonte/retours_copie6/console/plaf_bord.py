# ou le bord creme de la coque coupe-t-il la tole du panneau superieur : v max visible selon u
import sys,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/avion/src",T+"cockpit_d/socle"]
import gltf_np as G, repere as R
B=R.PLANS["superieur"]; d=G.Modele(T+"cockpit_d/integration/final/projet/model/TBM960_COCKPIT_LOD0.gltf")
for n,k,mat,X,I in d.morceaux():
    if n not in("COCKPIT_COQUE","COCKPIT_GRAVURES","COCKPIT_PLAFOND"): continue
    H=X/.0254; g=(H[:,1]>28.5)&(H[:,2]>-136)&(H[:,2]<-128)&(abs(H[:,0])<12.5); 
    if not g.any(): continue
    q=np.array([B.uv(p) for p in H[g]]); print(n,mat["name"],g.sum(),"u",q[:,0].min().round(1),q[:,0].max().round(1),"v",q[:,1].min().round(1),q[:,1].max().round(1),"n",q[:,2].min().round(1),q[:,2].max().round(1))
    if n=="COCKPIT_COQUE":
        for u in (-250,-150,-50,50,150,250): s=q[(abs(q[:,0]-u)<14)&(abs(q[:,2])<9)]; s=s[np.argsort(s[:,1])]; print(u,[tuple(x) for x in np.unique(s[:,1:].round(1),axis=0)][:14])
    if "GRAV" in n: print("traits hauts v:",np.unique(q[:,1].round(0))[-8:])

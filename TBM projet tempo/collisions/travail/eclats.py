import sys
sys.path[:0]=["H:/TBM 980/TBM 960/TBM projet tempo/collisions"]
import numpy as np, volumes as v
tt=ts=0; pire=0
for niveau in (0,4):
    for m in v.CONNUS:
        noms=[n["name"] for n in v.lu(m).N] if niveau==0 else [n["name"] for n in v.Modele("%s/%s_LOD4.gltf"%(v.MODELES,m)).N]
        for c in v.volumes(m,noms):
            V,F=c["V"],c["F"]; T=V[F]; a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; e=np.linalg.norm(T-np.roll(T,1,1),axis=2).max(1); h=2*a/e; pire=max(pire,e.max()); k=np.flatnonzero(h<.12); ok=v.ferme(F) and v.volume(V,F)>0
            if niveau==0: tt+=len(F); ts+=len(V)
            if len(k) or not ok: print("LOD%d"%niveau,c["nom"],"ferme",ok,len(k),"faces de hauteur < 3 mm")
            for i in k[:6]: print("     aire %.4f hauteur %.3f"%(a[i],h[i]), [x.round(2).tolist() for x in T[i]])
print("LOD0 :",ts,"sommets",tt,"triangles ; arete la plus longue %.1f po"%pire)

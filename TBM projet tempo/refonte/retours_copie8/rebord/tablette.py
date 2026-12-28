import sys; sys.path[:0]=["refonte/avion/src","refonte/porte6/src","refonte/avion/src/fuselage"]
import numpy as np, gltf_np
from scipy.spatial import cKDTree
m=gltf_np.Modele("cockpit_d/integration/final/projet/model/TBM960_TABLETTE_LOD0.gltf"); no=[(i,n.get("name","")) for i,n in enumerate(m.j["nodes"] if hasattr(m,"j") else m.g["nodes"])]; print([n for i,n in no][:60])
R={}
for t in m.morceaux():
    n=t["nom"] if isinstance(t,dict) else t[0]; V=(t["P"] if isinstance(t,dict) else t[3]); R.setdefault(str(n),[]).append(np.asarray(V,float).reshape(-1,3)/.0254)
print({k:(np.concatenate(v).min(0).round(1).tolist(),np.concatenate(v).max(0).round(1).tolist()) for k,v in R.items()})
for x in ("neuf_copie9","neuf"):
    d=np.load("refonte/retours_copie8/porte/"+x+".npz",allow_pickle=True); no=list(d["noms"].astype(str))
    for p in ("PP_GARNITURE_HAUT","PP_JOINT_GLACE","PP_PLACARD"):
        k=d["O"]==no.index(p); T=d["P"][k].astype(float); N=d["N"][k].astype(float).mean(1); b=np.random.default_rng(0).dirichlet([1,1,1],8); S=np.einsum("kj,tjc->tkc",b,T).reshape(-1,3); NS=np.repeat(N,8,0); tr=cKDTree(S)
        for q,v in R.items():
            V=np.concatenate(v); e,i=tr.query(V); s=((V-S[i])*NS[i]).sum(1)*25.4; g=e*25.4<25
            if g.any() and s[g].min()<-.5: j=np.flatnonzero(g)[np.argmin(s[g])]; print(x,p,q,"enfonce de %.1f mm"%-s[g].min(),"points",int((s[g]<-.5).sum()),"vers a %.1f y %.1f"%(V[j,2],V[j,1]))

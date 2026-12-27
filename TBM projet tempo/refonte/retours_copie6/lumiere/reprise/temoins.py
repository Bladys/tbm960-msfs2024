# temoins.py essais... : rouge median par piece (surface vue ou non), pour les ceintures et les temoins caches ; grain (ecart a la mediane locale 5x5) sur le plancher et les parois sombres
import sys, os, numpy as np; sys.path[:0]=["refonte/avion/src"]; import gltf_np as G; from PIL import Image; from scipy import ndimage as ND; Image.MAX_IMAGE_PIXELS=None
L="refonte/retours_copie6/lumiere/"; ps="cockpit_d/integration/final/projet/"; d=G.Modele(ps+"model/TBM960_COCKPIT_LOD0.gltf"); j=d.j; rg=np.random.default_rng(2); Q={}
for nn,(i,k),mat,X,I in d.morceaux():
    if not mat["name"].startswith("CKP_") or "occlusionTexture" not in mat and "metallicRoughnessTexture" not in mat.get("pbrMetallicRoughness",{}): continue
    a=j["accessors"][j["meshes"][d.N[i]["mesh"]]["primitives"][k]["attributes"].get("TEXCOORD_0",0)]; v=j["bufferViews"][a["bufferView"]]; o=v.get("byteOffset",0)+a.get("byteOffset",0); ct={5126:np.float32,5123:np.float16}.get(a["componentType"])
    if ct is None: continue
    s=v.get("byteStride",0) or np.dtype(ct).itemsize*2; uv=np.stack([np.frombuffer(d.b,ct,2,o+e*s) for e in range(a["count"])]).astype(float); t=X[I]; ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)
    if ar.sum()<=0: continue
    z=rg.choice(len(I),4000,p=ar/ar.sum()); b=rg.dirichlet((1,1,1),4000); m=mat["name"].split("__")[0]+"_COMP.png"; Q.setdefault((nn,m),[]).append((uv[I[z]]*b[...,None]).sum(1))
for e in sys.argv[1:]:
    T={}; r={}
    for (n,m),u in Q.items():
        if m not in T: f=L+"essai/%s/%s"%(e,m); f=f if os.path.exists(f) else ps+"texture/"+m; T[m]=np.asarray(Image.open(f).convert("RGB"))[...,0] if os.path.exists(f) else None
        if T[m] is None: continue
        u=np.concatenate(u); h,w=T[m].shape; r[n]=T[m][(u[:,1]%1*h).astype(int)%h,(u[:,0]%1*w).astype(int)%w]/255.
    print("==",e," ".join("%s %.2f/%.2f"%(n[:18],np.median(v),np.quantile(v,.1)) for n,v in sorted(r.items()) if n.startswith(("SIE_013","SIE_005","SIE_006","SIE_002","CON_001","CON_002","CON_005","SOL_00","DRO_012","PAL","COCKPIT_"))))

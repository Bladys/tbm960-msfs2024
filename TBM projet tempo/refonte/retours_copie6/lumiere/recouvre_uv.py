# recouvre_uv.py <n> <noeud ou *>... : parts de la mise a plat d'une piece ou deux de ses faces, eloignees dans l'espace ou opposees, lisent le meme pixel
import sys, numpy as np; sys.path[:0]=["refonte/avion/src"]; import gltf_np as G
ps="cockpit_d/integration/final/projet/"; n=int(sys.argv[1]); d=G.Modele(ps+"model/TBM960_COCKPIT_LOD0.gltf"); j=d.j; R=[]
for nn,(i,k),mat,X,I in d.morceaux():
    if not nn.startswith(tuple(sys.argv[2:])) or not mat["name"].startswith("CKP_"): continue
    at=j["meshes"][d.N[i]["mesh"]]["primitives"][k]["attributes"]
    if "TEXCOORD_0" not in at: continue
    a=j["accessors"][at["TEXCOORD_0"]]; v=j["bufferViews"][a["bufferView"]]; o=v.get("byteOffset",0)+a.get("byteOffset",0); ct={5126:np.float32,5123:np.float16}[a["componentType"]]; s=v.get("byteStride",0) or np.dtype(ct).itemsize*2
    uv=np.stack([np.frombuffer(d.b,ct,2,o+e*s) for e in range(a["count"])]).astype(float); T=X[I]; N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(N,axis=1); N/=ar[:,None]+1e-20; rg=np.random.default_rng(1); q=rg.choice(len(I),200000,p=ar/ar.sum()); b=rg.dirichlet((1,1,1),200000); u=(uv[I[q]]*b[...,None]).sum(1); P=(T[q]*b[...,None]).sum(1); c=np.floor(u%1*n).astype(np.int64); c=c[:,1]*n+c[:,0]; w=np.argsort(c,kind="stable"); c1=c[w]; g=np.r_[False,c1[1:]==c1[:-1]]; x,y=w[1:][g[1:]],w[:-1][g[1:]]; dn=(N[q[x]]*N[q[y]]).sum(1); dp=np.linalg.norm(P[x]-P[y],axis=1); print("%-22s %-20s paires %6d : opposees %.0f %%, eloignees de plus de 8 mm %.0f %% ; aire %.0f cm2 ; triangles %d"%(nn,mat["name"],len(x),100*(dn<-.3).mean(),100*(dp>.008).mean(),ar.sum()*5e3,len(I)))

import sys,glob,os,re,collections; sys.path[:0]=["outils","../socle"]; import numpy as np, gltf_ecrit
R="H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/"
S=collections.defaultdict(list)
for f in glob.glob(R+"*/model/*_LOD0.gltf"):
    if "Poste/" in f.replace("\\","/"): continue
    d=gltf_ecrit.Doc(f); j=d.j
    for n in j["nodes"]:
        if "mesh" not in n: continue
        for p in j["meshes"][n["mesh"]]["primitives"]:
            m=j["materials"][p["material"]]; b=m.get("pbrMetallicRoughness",{}); t=b.get("baseColorTexture",{}).get("index")
            if t is None or "TEXCOORD_0" not in p["attributes"]: continue
            s=j["textures"][t]; s=s.get("source",None) if "source" in s else next(iter(s["extensions"].values()))["source"]; u=os.path.basename(j["images"][s]["uri"])
            X=np.asarray(d.D[p["attributes"]["POSITION"]],float); T=np.asarray(d.D[p["indices"]]).reshape(-1,3).astype(int); U=d.D[p["attributes"]["TEXCOORD_0"]]; U=U.view(np.float16) if U.dtype==np.uint16 else U; U=np.asarray(U,float).reshape(-1,2)
            A=np.linalg.norm(np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]),axis=1)/2; a,c=U[T[:,1]]-U[T[:,0]],U[T[:,2]]-U[T[:,0]]; B=np.abs(a[:,0]*c[:,1]-a[:,1]*c[:,0])/2; g=(A>1e-9)&(B>1e-12); S[u].append((A[g],B[g]))
for u,L in sorted(S.items()):
    A=np.concatenate([x[0] for x in L]); B=np.concatenate([x[1] for x in L]); q=1000*np.sqrt(A/B)/4096; o=np.argsort(q); c=np.cumsum(A[o]); m=q[o][np.searchsorted(c,c[-1]*np.array([.1,.5,.9]))]
    print("%-32s texel a 4096 : %.2f / %.2f / %.2f mm (10, 50, 90 %% de la surface) ; 2048 suffit au-dela de %.2f m (ecran 1440 lignes, champ 60 deg)"%(u,*m,m[1]*1e-3*1440/(2*np.tan(np.radians(30)))))

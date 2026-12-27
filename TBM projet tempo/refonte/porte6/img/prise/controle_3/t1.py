exec(open("gl.py").read()); import sys
d=Doc("TBM960_TABLETTE_LOD0.gltf")
print(sorted({(d.j["nodes"][k[0]].get("name"),k[1],v[0]) for k,v in d.an.items()}))
for p in (0,1.0):
    A=np.concatenate([t for n,m,t in d.mailles(p)]).reshape(-1,3); print("pos",p,A.min(0).round(1),A.max(0).round(1))

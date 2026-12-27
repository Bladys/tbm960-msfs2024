exec(open("gl.py").read())
d=Doc("TBM960_TABLETTE_LOD0.gltf")
for p in (0,.5,1.0):
    nn={}
    for n,m,t in d.mailles(p): nn.setdefault(n,[]).append(t)
    for n,l in nn.items():
        A=np.concatenate(l).reshape(-1,3); print(p,n,len(A)//3,A.min(0).round(1),A.max(0).round(1))

"""python aiguilles.py <npz> : triangles de Q dont la face s'oppose a ses normales de coin ou a toutes ses voisines (replis), et aretes a plus de deux faces"""
import numpy as np, sys; from collections import defaultdict
Z=np.load(sys.argv[1]); P,N,K=Z["P"].astype(float),Z["N"].astype(float),Z["K"]; no=[str(x) for x in Z["noms"]]
for k,nm in enumerate(no):
    if not nm.startswith("QUEUE"): continue
    p=P[K==k]
    if not len(p): continue
    f=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); a=np.linalg.norm(f,axis=1); f/=a[:,None]+1e-20; e=np.linalg.norm(p-np.roll(p,1,1),axis=2).max(1); h=a/(e+1e-9); _,v=np.unique(np.round(p.reshape(-1,3),3),axis=0,return_inverse=True); v=v.reshape(-1,3); E=defaultdict(list)
    for i,t in enumerate(v):
        for x,y in ((0,1),(1,2),(2,0)): E[tuple(sorted((t[x],t[y])))].append(i)
    V=defaultdict(list); [V[i].append(j) for l in E.values() if len(l)==2 for i,j in (l,l[::-1])]
    r=[i for i in range(len(p)) if h[i]<.12 and e[i]>.4 and len(V[i])>1 and max(float(f[i]@f[j]) for j in V[i])<.6]; n=sum(len(l)>2 for l in E.values())
    if r or n: print(nm,"replis",len(r),"aretes a plus de deux faces",n,[(np.round(p[i].mean(0),1).tolist(),round(float(h[i]),3)) for i in r[:4]])

import numpy as np, sys; from collections import Counter, defaultdict
f=sys.argv[1]; z=np.load(f); T=z["T"].astype(float); F=z["F"]; T=T[F==0] if len(sys.argv)<3 else T
k=np.round(T.reshape(-1,3)*400).astype(int); u,i=np.unique(k,axis=0,return_inverse=True); i=i.reshape(-1,3); i=i[(i[:,0]!=i[:,1])&(i[:,1]!=i[:,2])&(i[:,0]!=i[:,2])]
e=np.concatenate([i[:,[0,1]],i[:,[1,2]],i[:,[2,0]]]); s=Counter(map(tuple,np.sort(e,1))); d=Counter(map(tuple,e)); lib=[a for a,c in s.items() if c==1]; print(f,"aretes libres",len(lib),"non manifold",sum(c>2 for c in s.values()),"arete parcourue deux fois dans le meme sens",sum(c>1 for c in d.values()))
g=defaultdict(list); [ (g[a].append(b),g[b].append(a)) for a,b in lib]; vu=set()
P=np.zeros((len(u),3)); P[i.ravel()]=0; P=u/400
for a in g:
    if a in vu: continue
    q=[a]; c=[]
    while q:
        x=q.pop()
        if x in vu: continue
        vu.add(x); c.append(x); q+=g[x]
    p=P[c]; print("  boucle",len(c),"etendue mm",(np.ptp(p,axis=0)*25.4).round(1),"centre m",(p.mean(0)*.0254).round(3))

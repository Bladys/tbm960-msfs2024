import pickle,numpy as np,collections
D="refonte/porte6/src/travail_prise/v5/c2/"
A=pickle.load(open(D+"neuf.pkl","rb"))["PP_GARNITURE_HAUT"]
v,t,n=A["v"],A["t"],A["n"]; tl=A["tl"]
def comps(t,nv):
    p=np.arange(nv)
    def f(i):
        while p[i]!=i: p[i]=p[p[i]]; i=p[i]
        return i
    for a,b,c in t:
        ra,rb,rc=f(a),f(b),f(c); p[rb]=ra; p[f(rc)]=ra
    return np.array([f(int(x[0])) for x in t])
def weld(v,tol):
    key=np.round(v/tol).astype(np.int64)
    d={}; m=np.zeros(len(v),int)
    for i,k in enumerate(map(tuple,key)):
        # voisins
        j=None
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                for dz in (-1,0,1):
                    q=(k[0]+dx,k[1]+dy,k[2]+dz)
                    if q in d:
                        for r in d[q]:
                            if np.linalg.norm(v[r]-v[i])<=tol: j=r; break
                    if j is not None: break
                if j is not None: break
            if j is not None: break
        if j is None: d.setdefault(k,[]).append(i); j=i
        m[i]=j
    return m
C=comps(t,len(v)); ids,cn=np.unique(C,return_counts=True)
print("composantes (non soudees):",len(ids))
for i,c in sorted(zip(ids,cn),key=lambda x:-x[1])[:12]:
    s=C==i; P=v[t[s]].reshape(-1,3); print(" comp",i,c,"tri, bbox mm",((P.max(0)-P.min(0))*1000).round(0),"centre",P.mean(0).round(3))
W=weld(v,2e-5); tw=W[t]
area=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1)/2
print("triangles",len(t),"nuls (<0.001 mm2)",(area<1e-9).sum())
E=collections.defaultdict(list)
for f,(a,b,c) in enumerate(tw):
    if len({a,b,c})<3: continue
    for x,y in ((a,b),(b,c),(c,a)): E[(min(x,y),max(x,y))].append((f,1 if x<y else -1))
bd=[e for e,l in E.items() if len(l)==1]; nm=[e for e,l in E.items() if len(l)>2]; inc=[e for e,l in E.items() if len(l)==2 and l[0][1]==l[1][1]]
print("aretes",len(E),"ouvertes",len(bd),"non-manifold",len(nm),"sens incoherent",len(inc))
fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); fn/=np.maximum(np.linalg.norm(fn,axis=1),1e-15)[:,None]
sn=n[tl].mean(1); sn/=np.linalg.norm(sn,axis=1)[:,None]
dot=(fn*sn).sum(1); print("faces dont la normale geom s'oppose aux normales (dot<0):",((dot<0)&(area>1e-9)).sum(), " dot<0.5:",((dot<.5)&(area>1e-9)).sum())
pickle.dump(dict(W=W,C=C,bd=bd,fn=fn,area=area,dot=dot,E=dict(E)),open(D+"topo.pkl","wb"))
# boucles ouvertes
adj=collections.defaultdict(list)
for a,b in bd: adj[a].append(b); adj[b].append(a)
seen=set(); loops=[]
for s in adj:
    if s in seen: continue
    st=[s]; seen.add(s); L=[]
    while st:
        x=st.pop(); L.append(x)
        for y in adj[x]:
            if y not in seen: seen.add(y); st.append(y)
    P=v[L]; loops.append((len(L),((P.max(0)-P.min(0))*1000).round(0),P.mean(0).round(3)))
for l in sorted(loops,key=lambda x:-x[0])[:25]: print(" bord ouvert",l)
print("nb boucles",len(loops))

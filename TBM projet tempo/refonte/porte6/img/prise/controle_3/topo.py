import pickle,sys,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from collections import defaultdict
R=pickle.load(open("porte.pkl","rb")); o=R["PP_GARNITURE_HAUT"]; V,T,TN,m=o["v"],o["tv"],o["tn"],o["m"]
def weld(V,mm):
    t=cKDTree(V*25.4); pr=t.query_pairs(mm,output_type="ndarray"); n=len(V)
    g=coo_matrix((np.ones(len(pr)),(pr[:,0],pr[:,1])),(n,n)); _,lab=connected_components(g,directed=False); return lab
for mm in (.002,.02,.1):
    lab=weld(V,mm); W=lab[T]; deg=(W[:,0]==W[:,1])|(W[:,1]==W[:,2])|(W[:,0]==W[:,2])
    P=V[T]*25.4; ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2
    E=defaultdict(list)
    for i,t in enumerate(W):
        if deg[i]: continue
        for a,b in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0])): E[(min(a,b),max(a,b))].append((i,a<b))
    bnd=[k for k,v in E.items() if len(v)==1]; nm=[k for k,v in E.items() if len(v)>2]; inc=[k for k,v in E.items() if len(v)==2 and v[0][1]==v[1][1]]
    print("weld %.3f: tris %d deg %d aire<1e-3mm2 %d | aretes bord %d non-manifold %d orientation incoherente %d"%(mm,len(T),deg.sum(),(ar<1e-3).sum(),len(bnd),len(nm),len(inc)))
    # boucles de bord
    pos={}
    for i,l in enumerate(lab): pos.setdefault(l,V[i])
    adj=defaultdict(list)
    for a,b in bnd: adj[a].append(b); adj[b].append(a)
    seen=set(); loops=[]
    for s in adj:
        if s in seen: continue
        st=[s]; c=[]; seen.add(s)
        while st:
            x=st.pop(); c.append(x)
            for y in adj[x]:
                if y not in seen: seen.add(y); st.append(y)
        Q=np.array([pos[i] for i in c]); L=sum(np.linalg.norm(pos[a]-pos[b]) for a,b in bnd if a in set(c))*25.4
        loops.append((len(c),round(L),Q.min(0).round(2).tolist(),Q.max(0).round(2).tolist()))
    for l in sorted(loops,key=lambda x:-x[1]): print("   bord",l)
# faces contre normales
P=V[T]; g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); gl=np.linalg.norm(g,axis=1); g=g/(gl[:,None]+1e-15)
d=(TN*g[:,None,:]).sum(2); bad=(d.mean(1)<0)&(gl*25.4**2>2e-3); print("faces opposees a leurs normales",bad.sum(), "| normale de sommet a plus de 60 deg de la face", ((d.min(1)<.5)&(gl*25.4**2>.05)).sum())
ix=np.flatnonzero((d.min(1)<.5)&(gl*25.4**2>.05))
if len(ix): print("   lieux",P[ix].mean(1)[:8].round(2).tolist(), np.degrees(np.arccos(np.clip(d[ix].min(1),-1,1))).round()[:8])

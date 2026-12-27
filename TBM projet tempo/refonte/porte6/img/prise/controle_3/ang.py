exec(open("com.py").read())
from collections import defaultdict
vit=K.C("vitre_porte"); c,ea,eb,n=np.load("axes.npy")
if ea[1]<0: ea=-ea
lc=vit.proche(K.vers_carte(c[None])[0])[0][0]
reg=np.full(len(T),"panneau",dtype=object); reg[ie]="ebrasement+bossage"; reg[ic]="creux"
t=cKDTree(V*MM); pr=t.query_pairs(.003,output_type="ndarray"); g=coo_matrix((np.ones(len(pr)),(pr[:,0],pr[:,1])),(len(V),len(V))); _,lab=connected_components(g,directed=False)
P=V[T]; fn=unit(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])); ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)*MM**2/2
NV=defaultdict(list)
for i,tt in enumerate(T):
    for k in range(3): NV[lab[tt[k]]].append((TN[i,k],reg[i],tt[k]))
acc=defaultdict(list)
for key,l in NV.items():
    N=np.array([x[0] for x in l]); a=np.degrees(np.arccos(np.clip(N@N.T,-1,1))).max()
    if a>8:
        regs=tuple(sorted(set(x[1] for x in l))); acc[regs].append((a,V[l[0][2]]))
print("sommets ou la normale saute de plus de 8 deg (arete ombree vive)")
for r,l in acc.items():
    A=np.array([x[0] for x in l]); Q=np.array([x[1] for x in l]); q,e=K.vers_carte(Q); lv,_=vit.proche(q)
    near=np.abs(lv-lc)<150
    print("  ",r,len(l),"max %.0f"%A.max(),"| dans la zone de la prise (+-150 mm):",near.sum(), ("x de %+.0f a %+.0f, max %.0f"%((lv-lc)[near].min(),(lv-lc)[near].max(),A[near].max())) if near.any() else "")
E=defaultdict(list)
for i,tt in enumerate(lab[T]):
    if ar[i]<.02: continue
    for a,b in ((tt[0],tt[1]),(tt[1],tt[2]),(tt[2],tt[0])): E[(min(a,b),max(a,b))].append(i)
pos={}
for i,l in enumerate(lab): pos.setdefault(l,V[i])
D=defaultdict(list)
for k,v in E.items():
    if len(v)!=2: continue
    a=np.degrees(np.arccos(np.clip(fn[v[0]]@fn[v[1]],-1,1))); m=(pos[k[0]]+pos[k[1]])/2
    D[tuple(sorted({reg[v[0]],reg[v[1]]}))].append((a,m,np.linalg.norm(pos[k[0]]-pos[k[1]])*MM))
print("angle entre deux faces voisines")
for r,l in D.items():
    A=np.array([x[0] for x in l]); Q=np.array([x[1] for x in l]); q,e=K.vers_carte(Q); lv,_=vit.proche(q); near=np.abs(lv-lc)<150; Ln=np.array([x[2] for x in l])
    if not near.any(): continue
    B=A[near]; print("  ",r,"n",near.sum(),"mediane %.1f  p99 %.1f  max %.1f ; > 8 deg sur arete > 2 mm : %d ; > 12 : %d"%(np.median(B),np.percentile(B,99),B.max(),((B>8)&(Ln[near]>2)).sum(),(B>12).sum()))
    ix=np.flatnonzero(near&(A>12))
    if len(ix): print("      > 12 deg : x de %+.0f a %+.0f ; e(S) %.0f a %.0f ; plus longue arete %.1f mm"%((lv-lc)[ix].min(),(lv-lc)[ix].max(),e[ix].min(),e[ix].max(),Ln[ix].max()))
l=D[("ebrasement+bossage",)]
A=np.array([x[0] for x in l]); Q=np.array([x[1] for x in l]); q,e=K.vers_carte(Q); lv,dist=vit.proche(q); Ln=np.array([x[2] for x in l])
s=(A>14.5)&(np.abs(lv-lc)<150)&(Ln>1.0)
print("bossage > 14.5 deg, aretes > 1 mm :",s.sum())
for i in np.flatnonzero(s)[np.argsort(-A[s])][:16]: print("    %.1f deg  x %+.0f  e(S) %.0f  dist courbe %.0f  arete %.1f mm"%(A[i],lv[i]-lc,e[i],dist[i],Ln[i]))

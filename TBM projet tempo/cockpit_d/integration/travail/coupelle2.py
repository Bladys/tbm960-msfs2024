import sys; sys.path.insert(0,"travail"); from coupelle import *; import collections
Z=np.array([0,0,1.10]); o=np.array([-.10,.55,-4.50])+Z; c=np.array([-.481,.69,-4.932])+Z; M=[]
for g in sorted(glob.glob(O+"*/model/*LOD0.gltf")):
    for n,k,Q in tris(g):
        if any(s in k for s in("COLLISION","OCCULTEUR","PRISE")) or n.startswith("SIE_023_01_MASQUE"): continue
        q=Q[(np.abs(Q.mean(1)-c)<.6).all(1)]
        if len(q): M.append((os.path.basename(g)[7:-10],n,k,q))
w=c-o; w/=np.linalg.norm(w); r=np.cross(w,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,w); H=collections.defaultdict(list)
for y in np.arange(.2,-.26,-.02):
    s=""
    for x in np.arange(-.26,.27,.02):
        d=w+x*r+y*u; L=[(t,)+m[:3] for m in M for t in [tir(o,d,m[3])] if t]; 
        if not L: s+=" "; continue
        t,a,n,k=min(L); H[a,n,k].append(o+t*d); s+={"FUSELAGE":"F"}.get(a,"c") if a!="COCKPIT" else ("s" if "SIEGES" in k else ".")
    print(s)
for k,v in sorted(H.items(),key=lambda e:-len(e[1])): v=np.array(v); print(k,len(v),v.min(0).round(3),v.max(0).round(3))

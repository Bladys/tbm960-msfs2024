# coques qui ne touchent rien : flotte.py -- <blend> [module=soute] [seuil=.012] ; groupe les coques fermees qui se croisent ou s'approchent a moins de <seuil> in et liste les groupes detaches
import bpy, sys, numpy as np
from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index("--")+1:]; Q=dict(x.split("=",1) for x in a[1:] if "=" in x); MOD=Q.get("module","soute"); SEUIL=float(Q.get("seuil",.012)); bpy.ops.wm.open_mainfile(filepath=a[0]); IN=.0254
S=[]                                                  # (objet, mien, sommets, faces, lo, hi)
for o in bpy.data.objects:
    if o.type!="MESH": continue
    me=o.data; M=np.array(o.matrix_world); co=np.array([v.co for v in me.vertices]); co=(co@M[:3,:3].T+M[:3,3])/IN; co=np.stack([co[:,0],co[:,2],-co[:,1]],1); n=len(co); par=list(range(n))
    def tr(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for e in me.edges:
        i,j=tr(e.vertices[0]),tr(e.vertices[1])
        if i!=j: par[i]=j
    G={}
    for f in me.polygons: G.setdefault(tr(f.vertices[0]),[]).append(tuple(f.vertices))
    mien=o.get("module","")==MOD
    if not mien: G={0:[f for L in G.values() for f in L]}                    # voisins : un seul bloc par objet
    for L in G.values():
        idx=sorted({i for f in L for i in f}); ix={i:k for k,i in enumerate(idx)}; V=co[idx]; S.append((o.name,mien,V,[tuple(ix[i] for i in f) for f in L],V.min(0),V.max(0)))
print("coques",len(S),"dont miennes",sum(s[1] for s in S)); T=[None]*len(S)
def arbre(i):
    if T[i] is None: T[i]=BVHTree.FromPolygons([tuple(v) for v in S[i][2]],S[i][3])
    return T[i]
par=list(range(len(S)))
def tr(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
def dist(i,j):
    d=9.
    for p,q in ((i,j),(j,i)):
        V=S[p][2]
        lo,hi=S[q][4]-.3,S[q][5]+.3; V=V[np.all((V>lo)&(V<hi),axis=1)]
        if len(V)>1500: V=V[::len(V)//1500+1]
        for v in V:
            r=arbre(q).find_nearest(tuple(v),d)
            if r[3] is not None: d=min(d,r[3])
    return d
near={}
for i in range(len(S)):
    for j in range(i+1,len(S)):
        if not (S[i][1] or S[j][1]) : continue
        if np.any(S[i][4]>S[j][5]+.25) or np.any(S[j][4]>S[i][5]+.25): continue
        if tr(i)==tr(j): continue
        d=0. if arbre(i).overlap(arbre(j)) else dist(i,j)
        if d>0:                                        # l'une peut etre entierement noyee dans l'autre
            for p,q in ((i,j),(j,i)):
                if np.all(S[p][4]>=S[q][4]-1e-3) and np.all(S[p][5]<=S[q][5]+1e-3):
                    c=S[p][2][0]; r=arbre(q).find_nearest(tuple(c))
                    if r[0] is not None and (np.array(r[0])-c)@np.array(r[1])>0 and len(S[q][3])>5: d=0.
        for k in (i,j): near.setdefault(k,[]).append((round(d,3),S[j if k==i else i][0]))
        if d<=SEUIL: par[tr(i)]=tr(j)
G={}
for i in range(len(S)): G.setdefault(tr(i),[]).append(i)
L=sorted(G.values(),key=lambda g:-sum(len(S[i][3]) for i in g))
for g in L:
    m=[i for i in g if S[i][1]]
    if not m: continue
    noms={}
    for i in g: noms[S[i][0]]=noms.get(S[i][0],0)+1
    lo=np.min([S[i][4] for i in m],0); hi=np.max([S[i][5] for i in m],0); v=sorted([x for i in m for x in near.get(i,[]) if x[0]>SEUIL])[:3]
    print("GROUPE %4d coques  x %.2f..%.2f y %.2f..%.2f a %.2f..%.2f  %s   plus proche hors groupe %s"%(len(g),lo[0],hi[0],lo[1],hi[1],lo[2],hi[2],dict(list(noms.items())[:12]),v))

from gl import *
from collections import defaultdict
FERME={k:0.0 for k in('PORTE_CABINE','PORTE_PILOTE','TRAPPE_GPU','ISSUE_SECOURS','TRAPPE_OXYGENE','PORTE_COFFRE','CAPOT_PORTE_G','CAPOT_PORTE_D')};FERME.update(TRAIN_AVANT=0.84,TRAIN_AVANT_DIRECTION=0.0)
# 1. triangles identiques (centre et aire arrondis a 0,1 mm) entre noeuds, tous modeles LOD0
T=defaultdict(list);noms=[];aires=[]
for m in LODS:
    if m=='HELICE': continue
    for p in G(m,0).prims(FERME):
        P,I=p['P'],p['I'];c=P[I].mean(1);n=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);a=np.linalg.norm(n,axis=1)/2
        k=len(noms);noms.append((m,p['noeud'],p['mat']));aires.append(a.sum())
        q=np.round(np.c_[c*10000,a*1e7]).astype(np.int64);ng=n/np.maximum(2*a[:,None],1e-15)
        for x,ar,z in zip(map(tuple,q),a,ng): T[x].append((k,ar,z[1]))
pa=defaultdict(lambda:[0,0.0,0.0]);intra=defaultdict(int)
for x,L in T.items():
    if len(L)<2: continue
    for i in range(len(L)):
        for j in range(i+1,len(L)):
            key=(L[i][0],L[j][0])
            pa[key][0]+=1;pa[key][1]+=L[i][1];pa[key][2]+= (1 if L[i][2]*L[j][2]>=0 else 0)
for (i,j),v in sorted(pa.items(),key=lambda t:-t[1][1])[:40]:
    print('%6d tri %.4f m2 meme sens %d%% : %s / %s'%(v[0],v[1],100*v[2]/v[0],'.'.join(map(str,noms[i])),'.'.join(map(str,noms[j]))))

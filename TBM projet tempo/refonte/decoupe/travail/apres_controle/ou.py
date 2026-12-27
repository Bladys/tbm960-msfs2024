import sys, numpy as np
sys.path[:0]=["H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe","H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/controle"]
from yeux import *
z=np.load(sys.argv[1]); r=Scene(modele(REF)); vu=z["vu"]; i=np.nonzero(vu>0)[0]; a=np.linalg.norm(r.N,axis=1)/2*1e4; c=r.X.mean(1)
H=collections.Counter(); K=collections.Counter()
for t in i:
    k=(str(r.node[t])[:14],)+tuple((np.floor(c[t]/[.4,.4,.8])*[.4,.4,.8]).round(1).tolist()); H[k]+=1; K[k]+=a[t]
print(len(i),"faces"); print(collections.Counter(r.node[i]).most_common(12)); print(collections.Counter(r.mat[i]).most_common(12))
for k,n in K.most_common(45): print(k,H[k],"%.0f cm2"%n)

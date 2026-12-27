import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_porte/corr/neuf"); from com import *; sys.path.insert(0,C+"neuf"); import pieces6_porte as M
X=np.unique(npz("voisins")["COQ_CASQUETTE"][0].reshape(-1,3).round(4),axis=0); Y=M.forme_casquette(X); d=np.linalg.norm(Y-X,axis=1)*25.4; k=d>.02; print(k.sum(),"points deplaces, max",d.max().round(1)); 
for y in range(11,21): g=(X[:,1]>=y)&(X[:,1]<y+1)&k; print(y,g.sum(),d[g].max().round(1) if g.any() else "", X[g].min(0).round(1) if g.any() else "", X[g].max(0).round(1) if g.any() else "")

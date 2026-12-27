import pickle,sys,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
R=pickle.load(open("porte.pkl","rb")); o=R["PP_GARNITURE_HAUT"]; V,T,m=o["v"],o["tv"],o["m"]
def comps(V,T,weld=None):
    if weld:
        t=cKDTree(V*25.4); pr=t.query_pairs(weld,output_type="ndarray"); n=len(V)
        g=coo_matrix((np.ones(len(pr)),(pr[:,0],pr[:,1])),(n,n)); _,lab=connected_components(g,directed=False); T=lab[T]
    E=np.r_[T[:,[0,1]],T[:,[1,2]]]; n=T.max()+1
    g=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)); _,lab=connected_components(g,directed=False)
    return lab[T[:,0]]
for weld in (None,.02):
    lab=comps(V,T,weld)
    print("weld",weld)
    for k in np.unique(lab):
        s=lab==k
        if s.sum()<30: continue
        P=V[T[s]].reshape(-1,3); print(" comp",k,s.sum(),set(m[s]),P.min(0).round(2),P.max(0).round(2))

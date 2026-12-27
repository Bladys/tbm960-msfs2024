import pickle,sys,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
T_="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T_+"refonte/porte6/src"); sys.dont_write_bytecode=True
import peau as K
MM=25.4
R=pickle.load(open("porte.pkl","rb")); G=R["PP_GARNITURE_HAUT"]; V,T,TN=G["v"],G["tv"],G["tn"]
def lab_tri(V,T):
    E=np.r_[T[:,[0,1]],T[:,[1,2]]]; n=len(V); g=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)); _,l=connected_components(g,directed=False); return l[T[:,0]]
L=lab_tri(V,T)
def trouve(a0,a1):  # composante par sa boite
    for k in np.unique(L):
        P=V[T[L==k]].reshape(-1,3)
        if np.allclose(P.min(0),a0,atol=.03) and np.allclose(P.max(0),a1,atol=.03): return np.flatnonzero(L==k)
    raise SystemExit("composante introuvable")
ic=np.r_[trouve([22.0,19.01,-129.04],[23.22,21.62,-125.66]),trouve([22.0,19.58,-128.5],[22.56,21.55,-125.73])]
ie=trouve([19.48,9.26,-144.17],[25.46,25.96,-116.73])
def unit(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-15)
vc=np.unique(T[ic]); ve=np.unique(T[ie]); d,_=cKDTree(V[ve]).query(V[vc]); rim=vc[d*MM<.003]

import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from g import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
g=G(SRC+"TBM960_Fuselage/model/TBM960_FUSELAGE_LOD0.gltf")
for nom in("QUEUE_FEU_DIODES","CABINE_PLAFONNIERS","SOUTE_ECLAIRAGE","PP_PHARE_DIODES"):
    n=g.g['nodes'][g.nom[nom]]; p=g.g['meshes'][n['mesh']]['primitives'][0]
    P=g.acc(p['attributes']['POSITION']); I=g.acc(p['indices']).reshape(-1,3).astype(int)
    _,u=np.unique(P.round(5),axis=0,return_inverse=True); u=u.ravel(); J=u[I]
    N=u.max()+1; e=np.r_[J[:,[0,1]],J[:,[1,2]]]; k,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(N,N)),directed=False)
    M=g.monde(g.nom[nom]); Q=(np.c_[P,np.ones(len(P))]@M.T)[:,:3]/IN
    print(nom,"morceaux",k,"triangles",len(I))
    for c in range(min(k,12)):
        s=l[u]==c; print("   ",Q[s].mean(0).round(2),(Q[s].max(0)-Q[s].min(0)).round(2))

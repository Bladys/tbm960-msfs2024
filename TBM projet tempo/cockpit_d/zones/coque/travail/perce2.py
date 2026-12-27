import sys; from perce import *
import haut, porte
from haut import *; from porte import B_PP
z=np.load("ext_mesh.npz")
def place(P):
    """(U, e, d) : place le long du contour de la porte, ecart signe au contour (positif dehors), profondeur sous la peau"""
    q=sad(P); u=np.linspace(0,7,2801)[:-1]; b=B_PP(u,0); w=(B_PP(u,.1)-b)/.1; o=[]
    for s,a,d in q:
        r=np.array([s,a])-b; k=(r**2).sum(1).argmin(); o.append((u[k], r[k]@w[k] if True else 0, d))
    return np.array(o)
if __name__=="__main__":
    print("coins PP (a,y):", PP)
    for n in ("PP_CADRE","PP_GACHES","PP_FERRURES_CADRE","PP_FERRURES_PORTE","PP_PENE_AV","PP_PENE_HAUT","PP_PENE_AR","PP_PENE_BAS","PP_JOINT_TUBE","PP_CADRE_JOINT"):
        V=z[n+"|v"]; F=z[n+"|t"]
        # composantes
        import scipy.sparse as sp, scipy.sparse.csgraph as cg
        k=np.round(V*500).astype(int); _,r=np.unique(k,axis=0,return_inverse=True); r=r.ravel(); E=np.concatenate([F[:,[0,1]],F[:,[1,2]]]); m=r.max()+1; g=sp.coo_matrix((np.ones(len(E)),(r[E[:,0]],r[E[:,1]])),shape=(m,m)); nc,lab=cg.connected_components(g,directed=False); lab=lab[r]
        X=place(V[::max(1,len(V)//1500)]); L=lab[::max(1,len(V)//1500)]
        print("==",n,"composantes",nc,"| U %.2f..%.2f e %.2f..%.2f d %.2f..%.2f"%(X[:,0].min(),X[:,0].max(),X[:,1].min(),X[:,1].max(),X[:,2].min(),X[:,2].max()))
        if n in("PP_CADRE","PP_JOINT_TUBE","PP_CADRE_JOINT"):
            for u0 in range(7): 
                g=(X[:,0]>=u0)&(X[:,0]<u0+1)
                if g.any(): print("   arc",u0,"e %.2f..%.2f  d min %.2f"%(X[g,1].min(),X[g,1].max(),X[g,2].min()), "d min pour e<0.05: %.2f"%(X[g&(X[:,1]<.05),2].min() if (g&(X[:,1]<.05)).any() else 9), "e>0.4 : %.2f"%(X[g&(X[:,1]>.4),2].min() if (g&(X[:,1]>.4)).any() else 9))
            continue
        for c in range(nc):
            g=L==c
            if g.sum()<3: continue
            P=V[::max(1,len(V)//1500)][g]; print("   c%d n%d U %.2f..%.2f e %.2f..%.2f d %.2f..%.2f | x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f"%(c,g.sum(),X[g,0].min(),X[g,0].max(),X[g,1].min(),X[g,1].max(),X[g,2].min(),X[g,2].max(),P[:,0].min(),P[:,0].max(),P[:,1].min(),P[:,1].max(),P[:,2].min(),P[:,2].max()))

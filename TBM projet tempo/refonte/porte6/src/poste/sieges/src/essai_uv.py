import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import numpy as np, sans_blender, construire as K, essai_voisins as E, pose_masque as PM, croise as X
g=PM.garniture(); vs=np.linspace(-160,140,601)
def uv(S):
    H=S/25.4+np.array([12.3,0,-140]); O=np.zeros((len(H),3))
    for i,h in enumerate(H):
        u=(PM.A0-h[2])*25.4; P,n=g(np.full(601,u),vs,np.zeros(601)); d=np.linalg.norm(P-h,axis=1); j=int(np.argmin(d)); O[i]=(u,vs[j],float((P[j]-h)@n[j])*25.4)
    return O
if __name__=="__main__":
    for cote,z in ((1,"coque|COQ_PAROI_G"),(-1,"coque|COQ_PAROI_D")):
        V=E.voisin(z,cote).reshape(-1,3); H=V/25.4+np.array([12.3,0,-140]); k=(H[:,1]>23)&(H[:,1]<32)&(H[:,2]<-145.5)&(H[:,2]>-157)&(H[:,0]>12); q=np.unique(V[k].round(1),axis=0); c=uv(q); c=c[(c[:,2]>1)&(np.abs(c[:,1])<139)]; print(z,"points en saillie",len(c)); o=np.lexsort((c[:,1],c[:,0])); print("\n".join("  u %7.1f v %7.1f w %5.1f"%tuple(c[i]) for i in o[:70]))

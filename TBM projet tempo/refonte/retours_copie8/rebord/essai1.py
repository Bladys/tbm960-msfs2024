import sys; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]
import numpy as np, peau as K, pieces6_porte as PO, pieces6_prise as PR; np.set_printoptions(precision=2,suppress=True,linewidth=220)
c=K.C("ceinture_g").q; P=K.point(c); print("ceinture a:y",[(a,round(float(np.interp(a,P[:,2],P[:,1])),3)) for a in (-151.6,-144,-142,-138,-136,-134,-132,-130,-126,-122,-118,-116,-114.4,-112)])
m,l,x,n=PR._ordinaire(1); G=m.V.reshape(12,n+1,3); N=m.N.reshape(12,n+1,3)
for a in (-141,-139,-136,-132,-128,-124,-121,-120,-119.2,-118.7):
    k=np.flatnonzero(G[0,:n,1]<16); i=k[np.argmin(abs(G[0,k,2]-a))]; g=G[:,i]; d=np.diff(g,axis=0); ang=np.degrees(np.arctan2(d[:,0],d[:,1])); print("a %.1f x %.0f"%(g[0,2],x[i]),"y",g[[0,3,5,6,11],1],"angle/vertical",ang.round(0),"long %.0f"%(np.linalg.norm(d,axis=1).sum()*25.4))
K.C("vitre_porte6"); PR.ebrasement(1); m2,D=PO.plaque(); print("ebrasement et plaque ok",len(m2.F),[d["nom"] for d in D])

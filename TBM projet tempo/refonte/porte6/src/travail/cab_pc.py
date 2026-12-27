import sys, numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/exterieur/travail",T+"refonte/porte6/src"]; sys.argv=sys.argv[:1]
from rendu import Modele
import peau as K
D=T+"cockpit_d/integration/final/projet/model/"; d=Modele(D+"TBM960_PORTES_LOD0.gltf"); L=list(d.morceaux(None))
def pts(noeud,mat=None,n=6):
    R=[]
    for nn,(i,k),ma,X,I in L:
        if nn==noeud and (mat is None or ma.get("name")==mat):
            P=(X/.0254)[np.asarray(I).reshape(-1,3)]; g=np.random.default_rng(0).dirichlet((1,1,1),n); R.append(np.einsum("ij,tjk->tik",g,P).reshape(-1,3))
    return np.concatenate(R)
def tab(t,P,ys,sel=None):
    q,e=K.vers_carte(P); c=K.C("porte_cabine"); l,dd=c.proche(q); 
    if sel is not None: g=sel(P,q,e,dd); P,q,e,dd=P[g],q[g],e[g],dd[g]
    print("==",t,len(P))
    for y0,y1 in zip(ys[:-1],ys[1:]):
        g=(P[:,1]>=y0)&(P[:,1]<y1)
        if g.sum()>3: print("y %5.1f..%5.1f n%5d  a %7.1f %7.1f  ecart a la courbe mm %6.1f %6.1f  e mm min %6.1f med %6.1f max %6.1f"%(y0,y1,g.sum(),P[g,2].min(),P[g,2].max(),dd[g].min(),dd[g].max(),e[g].min(),np.median(e[g]),e[g].max()))
ys=[-16,-8,0,6,9,12,16,20,24,27,30,33]
H="TBM960_PORTES_INT_GARNITURE"
A=pts("PORTES_MESH",H); A=A[(A[:,0]>0)&(A[:,2]<-190)]
tab("habillage avant, face cabine (e>-12)",A,ys,lambda P,q,e,d:(P[:,2]>-203)&(e>-12)); tab("habillage arriere (e>-12)",A,ys,lambda P,q,e,d:(P[:,2]<-233)&(e>-12)); tab("habillage haut",A,[27,29,30,31,32,33],lambda P,q,e,d:(P[:,2]>-233)&(P[:,2]<-203))
for v in ("VERIN_CAB_AV_CORPS_MESH","VERIN_CAB_AV_TIGE_MESH","VERIN_CAB_AR_CORPS_MESH","VERIN_CAB_AR_TIGE_MESH"): tab(v,pts(v,None,2),ys)
B=pts("PORTE_CABINE_MESH",H); 
tab("garniture de porte pres du bord avant",B,ys,lambda P,q,e,d:(P[:,2]>-203)&(e>-12)); tab("garniture de porte pres du bord arriere",B,ys,lambda P,q,e,d:(P[:,2]<-233)&(e>-12)); tab("garniture de porte, milieu",B,ys,lambda P,q,e,d:(P[:,2]>-232)&(P[:,2]<-203)&(e>-30))
C=pts("PORTES_MESH","TBM960_PORTES_INT_CUIR"); C=C[C[:,0]>0]; tab("habillage bas av",C,ys,lambda P,q,e,d:P[:,2]>-210); tab("habillage bas ar",C,ys,lambda P,q,e,d:P[:,2]<-230)

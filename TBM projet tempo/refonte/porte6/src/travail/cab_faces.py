# composantes connexes de la matiere TBM960_CABINE_PAROIS dans le modele monte, et bords des garnitures d'issue et de porte de cabine dans la carte de S
import sys, numpy as np
sys.path[:0]=["H:/TBM 980/TBM 960/TBM projet tempo/refonte/exterieur/travail","H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src"]; sys.argv=sys.argv[:1]
from rendu import Modele
import peau as K
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
D="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/final/projet/model/"
def comp(m,noeud,mat,seuil=12):
    d=Modele(D+"TBM960_%s_LOD0.gltf"%m)
    for n,(i,k),ma,X,I in d.morceaux(None):
        if n==noeud and ma.get("name")==mat:
            P=X/.0254; u,inv=np.unique(P.round(3),axis=0,return_inverse=True); inv=inv.ravel(); F=inv[np.asarray(I).reshape(-1,3)]; g=coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(len(u),len(u))); nb,l=cc(g,False); lf=l[F[:,0]]
            print("==",m,n,mat,len(F))
            for c in np.argsort(-np.bincount(lf,minlength=nb)):
                f=F[lf==c]
                if len(f)<seuil: continue
                p=u[f].reshape(-1,3); q,e=K.vers_carte(p[::max(1,len(p)//400)]); print("%5d tri  x %6.1f %6.1f  y %5.1f %5.1f  a %6.1f %6.1f   e mm %6.1f %6.1f %6.1f"%(len(f),p[:,0].min(),p[:,0].max(),p[:,1].min(),p[:,1].max(),p[:,2].min(),p[:,2].max(),*np.percentile(e,(2,50,98))))
comp("FUSELAGE","FUSELAGE_MESH","TBM960_CABINE_PAROIS",30); comp("CABINE","CABINE_MESH","TBM960_CABINE_PAROIS",30); comp("PORTES","ISSUE_MESH","TBM960_ESCALIER_COFFRE_GARNITURE",20); comp("PORTES","PORTE_CABINE_MESH","TBM960_PORTES_INT_GARNITURE",60); comp("PORTES","PORTES_MESH","TBM960_PORTES_INT_GARNITURE",60); comp("CABINE","CABINE_PLAFONNIERS","TBM960_LAMPE_CABINE",10)

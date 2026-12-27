import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from mesures import *
W,H=1645,721; J=vue.lit('essai_2312/p1_cable.png'); p=np.load('mesure_sol/p1_cam1.npy')
D=vue.Decor(taille=1024); D.ajoute('TBM960_GROUPE_PARC',0,{'GPU_APPROCHE':0,'GPU_CABLE':99},seulement=('CABLE','CABLE_FIXE','CHAINE_CABLE','FICHE')); V=Vue(D,p,W,H,J)
print('fin visible du cable cote avion')
for nom,g in (('brin gauche',[(743,373.8),(746,372.6),(749,371.2),(752,369.6)]),('brin droit',[(761,367.6),(763,366.8),(765,365.9)])):
    for u,v in g:
        for dv in (-.6,): 
            x,y,f,z=V.bord(u,v,np.array([.35,1.]),demi=2.5,larg=1.0,sig=.4); Q,n=V.point(x,y-.3); print('  ',nom,'guide',(u,v),'bord (%.2f, %.2f) force %.3f'%(x,y,f),n,None if Q is None else (np.round(Q,3),'ecart au sol prevu %.3f'%(Q[1]-SOL(Q[2]))))
# trace du cable : milieu, dessus et dessous, le long des anneaux de sommets
from gltf_np import Modele
m=Modele(vue.MODELES+'/TBM960_GROUPE_PARC_LOD0.gltf'); L=[(nom,X/.0254) for nom,cle,mat,X,I in m.morceaux({'GPU_APPROCHE':0,'GPU_CABLE':99}) if nom in('CABLE_FIXE_MESH','CHAINE_CABLE_MESH')]
for nom,X in L:
    print(nom,len(X)); s=X[:,1]<-50; X=X[s]
    # tranches le long de x
    for x0 in np.arange(22,154,6):
        z=X[(X[:,0]>=x0)&(X[:,0]<x0+6)]
        if len(z)>8:
            for a0,a1 in ((-90,-45),(-45,10)):
                w=z[(z[:,2]>=a0)&(z[:,2]<a1)]
                if len(w)>8: print('   x %3d-%3d a %.1f..%.1f  y bas %.3f haut %.3f  sol prevu %.3f'%(x0,x0+6,w[:,2].min(),w[:,2].max(),w[:,1].min(),w[:,1].max(),SOL(w[:,2].mean())))

# -*- coding: utf-8 -*-
"""Controle par points nommes laisses de cote : les vignettes autour de chaque point sont retirees de l'ajustement, la camera est refaite, puis on mesure l'ecart du point (moyenne ponderee des vignettes voisines)."""
import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, cam, vue
from recale import recale
from avion import noeud
from gltf_np import Modele
T={'GPU_APPROCHE':0,'GPU_CABLE':99}; M='TBM960_GROUPE_PARC'
D=vue.Decor(taille=256); D.ajoute(M,0,{'GPU_APPROCHE':0,'GPU_CABLE':99},seulement=('CHARIOT',)); V=None
nomv=[t[3] for t in D.T]; k=[i for i,n in enumerate(nomv) if n=='CHARIOT_MESH']; S=np.concatenate([np.asarray(D.P[i]).reshape(-1,3) for i in k])/.0254
def coin(sx,sy,sa): 
    # sommet extreme de la caisse au-dessus de y = -36 (hors roues et chassis) dans la direction donnee
    Q=S[(S[:,1]>-36)&(S[:,1]<0.5)]; d=np.array([sx,sy,sa]); return Q[(Q@d).argmax()]
def n(nom,dx=0,dy=0,da=0): X=noeud(M,nom,T); return (X@np.array([dx*.0254,dy*.0254,da*.0254,1.]))[:3]/.0254
Z2=[('roue AV gauche (jante)',n('ROUE_AV_G',3.4),45),('roue AR gauche (jante)',n('ROUE_AR_G',3.6),60),('feu de cote',n('LUM_GPU_FEU_COTE'),22),('phare gauche',n('LUM_phare_g'),22),('feu arriere gauche',n('LUM_arriere_g'),22),('dome AV droit',n('LUM_GPU_DOME_AVD'),22),('dome AR gauche',n('LUM_GPU_DOME_ARG'),22),
    ('coin caisse haut AV gauche',coin(1,1,1),25),('coin caisse haut AR gauche',coin(1,1,-1),25),('coin caisse bas AV gauche',coin(1,-1,1),25),('coin caisse bas AR gauche',coin(1,-1,-1),25),('porte, charniere',n('PORTE'),22)]
Z1=[('roue AV droite (jante)',n('ROUE_AV_D',-3.4),45),('roue AR droite (jante)',n('ROUE_AR_D',-3.6),40),('roue AV gauche',n('ROUE_AV_G'),45),('arret d urgence',n('ARRET_URGENCE'),22),('bouton marche',n('BOUTON_MARCHE'),22),('selecteur',n('SELECTEUR'),22),('ecran du pupitre',n('LUM_ECRAN',0,-4,3),30),('coin caisse bas AV droit',coin(-1,-1,1),25),('coin caisse bas AR droit',coin(-1,-1,-1),25),('fiche du cable',n('FICHE'),25)]
for cap,fc,fv,Z in (('p2','p2_cam3','p2_vig3',Z2),('p1','p1_cam1','p1_vig1',Z1)):
    p=np.load('mesure_sol/%s.npy'%fc); z=np.load('mesure_sol/%s.npz'%fv); X,uv,L,w=z['X'],z['uv'],z['L'],z['w']; C=[(nom,Q,cam.projette(p,Q[None])[0],r) for nom,Q,r in Z]; zone=np.zeros(len(X),int)-1
    for i,(nom,Q,c,r) in enumerate(C): zone[np.hypot(*(uv-c).T)<r]=i
    q,e,_,_,bon=recale(X[zone<0],uv[zone<0],L[zone<0],p,tukey=1.2); print('%s : %d vignettes laissees de cote autour de %d points ; camera refaite sur %d (eqm %.3f px), oeil deplace de %.3f in'%(cap,(zone>=0).sum(),len(Z),bon.sum(),np.sqrt((e[bon]**2).mean()),np.linalg.norm(q[:3]-p[:3]))); N=[]
    for i,(nom,Q,c,r) in enumerate(C):
        s=zone==i
        if s.sum()<4: print('   %-28s projete (%.0f, %.0f) : %d vignettes, non mesure'%(nom,*c,s.sum())); continue
        E=cam.projette(q,X[s])-uv[s]; W=np.einsum('nki,nkj->nij',L[s],L[s]); g=np.linalg.norm(np.einsum('nij,nj->ni',L[s],E),axis=1); t=np.ones(s.sum())
        for _ in range(12): d=np.linalg.pinv(np.einsum('n,nij->ij',t,W),rcond=.12)@np.einsum('n,nij,nj->i',t,W,E); h=np.linalg.norm(np.einsum('nij,nj->ni',L[s],E-d),axis=1); t=(1-np.clip(h/1.5,0,1)**2)**2
        N.append(np.hypot(*d)); print('   %-28s projete (%.0f, %.0f) : %3d vignettes, ecart moyen (%+.2f, %+.2f) px ; mediane des vignettes %.2f px'%(nom,*c,s.sum(),*d,np.median(g)))
    print('   ecart des points nommes : mediane %.2f px, eqm %.2f, maximum %.2f'%(np.median(N),np.sqrt(np.mean(np.square(N))),max(N)))

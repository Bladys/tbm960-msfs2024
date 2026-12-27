# -*- coding: utf-8 -*-
"""Controle independant : points reconnaissables pointes a l'oeil sur les captures, jamais utilises dans l'ajustement final (qui ne se sert que de vignettes)."""
import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, cam
from avion import noeud
T={'GPU_APPROCHE':0,'GPU_CABLE':99}; M='TBM960_GROUPE_PARC'
def n(nom,dx=0,dy=0,da=0): X=noeud(M,nom,T); return (X@np.array([dx*.0254,dy*.0254,da*.0254,1.]))[:3]/.0254
p2=np.load('mesure_sol/p2_cam3.npy'); p1=np.load('mesure_sol/p1_cam1.npy')
A=[('moyeu roue AR gauche',n('ROUE_AR_G',92/25.4),(1074,672)),('moyeu roue AV gauche',n('ROUE_AV_G',87/25.4),(386,751)),('feu de cote',n('LUM_GPU_FEU_COTE'),(702,519)),('phare gauche',n('LUM_phare_g'),(233,637)),('dome AV droit',n('LUM_GPU_DOME_AVD'),(361,90)),('dome AR gauche',n('LUM_GPU_DOME_ARG'),(1193,123))]
B=[('arret d urgence',n('ARRET_URGENCE'),(1281,17)),('bouton marche',n('BOUTON_MARCHE'),(1325.5,25)),('selecteur',n('SELECTEUR'),(1424,22)),('moyeu roue AV droite',n('ROUE_AV_D',-87/25.4),(1083,326)),('moyeu roue AR droite',n('ROUE_AR_D',-92/25.4),(970,215))]
for t,p,Q in (('p2',p2,A),('p1',p1,B)):
    U=cam.projette(p,np.array([q[1] for q in Q])); E=U-np.array([q[2] for q in Q],float); print(t)
    for q,u,e in zip(Q,U,E): print('   %-22s modele (%.1f %.1f %.1f)  projete (%.1f, %.1f)  lu (%s, %s)  ecart (%+.1f, %+.1f) px'%(q[0],*q[1],*u,*q[2],*e))
    print('   mediane des normes %.1f px'%np.median(np.hypot(*E.T)))

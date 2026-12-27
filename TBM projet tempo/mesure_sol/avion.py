# -*- coding: utf-8 -*-
import numpy as np, vue
from gltf_np import Modele, trs
def noeud(module,nom,temps,niv=0):
    m=Modele(vue.MODELES+'/%s_LOD%d.gltf'%(module,niv)); i=[k for k,n in enumerate(m.N) if n.get('name')==nom][0]; return m.mondes(temps)[i]
def avion(D, sans=(), train=11.24, capot=None, portes=None, niv=0, amort_g=1.3336, amort_d=1.3336, volets=None, chariot=True, moteur=True, cales=False, chaine=True, helice=True, ailes=True, fuselage=True, principal=True, direction=6.0):
    """Tous les modules, avion pose ; capot, portes : dictionnaires d'animations ; le chariot gare est a GPU_APPROCHE = 0 (l'animation est jouee a l'envers par le comportement)"""
    if chariot: D.ajoute('TBM960_GROUPE_PARC',niv,{'GPU_APPROCHE':0,'GPU_CABLE':99},sans=('CABLE_RANGE','CABLE_RANGE_MESH')+(() if chaine else ('CHAINE_CABLE','FICHE')))
    if fuselage: D.ajoute('TBM960_FUSELAGE',niv,portes,sans=('GPU_CABLE',)); D.ajoute('TBM960_CAPOT',niv,capot)
    D.ajoute('TBM960_TRAIN',niv,{'TRAIN_AVANT':train})
    if helice: D.ajoute('TBM960_HELICE',niv,{'PROPELLER_PITCH':(90-86.1)/30},sans=('PROP_ROTATION',))
    if principal:
        for c,s,t in (('GAUCHE','G',amort_g),('DROIT','D',amort_d)):
            T={'TRAIN_PRINCIPAL_'+s:0,'AMORTISSEUR_PRINCIPAL_'+s:t}; D.ajoute('TBM960_TRAIN_'+c,niv,T)
            if cales: D.ajoute('TBM960_CALES_'+('GAUCHE' if s=='G' else 'DROITE'),niv,base=noeud('TBM960_TRAIN_'+c,'COULISSE_'+s,T)@trs((0,-.1905,0)))
    if cales: D.ajoute('TBM960_CALES_AVANT',niv,base=noeud('TBM960_TRAIN','TRAIN_COULISSANT',{'TRAIN_AVANT':train})@trs((0,-.3820,.0648)))
    if ailes:
        for c in ('GAUCHE','DROITE'): D.ajoute('TBM960_AILE_'+c,niv,volets)
    if moteur: D.ajoute('TBM960_MOTEUR',niv,sans=('MOTEUR_PUITS',) if capot else ())
    return D

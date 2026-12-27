# faces vues de dos : rend chaque vue avec et sans elimination des faces de dos ; tout pixel ou la face la plus proche est vue de dos est un trou ou une face retournee pour le simulateur
import sys, numpy as np
from gl import *; from rast import *
from scipy import ndimage as nd
IN=.0254
F0={k:0.0 for k in ('PORTE_CABINE','PORTE_PILOTE','TRAPPE_GPU','ISSUE_SECOURS','TRAPPE_OXYGENE','PORTE_COFFRE','CAPOT_PORTE_G','CAPOT_PORTE_D','MOTEUR_BOUCHON_HUILE')};F0.update(GOUVERNE_DIRECTION=.5,GOUVERNE_PROFONDEUR=.5,COMPENSATEUR_DIRECTION=.5,COMPENSATEUR_PROFONDEUR=.5,TRAIN_AVANT=.5+.5*.68,TRAIN_AVANT_DIRECTION=0,PROPELLER_PITCH=70.5/360)
O1=dict(F0,PORTE_CABINE=1.,PORTE_PILOTE=1.,TRAPPE_GPU=1.,TRAPPE_OXYGENE=1.,PORTE_COFFRE=1.,CAPOT_PORTE_G=1.,CAPOT_PORTE_D=1.,ISSUE_SECOURS=0.)
def cache_noms(etat,puits):
    s=['PROP_ROTATION','CONE_OMBRE','ROUE_FLOUE']
    return s
def scene(pose,lod=0,ouvert=False,rentre=False,sans=()):
    pr=[]
    for nom in('FUSELAGE','CAPOT','MOTEUR','TRAIN','HELICE'):
        g=G(nom,lod if nom!='MOTEUR' else lod)
        S=['PROP_ROTATION','CONE_OMBRE','ROUE_FLOUE']+list(sans)
        def anc(n,g=g):
            i=g.idx[n]
            while i in g.par:
                i=g.par[i]
                yield g.N[i]['name']
        def ok(n,g=g):
            if n.startswith(tuple(S)): return False
            L=[n]+list(anc(n))
            if ouvert and 'MOTEUR_PUITS' in L: return False
            if not ouvert and 'COMPARTIMENT_MOTEUR' in L: return False
            if rentre and 'MOTEUR_PUITS' in L: return False
            if not ouvert and 'GPU_CABLE' in L: return False
            return True
        for p in g.prims(pose,ok):
            p['modele']=nom;pr.append(p)
    return pr

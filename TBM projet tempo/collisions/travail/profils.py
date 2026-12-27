"""Contours projetes de petites pieces : pour chaque x (ou a), y mini et maxi."""
import sys
sys.path[:0]=["H:/TBM 980/TBM 960/TBM projet tempo/allege"]
import numpy as np
from gltf_np import Modele
D="H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/model/"
def prof(mod,pose,noeud,axe,ligne,vals,larg=.4):
    m=Modele(D+mod+"_LOD0.gltf"); P=[]
    for n,c,ma,X,I in m.morceaux(pose):
        if n!=noeud: continue
        T=X[I]/.0254
        w=np.random.default_rng(1).dirichlet((1,1,1),40); P.append(np.einsum("tij,kt->kij" if False else "nvc,kv->nkc",T,w).reshape(-1,3)); P.append(T.reshape(-1,3))
    P=np.concatenate(P); r=3-axe-ligne if False else None
    print("--",noeud, "bornes",P.min(0).round(1),P.max(0).round(1))
    aut=[k for k in range(3) if k!=axe]
    for v in vals:
        q=P[abs(P[:,axe]-v)<larg]
        if len(q): print("   %s=%7.1f "%("xya"[axe],v)+"  ".join("%s[%6.1f %6.1f]"%("xya"[k],q[:,k].min(),q[:,k].max()) for k in aut))
C={"PORTE_CABINE":6.67,"PORTE_PILOTE":5.33}
prof("TBM960_FUSELAGE",C,"ESCALIER_MESH",0,1,range(20,40,2))
prof("TBM960_FUSELAGE",C,"ESC_MARCHE_BAS_MESH",0,1,range(35,46,2))
prof("TBM960_FUSELAGE",C,"ESC_MARCHE_MI_MESH",0,1,range(28,36,2))
prof("TBM960_FUSELAGE",C,"RAMPE_MESH",0,1,range(22,43,4))
prof("TBM960_FUSELAGE",C,"MP_BAS_MESH",1,0,range(-28,-18,2))
prof("TBM960_FUSELAGE",C,"MP_HAUT_MESH",1,0,range(-21,-10,2))
prof("TBM960_CAPOT",{}, "CAPOT_FIXE",2,0,[-13,-14,-16,-18,-20,-22,-24,-26,-28,-30,-32,-34],.3)
prof("TBM960_TRAIN",{"TRAIN_AVANT":11.24},"TRAIN_PORTE_G_MESH",2,0,[-46,-55,-65,-75,-86],.6)
prof("TBM960_TRAIN",{"TRAIN_AVANT":11.24},"TRAIN_JAMBE_MESH",1,0,range(-35,-17,3))
prof("TBM960_TRAIN",{"TRAIN_AVANT":11.24},"TRAIN_TOURNANT_MESH",1,0,range(-36,-17,3))
prof("TBM960_TRAIN",{"TRAIN_AVANT":11.24},"TRAIN_COULISSANT_MESH",1,0,range(-48,-29,3))
G={"TRAIN_PRINCIPAL_G":0,"AMORTISSEUR_PRINCIPAL_G":1.3336}
prof("TBM960_TRAIN_GAUCHE",G,"JAMBE_G_MESH",1,0,range(-30,-11,3))
prof("TBM960_TRAIN_GAUCHE",G,"COULISSE_G_MESH",1,0,range(-50,-13,3))
prof("TBM960_TRAIN_GAUCHE",G,"PORTE_JAMBE_G_MESH",1,0,range(-48,-16,3))
prof("TBM960_TRAIN_GAUCHE",G,"VERIN_CORPS_G_MESH",0,0,range(50,67,4))
prof("TBM960_TRAIN_GAUCHE",G,"VERIN_TIGE_G_MESH",0,0,range(67,80,4))

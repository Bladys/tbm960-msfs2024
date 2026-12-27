from coupe import charge
import numpy as np
E=charge()
P=np.concatenate([E[n][0] for n in E if n.startswith("MP_")])
for y0 in np.arange(-12,1.5,1):
    m=(P[:,1]>=y0)&(P[:,1]<y0+1)
    if m.any(): q=P[m]; print("marchepied y %5.1f..%5.1f x %.2f %.2f a %.2f %.2f"%(y0,y0+1,q[:,0].min(),q[:,0].max(),q[:,2].min(),q[:,2].max()))
for n in ("PP_SEUIL","PP_CAISSON","PP_CADRE","PP_LEVIER_INT","PP_BOUTON","PP_BAGUE_BOUTON","PP_TIRETTE","PP_BOUCHE_AIR","PP_VOYANTS","PP_JOINT_TUBE","PP_FERRURES_PORTE","PP_POIGNEE_BOITE"):
    q=E[n][0]; print(n,q.min(0).round(2),q.max(0).round(2))
# envergure du caisson de porte par tranche de y : x mini
q=E["PP_CAISSON"][0]; f=E["PP_CAISSON"][1]
from libre import carte_x, montre
y=np.arange(-12,30,.25); a=np.arange(-148,-112,.25); X=carte_x(E,[n for n in E if n in("PP_CAISSON","PP_FERRURES_PORTE","PP_PENE_AR","PP_PENE_AV","PP_PENE_BAS","PP_PENE_HAUT","VITRE_PILOTE_CADRE_INT","PP_JOINT_TUBE","PP_POIGNEE_BOITE","PP_POIGNEE_CUVETTE","VITRE_PILOTE_JOINT","VITRE_PILOTE_VIS","PP_PEAU")],1,y,a); montre("porte seule",X,y,a,range(28,-13,-2),range(-146,-112,2))
X=carte_x(E,[n for n in E if n in("PP_CADRE","PP_CADRE_JOINT","PP_FERRURES_CADRE","PP_GACHES","PP_POCHES","PP_POCHES_VIS","PP_SEUIL","PP_CORDON","PP_BRAS","PP_BRAS_PLAQUES","PEAU_AV_G")],1,y,a); montre("cadre seul",X,y,a,range(28,-13,-2),range(-148,-110,2))

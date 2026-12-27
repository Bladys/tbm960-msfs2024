import sys
from gl import *;from rast import *
F={k:0.0 for k in('PORTE_CABINE','PORTE_PILOTE','TRAPPE_GPU','ISSUE_SECOURS','TRAPPE_OXYGENE','PORTE_COFFRE','CAPOT_PORTE_G','CAPOT_PORTE_D')};F.update(TRAIN_AVANT=0.84,TRAIN_AVANT_DIRECTION=0.0,GOUVERNE_DIRECTION=0.5,GOUVERNE_PROFONDEUR=0.5,COMPENSATEUR_DIRECTION=0.5,COMPENSATEUR_PROFONDEUR=0.5)
k=sys.argv[1]
def P(mods,l,pose=F,sans=()):
    r=[]
    for m in mods: r+=G(m,l).prims(pose,lambda n:not n.startswith(('GPU_CABLE','ROUE_FLOUE','PROP_ROTATION','CONE_OMBRE','ENTOURAGE','MOTEUR_AV','MOTEUR_GEN','MOTEUR_ARR','MOTEUR_FAI','MOTEUR_ENS','ARBRE','BOUCHON')+tuple(sans)))
    return r
if k=='joint0': pr=P(('CAPOT','FUSELAGE'),0);c=cam((0.6,1.5,-1.4),(0.15,0.38,-1.87),40,1300,800)
elif k=='joint1': pr=P(('CAPOT','FUSELAGE'),1);c=cam((0.6,1.5,-1.4),(0.15,0.38,-1.87),40,1300,800)
elif k=='ventre0': pr=P(('CAPOT','FUSELAGE','TRAIN','MOTEUR'),0);c=cam((0.9,-1.9,-0.6),(0,-0.55,-1.9),45,1300,800)
elif k=='ventre2': pr=P(('CAPOT','FUSELAGE','TRAIN','MOTEUR'),2);c=cam((0.9,-1.9,-0.6),(0,-0.55,-1.9),45,1300,800)
elif k=='droite2': pr=P(('FUSELAGE',),2);c=cam((-3.2,0.6,-4.8),(0,0.1,-4.8),60,1300,800)
elif k=='droite1': pr=P(('FUSELAGE',),1);c=cam((-3.2,0.6,-4.8),(0,0.1,-4.8),60,1300,800)
elif k=='droite0': pr=P(('FUSELAGE',),0);c=cam((-3.2,0.6,-4.8),(0,0.1,-4.8),60,1300,800)
elif k=='plafond': pr=P(('FUSELAGE',),0);c=cam((0.25,0.60,-3.75),(0.38,0.86,-3.0),70,1300,800)
im,*_=rendre(pr,c);sauver(im,'img/v_%s.png'%k)

import sys
from gl import *;from rast import *
k=sys.argv[1];lod=int(sys.argv[2]) if len(sys.argv)>2 else 0
FERME={q:0.0 for q in('PORTE_CABINE','PORTE_PILOTE','TRAPPE_GPU','ISSUE_SECOURS','TRAPPE_OXYGENE','PORTE_COFFRE','CAPOT_PORTE_G','CAPOT_PORTE_D')}
FERME.update(GOUVERNE_DIRECTION=0.5,GOUVERNE_PROFONDEUR=0.5,TRAIN_AVANT=0.84,TRAIN_AVANT_DIRECTION=0.5,PROPELLER_PITCH=0.7,COMPENSATEUR_DIRECTION=0.5,COMPENSATEUR_PROFONDEUR=0.5)
oeil=np.array([0.29,0.64,-3.434])
# cap vers la droite de l'avion = -x ; angles (cap droite +, tangage haut +)
VU={'avant':(0,0,0),'bas':(0,-35,0),'gauche':(-70,0,0),'droite':(70,0,0),'haut':(0,55,0),'arriere':(165,-5,0),'arg':(-130,0,0),'ard':(125,0,0),'cop':(0,-5,-0.58),'planch':(25,-25,0)}[k]
o=oeil+np.array([VU[2],0,0]);cp,ta=np.radians(VU[0]),np.radians(VU[1]);f=np.array([-np.sin(cp)*np.cos(ta),np.sin(ta),np.cos(cp)*np.cos(ta)])
pr=[]
for m in ('FUSELAGE','CAPOT','TRAIN','HELICE','MOTEUR'):
    pr+=G(m,lod).prims(FERME,lambda n:not n.startswith(('GPU_CABLE','PROP_ROTATION','ROUE_FLOUE','CONE_OMBRE','ENTOURAGE','MOTEUR_AV','MOTEUR_GEN','MOTEUR_ARR','MOTEUR_FAI','MOTEUR_PUITS','ARBRE','BOUCHON','TAMIS')))
c=cam(o,o+f,75,1200,760,(0,1,0) if abs(VU[1])<80 else (0,0,1))
im,tr,z,pi=rendre(pr,c,near=0.02);sauver(im,'img/pil_%s_%d.png'%(k,lod))
print(k,'trous (ciel vu) %.1f %%'%(100*(tr<0).mean()))

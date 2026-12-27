import sys
from gl import *;from rast import *
vue,l=sys.argv[1],int(sys.argv[2])
V={'ga':((4.6,1.2,-0.6),(0,0.25,-5.6),(0,1,0),62),'dr':((-5.0,1.4,-11.0),(0,0.4,-6.2),(0,1,0),66)}[vue]
FERME={k:0.0 for k in('PORTE_CABINE','PORTE_PILOTE','TRAPPE_GPU','ISSUE_SECOURS','TRAPPE_OXYGENE','PORTE_COFFRE')}
FERME.update(TRAIN_AVANT=0.84,TRAIN_AVANT_DIRECTION=0.5)
pr=[]
ens=len(sys.argv)>3
if ens:
    for m in ('HELICE','CAPOT','TRAIN'):
        g=G(m,min(l,LODS[m]-1));pr+=g.prims(FERME,lambda n:not n.startswith(('PROP_ROTATION','ROUE_FLOUE','CONE_OMBRE')))
pr+=G('FUSELAGE',l).prims(FERME,lambda n:not n.startswith('GPU_CABLE'))
c=cam(V[0],V[1],V[3],1500,800,V[2])
im,tr,z,pi=rendre(pr,c);sauver(im,'img/z_%s_%s%d.png'%('ens' if ens else 'fus',vue,l))

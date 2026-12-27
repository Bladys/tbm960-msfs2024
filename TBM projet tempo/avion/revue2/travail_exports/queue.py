import sys
from gl import *;from rast import *
FERME={k:0.0 for k in('PORTE_CABINE','PORTE_PILOTE','TRAPPE_GPU','ISSUE_SECOURS','TRAPPE_OXYGENE','PORTE_COFFRE')}
FERME.update(GOUVERNE_DIRECTION=0.5,GOUVERNE_PROFONDEUR=0.5,COMPENSATEUR_DIRECTION=0.5,COMPENSATEUR_PROFONDEUR=0.5)
VU={'derive':((4.2,1.9,-6.2),(0,1.3,-9.0),45),'plan':((2.6,2.6,-7.0),(0.9,0.45,-9.6),45),'nez':((3.2,1.6,0.4),(0.1,0.35,-2.7),42),'toit':((2.8,2.9,-3.4),(0,0.7,-5.2),42)}
k=sys.argv[1];v=VU[k];L=[]
for l in range(4):
    pr=G('FUSELAGE',l).prims(FERME,lambda n:not n.startswith('GPU_CABLE'))
    im,*_=rendre(pr,cam(v[0],v[1],v[2],950,640));L.append(im)
sauver(np.concatenate([np.concatenate(L[:2],1),np.concatenate(L[2:],1)],0),'img/q_%s.png'%k)

import sys
from gl import *;from rast import *
vue=sys.argv[1]
V={'ga':((5.8,1.4,0.2),(0,0.1,-5.3),(0,1,0)),'dr':((-6.5,1.6,-11.5),(0,0.4,-5.6),(0,1,0)),'bas':((1.2,-8.5,-5.6),(0,0,-5.9),(1,0,0)),'haut':((-1.0,9,-6.2),(0,0,-6.0),(1,0,0)),'profil':((9.0,0.3,-5.8),(0,0.3,-5.9),(0,1,0)),'profd':((-9.0,0.3,-5.8),(0,0.3,-5.9),(0,1,0)),'arr':((2.2,1.4,-15.5),(0,0.6,-7),(0,1,0))}[vue]
FERME={k:0.0 for k in('PORTE_CABINE','PORTE_PILOTE','TRAPPE_GPU','ISSUE_SECOURS','TRAPPE_OXYGENE','PORTE_COFFRE')}
out=[]
for l in range(5):
    g=G('FUSELAGE',l);pr=g.prims(FERME,lambda n:not n.startswith('GPU_CABLE'))
    c=cam(V[0],V[1],58 if vue not in('profil','profd') else 38,1400,620,V[2])
    im,tr,z,pi=rendre(pr,c);out.append(im);sauver(im,'img/fus_%s_L%d.png'%(vue,l))
sauver(np.concatenate(out,0),'img/fus_%s.png'%vue)

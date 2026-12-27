import sys
from gl import *;from rast import *
m=sys.argv[1]
VU={'CAPOT':[((2.6,1.0,0.6),(0,-0.1,-1.0),(0,1,0),50),((-2.6,-1.4,-0.2),(0,-0.15,-1.0),(0,1,0),50),((0.3,-0.35,1.6),(0,-0.25,-0.6),(0,1,0),50)],
'TRAIN':[((1.5,-0.4,0.3),(0,-0.75,-1.6),(0,1,0),55),((-1.3,-0.9,-0.4),(0,-0.75,-1.6),(0,1,0),60),((0.4,-2.6,-1.5),(0,-0.6,-1.7),(0,0,1),45)],
'HELICE':[((1.3,0.4,2.6),(0,0,0.1),(0,1,0),58),((-1.2,0.5,-2.6),(0,0,0.1),(0,1,0),58)],
'MOTEUR':[((2.1,0.5,-0.2),(0,-0.05,-1.0),(0,1,0),50),((-2.1,0.5,-1.6),(0,-0.05,-1.0),(0,1,0),50),((0.2,-1.9,-1.3),(0,0,-1.2),(0,0,1),55)]}[m]
pose={'CAPOT':dict(CAPOT_PORTE_G=0.0,CAPOT_PORTE_D=0.0),'TRAIN':dict(TRAIN_AVANT=0.84,TRAIN_AVANT_DIRECTION=0.5,TRAIN_AVANT_ROUE=0.0),'HELICE':dict(PROPELLER_PITCH=70/99 if False else 0.6),'MOTEUR':{}}[m]
if len(sys.argv)>2: pose={k:1.0 for k in pose} if m=='CAPOT' else pose
cols=[]
for l in range(LODS[m]):
    g=G(m,l);lig=[]
    for v in VU:
        pr=g.prims(pose,lambda n:not n.startswith(('PROP_ROTATION','ROUE_FLOUE','CONE_OMBRE')))
        c=cam(v[0],v[1],v[3],900,560,v[2]);im,*_=rendre(pr,c);lig.append(im)
    cols.append(np.concatenate(lig,1))
    sauver(cols[-1],'img/pl_%s%s_L%d.png'%(m,'o' if len(sys.argv)>2 else '',l))
sauver(np.concatenate(cols,0),'img/pl_%s%s.png'%(m,'o' if len(sys.argv)>2 else ''))

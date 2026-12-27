# joint capot/fuselage a la distance d'affichage de chaque niveau (fov 45, 1080 lignes), et de pres au LOD2
from gl import *;from rast import *
F={k:0.0 for k in('PORTE_CABINE','PORTE_PILOTE','TRAPPE_GPU','ISSUE_SECOURS','TRAPPE_OXYGENE','PORTE_COFFRE','CAPOT_PORTE_G','CAPOT_PORTE_D')};F.update(GOUVERNE_DIRECTION=0.5,GOUVERNE_PROFONDEUR=0.5,COMPENSATEUR_DIRECTION=0.5,COMPENSATEUR_PROFONDEUR=0.5)
def P(l,lc=None):
    r=[]
    for m,k in(('CAPOT',l if lc is None else lc),('FUSELAGE',l)): r+=G(m,k).prims(F,lambda n:not n.startswith('GPU_CABLE'))
    return r
import math
from PIL import Image
def vue(l,lc,dist,cible=(0,0.25,-2.1),dirn=(0.55,0.42,0.72),zoom=1.0,w=900,h=560):
    d=np.array(dirn,float);d/=np.linalg.norm(d);o=np.array(cible)+d*dist
    # fov tel que 1 pixel = 1 pixel d'un ecran 1080 lignes fov 45
    f=2*math.degrees(math.atan(math.tan(math.radians(22.5))*h/1080/zoom))
    im,*_=rendre(P(l,lc),cam(o,cible,f,w,h));return im
A=[vue(0,0,7.0),vue(1,1,10.0),vue(1,1,13.7),vue(2,1,24.0,zoom=2)]
L=[Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)) if a.dtype!=np.uint8 else Image.fromarray(a) for a in A]
W_,H_=L[0].size;S=Image.new('RGB',(2*W_,2*H_))
for i,x in enumerate(L): S.paste(x,((i%2)*W_,(i//2)*H_))
S.save('img/joint_distances.png')
c=cam((1.6,2.2,-0.6),(0.1,0.3,-1.95),32,1300,800)
im,*_=rendre(P(2,2),c);sauver(im,'img/v_joint2.png')

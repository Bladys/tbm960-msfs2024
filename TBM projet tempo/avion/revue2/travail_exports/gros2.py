import sys
from gl import *;from rast import *
from PIL import Image
F={k:0.0 for k in('PORTE_CABINE','PORTE_PILOTE','TRAPPE_GPU','ISSUE_SECOURS','TRAPPE_OXYGENE','PORTE_COFFRE','CAPOT_PORTE_G','CAPOT_PORTE_D')};F.update(TRAIN_AVANT=0.84,TRAIN_AVANT_DIRECTION=0.0,GOUVERNE_DIRECTION=0.5,GOUVERNE_PROFONDEUR=0.5,COMPENSATEUR_DIRECTION=0.5,COMPENSATEUR_PROFONDEUR=0.5)
def P(l):
    r=[]
    for m in('CAPOT','FUSELAGE'): r+=G(m,l).prims(F,lambda n:not n.startswith('GPU_CABLE'))
    return r
V={'echg':((3.2,0.5,-1.2),(0.5,0.0,-0.75),16),'echd':((-3.2,0.5,-1.4),(-0.5,0.0,-0.8),16),'issue':((-5,0.7,-4.6),(-0.6,0.42,-4.62),14),'direc':((-5,2.6,-10.5),(0,1.5,-9.6),26)}
if __name__=='__main__':
    k=sys.argv[1];o,c,f=V[k];S=None
    for i,l in enumerate((0,1,2,3)):
        im,*_=rendre(P(l),cam(o,c,f,900,560));a=np.clip(im,0,1)*255 if im.dtype!=np.uint8 else im;x=Image.fromarray(a.astype(np.uint8))
        if S is None: S=Image.new('RGB',(1800,1120))
        S.paste(x,((i%2)*900,(i//2)*560))
    S.save('img/g4_%s.png'%k)

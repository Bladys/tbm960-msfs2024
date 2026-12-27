import sys; sys.path.insert(0, sys.argv[1]); sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import numpy as np, math, json
from camera import Cam
from PIL import Image, ImageDraw
import surface_aile as S, cotes_aile as G
np.set_printoptions(precision=2, suppress=True, linewidth=200)
P="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/pointage/photos/"; OUT=sys.argv[2]+"/"
MIR=np.array([-1,1,1.])
def pj(C,X,sg): X=np.atleast_2d(np.asarray(X,float)); return C.proj(X*(MIR if sg<0 else 1))
def trace(d,q,box,s,col,w=1,ferme=False):
    L=[((u-box[0]+.5)*s,(v-box[1]+.5)*s) for u,v in q]; d.line(L+(L[:1] if ferme else []),fill=col,width=w)
def dessin(photo,box,s,out,sg=1,extra=None,dy=0,surface=True):
    C=Cam(photo); im=Image.open(P+photo+".jpg").convert("RGB"); c=im.crop(box).resize((int((box[2]-box[0])*s),int((box[3]-box[1])*s)),Image.LANCZOS); d=ImageDraw.Draw(c)
    if surface:
        for q in list(np.arange(226,266,4.0))+[230.7,float(S.Q_SOMMET)]: trace(d,pj(C,S.brut(q,np.linspace(-1,1,161))+[0,dy,0],sg),box,s,(255,0,255) if abs(q-230.7)>.01 else (0,255,0))
        qq=np.linspace(200,float(S.Q_SOMMET),200); T=np.linspace(-.35,.35,71); B=S.brut(qq[:,None],T[None]); k=B[:,:,2].argmax(1); trace(d,pj(C,B[np.arange(200),k]+[0,dy,0],sg),box,s,(255,255,0),2)
        trace(d,pj(C,S.brut(qq,-1.0)+[0,dy,0],sg),box,s,(0,255,255),1); trace(d,pj(C,S.PEAU.point(G.LIMITE_SAUMON)+[0,dy,0],sg),box,s,(0,200,0),1)
    if extra: extra(C,d,box,s,sg)
    pas=50 if (box[2]-box[0])<900 else 100
    for x in range((box[0]//pas+1)*pas,box[2],pas): d.text(((x-box[0])*s,2),str(x),fill=(255,0,0)); d.line([((x-box[0]+.5)*s,0),((x-box[0]+.5)*s,10)],fill=(255,0,0))
    for y in range((box[1]//pas+1)*pas,box[3],pas): d.text((2,(y-box[1])*s),str(y),fill=(255,0,0)); d.line([(0,(y-box[1]+.5)*s),(10,(y-box[1]+.5)*s)],fill=(255,0,0))
    c.save(OUT+out,quality=92); print(out,c.size)

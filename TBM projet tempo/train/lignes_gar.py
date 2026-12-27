import sys; sys.argv=["x"]
import numpy as np, math
from PIL import Image, ImageDraw
_ns={"__name__":"lit"}; exec(open("garantie_lit.py",encoding="utf-8").read().split("if __name__")[0],_ns); pj=_ns["pj"]
sys.path.insert(0,"src"); import cotes_train as K
Z=6; x0,y0,x1,y1=150,130,345,300
im=Image.open("garantie.png").convert("RGB").crop((x0,y0,x1,y1)).resize(((x1-x0)*Z,(y1-y0)*Z),Image.LANCZOS); im=im.point(lambda v:min(255,int(v*1.25))); d=ImageDraw.Draw(im)
def P(p): q=np.atleast_1d(pj(tuple(p))).ravel(); return ((q[0]-x0)*Z,(q[1]-y0)*Z)
def L(A,B,c,n=24,w=1): d.line([P(np.array(A)+(np.array(B)-np.array(A))*t) for t in np.linspace(0,1,n)],fill=c,width=w)
for c,o,nom,col in ((1,K.OUVERT_G,"G",(255,60,60)),(-1,K.OUVERT_D,"D",(60,200,255))):
    M=K.m_porte(c,o); T=lambda x,y,a:(M@np.array([x,y,a,1.0]))[:3]
    F,A,J=K.A_AVANT,K.A_ARRIERE,K.A_JOINT_PORTE
    for a in (F,J,A): L(T(c*K.x_charniere(a),K.y_ventre(a),a),T(0,K.y_ventre(a),a),col); L(T(c*K.x_charniere(a),K.y_ventre(a)+K.EP_PORTE,a),T(0,K.y_ventre(a)+K.EP_PORTE,a),col)
    L(T(0,K.y_ventre(F),F),T(0,K.y_ventre(A),A),col); L(T(0,K.y_ventre(F)+1,F),T(0,K.y_ventre(A)+1,A),col); L((c*K.x_charniere(F),K.y_ventre(F),F),(c*K.x_charniere(A),K.y_ventre(A),A),(255,255,0))
for a,col in ((-88.1,(0,255,0)),(-92.3,(255,0,255))): L((-6.5,K.y_ventre(a),a),(6.5,K.y_ventre(a),a),col,w=2)
im.save("lignes_gar.jpg",quality=92); print(im.size)

# k111.py : memes releves par colonne sur la photo et sur le rendu (floute au grain de la photo) : bord avant et arriere du boudin, fente
import numpy as np, sys
from PIL import Image, ImageFilter
import k103
from k103 import u,v,O
def bil(A,x,y):
    x=np.clip(x-.5,0,A.shape[1]-1.01); y=np.clip(y-.5,0,A.shape[0]-1.01); i,j=x.astype(int),y.astype(int); s,t=(x-i),(y-j); return A[j,i]*(1-s)*(1-t)+A[j,i+1]*s*(1-t)+A[j+1,i]*(1-s)*t+A[j+1,i+1]*s*t
class Im:
    def __init__(s,A,k,ox,oy): s.A,s.k,s.ox,s.oy=A,k,ox,oy
    def __call__(s,X,Y): p=O+np.multiply.outer(X,u)+np.multiply.outer(Y,v); return bil(s.A,(p[...,0]-s.ox)*s.k,(p[...,1]-s.oy)*s.k)
def photo(): return Im(np.asarray(k103.I,float).mean(2),1,0,0)
def rendu(nom="g06_tout",flou=.75):
    R=Image.open("vues/r_%s.png"%nom).convert("RGB"); k=R.width/400; R=R.filter(ImageFilter.GaussianBlur(flou*k)); return Im(np.asarray(R,float).mean(2),k,720,690)
BORD={1:(46.17,42.66,36,160),-1:(40.18,33.7,236,360)}
def bande(F,s,X0,cherche=4):
    y1,y2,x1,x2=BORD[s]; pe=(y2-y1)/(x2-x1); yb=y1+pe*(X0-x1); Y=np.arange(-9,6,.05); D=np.linspace(-6,6,25); P=np.stack([F(np.full_like(Y,X0+d),Y+yb+pe*d) for d in D]).mean(0); z=(Y>-7)&(Y<2); i=np.argmin(P[z]); y0=Y[z][i]; mn=P[z][i]; av=P[(Y>-9)&(Y<-6.5)].mean(); ar=P[(Y>y0+2.5)&(Y<y0+5)].mean(); g=np.gradient(P,Y)
    a=(Y>y0-6)&(Y<y0); b=(Y>y0)&(Y<y0+4); return yb+Y[a][np.argmin(g[a])],yb+y0,yb+Y[b][np.argmax(g[b])]
def fente(F,X0,y0,pe):
    Y=np.arange(-5,5,.05); D=np.linspace(-4,4,17); P=np.stack([F(np.full_like(Y,X0+d),Y+y0+pe*d) for d in D]).mean(0); i=np.argmin(P[(Y>-3)&(Y<3)]); return y0+Y[(Y>-3)&(Y<3)][i],P
if __name__=="__main__":
    F,G=photo(),rendu(*sys.argv[1:2])
    for s,XX in ((1,range(44,160,12)),(-1,range(244,360,12))):
        for X0 in XX:
            a,b=bande(F,s,X0),bande(G,s,X0); f0=79.554+.0487*X0 if s>0 else 115.606-.1296*X0; f,_=fente(F,X0,f0,.0487 if s>0 else -.1296); g,_=fente(G,X0,f0+.8,.0487 if s>0 else -.1296)
            print("X %3d x %+5.1f | photo avant %.2f arriere %.2f bande %.2f | rendu avant %.2f arriere %.2f bande %.2f | ecart avant %+.2f arriere %+.2f | fente photo %.2f rendu %.2f ecart %+.2f"%(X0,(199-X0)/1.86,a[0],a[2],a[2]-a[0],b[0],b[2],b[2]-b[0],a[0]-b[0],a[2]-b[2],f,g,f-g))

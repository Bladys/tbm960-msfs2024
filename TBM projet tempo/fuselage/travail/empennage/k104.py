# k104.py : sur la vue de dessus du 960, releve par colonne : bord arriere du boudin (noir->clair), fente de la profondeur (minimum sombre), bord de fuite (clair->brun)
import numpy as np, sys
from PIL import Image
from k103 import *
A=np.asarray(I,float)
def ech(X,Y):
    p=nat(0,0)+np.multiply.outer(X,u)+np.multiply.outer(Y,v); x,y=p[...,0]-.5,p[...,1]-.5; i,j=np.floor(x).astype(int),np.floor(y).astype(int); s,t=(x-i)[...,None],(y-j)[...,None]
    return (A[j,i]*(1-s)*(1-t)+A[j,i+1]*s*(1-t)+A[j+1,i]*(1-s)*t+A[j+1,i+1]*s*t)
def demi(p,Y,a,b):  # passage a mi-hauteur entre les moyennes de part et d'autre
    m=(Y>=a)&(Y<=b); q=p[m]; z=Y[m]; g=np.convolve(np.gradient(q),np.ones(5)/5,"same"); k=np.argmax(np.abs(g)); lo,hi=q[max(0,k-12):max(1,k-6)].mean(),q[k+6:k+12].mean(); w=(q-lo)/(hi-lo); 
    c=np.where((w[:-1]<.5)&(w[1:]>=.5))[0]; c=c[np.argmin(abs(c-k))] if len(c) else k; return z[c]+(.5-w[c])/(w[c+1]-w[c]+1e-9)*(z[1]-z[0])
R=[]
for lo,hi,ba0,ba1,fe0,fe1,bf0,bf1 in ((36,160,44.6,40.6,81,86.5,102,116),(236,360,37.6,33.6,81.5,69.5,108,91.5)):
    for X0 in np.arange(lo,hi+.1,4):
        s=(X0-lo)/(hi-lo); Y=np.arange(20,125,.1); P=np.stack([ech(np.full_like(Y,X0+d),Y) for d in (-1.5,-.75,0,.75,1.5)]).mean(0); L=P.mean(1); C=P[:,2]-P[:,0]  # bleu-rouge : ciel/avion contre sol brun
        yb=demi(L,Y,ba0+(ba1-ba0)*s-3,ba0+(ba1-ba0)*s+4); f=fe0+(fe1-fe0)*s; m=(Y>f-4)&(Y<f+4); k=np.argmin(L[m]-np.interp(Y[m],[f-4,f+4],[L[np.argmin(abs(Y-f+4))],L[np.argmin(abs(Y-f-4))]])); yf=Y[m][k]; t=bf0+(bf1-bf0)*s; yt=demi(C,Y,t-6,t+6); R.append((X0,yb,yf,yt))
R=np.array(R); __name__=="__main__" and np.save("ref/k104.npy",R)
for r in (R if __name__=="__main__" else ()): print("X %5.0f  boudin %6.2f  fente %6.2f  BF %6.2f   rapport %.3f"%(*r,(r[2]-r[1])/(r[3]-r[1])))

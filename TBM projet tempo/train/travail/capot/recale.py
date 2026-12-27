# similitude (echelle, translation) entre deux captures de la meme photo : correlation des gradients par recherche d'echelle
import sys, numpy as np
from PIL import Image
from scipy.signal import fftconvolve
def G(im):
    a=np.asarray(im.convert("L")).astype(float); gx=np.gradient(a,axis=1); gy=np.gradient(a,axis=0); g=np.hypot(gx,gy); return g
def cale(fa,fb,boite,ech):       # morceau 'boite' (x,y,w,h) de b, cherche dans a
    A=Image.open(fa); B=Image.open(fb).crop((boite[0],boite[1],boite[0]+boite[2],boite[1]+boite[3])); ga=G(A); ga=(ga-ga.mean()); best=None
    E2=None
    for e in ech:
        b=B.resize((max(8,int(round(boite[2]*e))),max(8,int(round(boite[3]*e)))),Image.LANCZOS); gb=G(b); gb=gb-gb.mean(); n=np.sqrt((gb**2).sum())
        if gb.shape[0]>=ga.shape[0] or gb.shape[1]>=ga.shape[1]: continue
        c=fftconvolve(ga,gb[::-1,::-1],mode="valid"); o=np.ones_like(gb); s1=fftconvolve(ga,o,mode="valid"); s2=fftconvolve(ga**2,o,mode="valid"); v=np.sqrt(np.maximum(s2-s1**2/gb.size,1e-9)); r=c/(v*n); i=np.unravel_index(r.argmax(),r.shape)
        if best is None or r.max()>best[0]: best=(float(r.max()),float(e),int(i[1]),int(i[0]))
    return best
if __name__=="__main__":
    fa,fb=sys.argv[1:3]; bo=[int(v) for v in sys.argv[3].split(",")]; e0,e1,n=float(sys.argv[4]),float(sys.argv[5]),int(sys.argv[6])
    b=cale(fa,fb,bo,np.linspace(e0,e1,n)); d=(e1-e0)/n*1.5; b=cale(fa,fb,bo,np.linspace(b[1]-d,b[1]+d,13)); r,e,x,y=b
    print("corr %.3f echelle %.4f : x_a = %.2f + %.4f x_b ; y_a = %.2f + %.4f y_b"%(r,e,x-bo[0]*e,e,y-bo[1]*e,e))

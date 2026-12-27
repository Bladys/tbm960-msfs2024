# recale les captures aopa/*.jpg (echelle 1:1 presumee) sur les vues calees : decalage et echelle par correlation
import sys, numpy as np
sys.path.insert(0, __file__.rsplit("/",1)[0] if "/" in __file__ else ".")
from photo import *
from scipy.signal import fftconvolve
from scipy.ndimage import zoom, gaussian_filter
def gris(im): return im.mean(2) if im.ndim==3 else im
def ncc(A, B):
    """meilleur decalage de B (petit) dans A (grand)."""
    B=B-B.mean(); n=fftconvolve(A,B[::-1,::-1],"valid"); u=np.ones_like(B); s=fftconvolve(A,u,"valid"); s2=fftconvolve(A*A,u,"valid"); d=np.sqrt(np.maximum(s2-s*s/B.size,1e-6)*(B**2).sum()); r=n/d; i=np.unravel_index(r.argmax(),r.shape); return r[i],i
def essai(nom_vue, fichier, boite, echelles):
    V,x0,y0,e=charge(nom_vue); A=np.asarray(Image.open(TR+"/aopa/"+fichier).convert("RGB"),float)
    g=gris(V); b=boite; P=gris(A)[b[1]:b[3],b[0]:b[2]]; best=None
    for s in echelles:                                # s : pixels d'origine par pixel de la capture ; on ramene le morceau a l'echelle de la vue
        Q=zoom(P,s/e,order=1); r,i=ncc(g,Q)
        if best is None or r>best[0]: best=(r,s,i)
    r,s,i=best; X=x0+e*i[1]-s*b[0]; Y=y0+e*i[0]-s*b[1]; print(fichier,"sur",nom_vue,"corr %.4f echelle %.4f  x0 %.1f y0 %.1f"%(r,s,X,Y)); return s,X,Y
if __name__=="__main__":
    E=np.arange(.97,1.04,.0025)
    essai("28kemb","06_qu84w6.jpg",(600,480,1100,900),E)
    essai("28kemb","06_qu84w6.jpg",(200,430,700,780),E)
    essai("7b222a","07_qvp61u.jpg",(480,60,960,380),E)
    essai("7b222a","07_qvp61u.jpg",(300,480,900,750),E)
    essai("28kemb","10_abylut.jpg",(0,560,460,900),E)
    essai("28kemb","09_70ynwe.jpg",(560,560,1000,900),E)
    essai("3l95vt","03_i03yh3.jpg",(200,500,650,850),np.arange(2.4,2.7,.01))
    essai("3l95vt","13_dtf9a4.jpg",(400,700,650,850),np.arange(2.4,2.7,.01)) if 0 else None

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates, gaussian_filter
PH="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/pointage/photos/"
_M={}
def img(n):
    if n not in _M:
        a=np.asarray(Image.open(PH+n+'.jpg').convert('RGB'),float); _M[n]=np.stack([gaussian_filter(a[...,i],.7) for i in range(3)],-1)
    return _M[n]
def affine(n,poly,pas=4,h=5,cote=0,force=None):
    """echantillonne la polyligne guess, cherche le gradient maximal le long de la normale ; cote=+1/-1 impose le bord le plus a l'exterieur (seuil .5 max)"""
    I=img(n); P=np.asarray(poly,float); out=[]
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; S=np.arange(0,s[-1]+1e-6,pas)
    X=np.interp(S,s,P[:,0]); Y=np.interp(S,s,P[:,1])
    for i in range(len(S)):
        a=max(0,i-1); b=min(len(S)-1,i+1); t=np.array([X[b]-X[a],Y[b]-Y[a]]); t/=np.linalg.norm(t); nrm=np.array([t[1],-t[0]])   # normale a gauche du parcours (vers le haut si on va a droite)
        d=np.arange(-h,h+.01,.25); q=np.array([X[i],Y[i]])+d[:,None]*nrm; v=np.stack([map_coordinates(I[...,c],[q[:,1],q[:,0]],order=1) for c in range(3)],1)
        g=np.sqrt((np.gradient(v,d,axis=0)**2).sum(1)); g*=np.exp(-(d/(h*.8))**2) if cote==0 else 1
        if cote==0: k=int(g.argmax())
        else:
            idx=np.where((g>.45*g.max())&(g>=np.roll(g,1))&(g>=np.roll(g,-1)))[0]; k=int(idx.max() if cote>0 else idx.min())
        k0,k1=max(0,k-3),min(len(d),k+4); w=g[k0:k1]**2; D=(w*d[k0:k1]).sum()/w.sum(); out.append((X[i]+D*nrm[0],Y[i]+D*nrm[1],D,g[k]))
    return np.array(out)

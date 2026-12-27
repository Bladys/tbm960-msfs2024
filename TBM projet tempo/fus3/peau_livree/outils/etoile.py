"""Forme du repere jaune du cone : etoile, fleche, goutte ou losange ? On dessine chaque forme, on la floute comme la photo de N14NX et on garde le meilleur calage."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ND, optimize as O
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
a=np.asarray(Image.open(W+"relecture_fus/travail_arriere/z1_conge.jpg").convert("RGB").crop((596,776,644,834)),float); g=a[...,0]*.5+a[...,1]*.5; f=np.median(np.r_[g[:4].ravel(),g[-4:].ravel()]); g=np.clip((g-f)/(np.percentile(g,99.3)-f),0,1.1)
E1=[(0,.275),(.055,.135),(.195,.045),(.115,-.06),(.125,-.25),(0,-.17)]; F=dict(
 etoile=E1+[(-x,y) for x,y in E1[4:0:-1]],
 fleche=[(0,.27),(.19,-.02),(.10,-.02),(.10,-.25),(-.10,-.25),(-.10,-.02),(-.19,-.02)],
 goutte=[(0,.27)]+[(.175*np.sin(t),-.08-.17*np.cos(t)) for t in np.linspace(1.9,-1.9,25)],
 losange=[(0,.27),(.18,.01),(0,-.25),(-.18,.01)],
 obus=[(0,.27),(.19,-.0),(.14,-.25),(-.14,-.25),(-.19,-.0)])
n=8
def im(P,p):
    cx,cy,sx,sy,r,s=p; P=np.array(P); c,q=np.cos(r),np.sin(r); X=cx+sx*P[:,0]*c-sy*P[:,1]*q*0+sy*P[:,1]*q; Y=cy-(sy*P[:,1]*c-sx*P[:,0]*q); i=Image.new("L",(g.shape[1]*n,g.shape[0]*n),0); ImageDraw.Draw(i).polygon([(float(x)*n,float(y)*n) for x,y in zip(X,Y)],fill=255); v=np.asarray(i,float)/255; v=v.reshape(g.shape[0],n,g.shape[1],n).mean((1,3)); return ND.gaussian_filter(v,abs(s)+.2)
for k,P in F.items():
    def e(p): v=im(P,p); A=np.c_[v.ravel(),np.ones(v.size)]; q=np.linalg.lstsq(A,g.ravel(),rcond=None)[0]; return ((A@q-g.ravel())**2).sum()
    m=None
    for s0 in (1.5,2.5):
        for r0 in (0,.2):
            r=O.minimize(e,[g.shape[1]/2,g.shape[0]/2,45,45,r0,s0],method="Nelder-Mead",options=dict(maxiter=900,xatol=.01,fatol=1e-4)); m=r if m is None or r.fun<m.fun else m
    print("%-8s residu %.3f  largeur %.1f px hauteur %.1f px  angle %.1f deg flou %.2f"%(k,m.fun,m.x[2]*np.ptp(np.array(P)[:,0]),m.x[3]*np.ptp(np.array(P)[:,1]),np.degrees(m.x[4]),m.x[5]))
print("-- fleche libre")
def fl(h,w): return [(0,.27),(.19,.27-.52*h),(.19*w,.27-.52*h),(.19*w,-.25),(-.19*w,-.25),(-.19*w,.27-.52*h),(-.19,.27-.52*h)]
def e2(p):
    h,w=np.clip(p[6:],.15,.98); v=im(fl(h,w),p[:6]); A=np.c_[v.ravel(),np.ones(v.size)]; q=np.linalg.lstsq(A,g.ravel(),rcond=None)[0]; return ((A@q-g.ravel())**2).sum()
m=None
for h0,w0 in ((.55,.55),(.75,.4),(.4,.7)):
    r=O.minimize(e2,[g.shape[1]/2,g.shape[0]/2,45,45,.2,1.6,h0,w0],method="Nelder-Mead",options=dict(maxiter=2500,xatol=.01,fatol=1e-4)); m=r if m is None or r.fun<m.fun else m
    print("tete %.2f fut %.2f residu %.3f largeur %.1f hauteur %.1f angle %.1f flou %.2f"%(*np.clip(r.x[6:],.15,.98),r.fun,r.x[2]*.38,r.x[3]*.52,np.degrees(r.x[4]),r.x[5]))

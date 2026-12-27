# k117.py : largeur apparente de la bande noire du boudin sur la vue g26, photo et rendu (floute au grain de la photo), mesuree perpendiculairement au bord d'attaque
import numpy as np
from k114 import *
from PIL import ImageFilter
def larg(F,p,n,dark=None):
    t=np.arange(-8,14,.05); q=p+t[:,None]*n; u=np.array([-n[1],n[0]]); f=np.mean([F(*(q+d*u).T) for d in np.linspace(-3,3,13)],0); i=np.argmin(np.where((t>-3)&(t<7),f,1e9)); m=f[i]; h1=f[(t>t[i]-7)&(t<t[i]-4)].mean() if (t[i]-7)>-8 else f[:20].mean(); h2=f[(t>t[i]+6)&(t<t[i]+8)].mean(); 
    a=np.where((t<t[i])&(f>(m+h1)/2))[0]; b=np.where((t>t[i])&(f>(m+h2)/2))[0]; return t[a[-1]] if len(a) else np.nan, t[b[0]] if len(b) else np.nan, m,h1,h2
PH=lambda x,y: bil(I["g26"],x,y)
def RE(v):
    q=J["vues"][v]; x0,y0=q["x0"]+J["cameras"]["g26"]["pp"][0],q["y0"]+J["cameras"]["g26"]["pp"][1]; im=Image.open("vues/r_%s.png"%v).convert("L"); k=im.width/q["w"]; A=np.asarray(im.filter(ImageFilter.GaussianBlur(.65*k)),float); return lambda x,y: bil(A,(x-x0)*k,(y-y0)*k)
for s,v in ((1,"g26_g"),(-1,"g26_d")):
    R=RE(v); pt=lambda x:pr("g26",np.array([[s*x,float(E.yba_plan(x)),float(E.ba_plan(x))]]))[0]; d=pt(80)-pt(30); d/=np.linalg.norm(d); n=np.array([-d[1],d[0]]); w=pr("g26",np.array([[s*50,float(E.y_plan(50,-370,1)),-370.]]))[0]-pt(50); n=n*np.sign(n@w); e=(pr("g26",np.array([[s*50,float(E.y_plan(50,-357.,1)),-357.]]))-pr("g26",np.array([[s*50,float(E.y_plan(50,-358.,1)),-358.]])))[0]; print("cote",s,"px par in de corde, perpendiculaire au bord : %.2f"%abs(e@n))
    for x in (20,30,40,50,60,70,80,86):
        a=larg(PH,pt(x),n); b=larg(R,pt(x),n); print("  x %2d photo bord avant %+.2f arriere %+.2f largeur %.2f (noir %.0f fond %.0f clair %.0f) | rendu avant %+.2f arriere %+.2f largeur %.2f (noir %.0f)"%(x,a[0],a[1],a[1]-a[0],a[2],a[3],a[4],b[0],b[1],b[1]-b[0],b[2]))

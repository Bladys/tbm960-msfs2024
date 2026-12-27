# mes cadrages dans les pixels de la photo d'origine : face (tout le phare), support (pattes, bras, plaque)
from repere import *
import json
def boite(P,m=.04):
    q=pxL(P); a,b=q.min(0),q.max(0); d=(b-a).max()*m; return a-d,b+d
t=np.radians(np.arange(0,360,5)); V={}
a,b=boite(np.stack([2.45*np.cos(t),2.45*np.sin(t),0*t],1)); V["face"]=dict(photo="aopa",x0=float(a[0]),y0=float(a[1]),w=float(b[0]-a[0]),h=float(b[1]-a[1]))
q=px([(-.75,18.9,2.9),(2.75,18.9,2.9),(-.75,15.9,2.9),(2.75,15.9,2.9)]); a,b=q.min(0),q.max(0); V["support"]=dict(photo="aopa",x0=float(a[0]),y0=float(a[1]),w=float(b[0]-a[0]),h=float(b[1]-a[1]))
q=px([(-3.2,24.5,2.9),(5.2,24.5,2.9),(-3.2,14.5,2.9),(5.2,14.5,2.9)]); a,b=q.min(0),q.max(0); V["large"]=dict(photo="aopa",x0=float(a[0]),y0=float(a[1]),w=float(b[0]-a[0]),h=float(b[1]-a[1]))
json.dump(V,open("mes_vues.json","w"),indent=1); print(json.dumps(V,indent=1))

# position, dans le repere C du phare (MC du module), de la lame gauche, de la plaquette et du fil droit
from repere import *
import compare_sup as CS
from scipy.ndimage import gaussian_filter1d
i_=math.radians(K.PHARE_INCL); _GK=np.stack([[1,0,0],[0,math.cos(i_),math.sin(i_)],[0,-math.sin(i_),math.cos(i_)]],1); BK=_GK@base(.113,.015,0.0); OK_=np.array(K.PHARE_T)+_GK@np.array([-.030,.084,0.0])
def dans_C(q,z): P=sur_plan(np.atleast_2d(q),OK_+BK@np.array([0,0,z]),BK[:,2]); return (P-OK_)@BK
v=CS.MV["support"]
def ligne(p0,p1,n=600): t=np.linspace(0,1,n)[:,None]; return np.array(p0)+(np.array(p1)-np.array(p0))*t
def px_C(P): P=np.atleast_2d(np.asarray(P,float)); return px(OK_+P@BK.T)
# profils horizontaux a plusieurs hauteurs : bords de l'equerre gauche, de la lame, de la bande noire
for z in (-1.040,-1.215):
    print("--- plan MC z =",z)
    for y in (-2.05,-2.10,-2.15,-2.20,-2.25,-2.30):
        a,b=px_C([[-.98,y,z],[-.30,y,z]]); q=ligne(a,b); c=np.mean([CS.photo(q,(s,)).mean(1) for s in ("07","7b","3l")],0); X=dans_C(q,z)[:,0]; g=np.gradient(gaussian_filter1d(c,6)); k=[i for i in range(4,len(g)-4) if abs(g[i])==abs(g[i-4:i+5]).max() and abs(g[i])>.55]
        print("y %.2f : "%y+"  ".join("%s%.3f"%("+" if g[i]>0 else "-",X[i]) for i in k), "| niveaux", " ".join("%d"%c[int((x+.98)/.68*599)] for x in (-.90,-.80,-.74,-.71,-.68,-.65,-.62,-.59,-.56,-.52,-.48,-.44,-.40)))
# barrette : bouts et hauteur, a la profondeur de sa face avant
z=-1.215
for x in (.10,.20,.30,.36,.42):
    a,b=px_C([[x,-2.62,z],[x,-2.20,z]]); q=ligne(a,b); c=np.mean([CS.photo(q,(s,)).mean(1) for s in ("07","7b","3l")],0); Y=dans_C(q,z)[:,1]; g=np.gradient(gaussian_filter1d(c,6)); k=[i for i in range(4,len(g)-4) if abs(g[i])==abs(g[i-4:i+5]).max() and abs(g[i])>.55]; print("x %.2f : "%x+"  ".join("%s%.3f"%("+" if g[i]>0 else "-",Y[i]) for i in k))
for y in (-2.40,-2.42,-2.44):
    a,b=px_C([[.25,y,z],[.62,y,z]]); q=ligne(a,b); c=np.mean([CS.photo(q,(s,)).mean(1) for s in ("07","7b","3l")],0); X=dans_C(q,z)[:,0]; g=np.gradient(gaussian_filter1d(c,6)); k=[i for i in range(4,len(g)-4) if abs(g[i])==abs(g[i-4:i+5]).max() and abs(g[i])>.55]; print("bout, y %.2f : "%y+"  ".join("%s%.3f"%("+" if g[i]>0 else "-",X[i]) for i in k))
# fil droit
z=-1.50
for y in (-2.02,-2.06,-2.10,-2.14,-2.18,-2.22,-2.26,-2.30,-2.34,-2.38):
    a,b=px_C([[.36,y,z],[.66,y,z]]); q=ligne(a,b); c=np.mean([CS.photo(q,(s,)).mean(1) for s in ("07","7b","3l")],0); X=dans_C(q,z)[:,0]; g=np.gradient(gaussian_filter1d(c,6)); k=[i for i in range(4,len(g)-4) if abs(g[i])==abs(g[i-4:i+5]).max() and abs(g[i])>.35]; print("fil, y %.2f : "%y+"  ".join("%s%.3f"%("+" if g[i]>0 else "-",X[i]) for i in k))
print("module : plaquette y (C) dessous", )

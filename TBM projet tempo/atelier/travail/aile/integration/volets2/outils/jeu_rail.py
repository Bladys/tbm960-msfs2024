"""jeu entre la face EXTERIEURE des coques mobiles et le bas des rails (t = +-7), volet a plusieurs angles : distance verticale (h) et laterale ; il faut plus de 2,4 mm d'epaisseur"""
import sys, math; sys.dont_write_bytecode=True
W0="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0]=[W0+"commun",W0+"aile"]
import numpy as np, mouv_aile_mecavolet as V
from scipy.spatial import cKDTree
np.set_printoptions(suppress=True,precision=1,linewidth=230)
def dense(P,n=5):
    a=np.linspace(0,1,n,endpoint=False); L=[]
    for i in range(P.shape[0]-1):
        for j in range(P.shape[1]-1):
            for u in a:
                for v in a: L.append(P[i,j]*(1-u)*(1-v)+P[i+1,j]*u*(1-v)+P[i,j+1]*(1-u)*v+P[i+1,j+1]*u*v)
    return np.array(L)
for k,R in (("I",V.RI),("C",V.RC),("E",V.RE)):
    E=dense(V.coque(k,"mobile"),6); T=cKDTree(E); C=np.array([q[:2] for q in R["contour"]]); D=np.concatenate([np.linspace(a,b,12,endpoint=False) for a,b in zip(C,np.roll(C,-1,0))]); r=[]
    for ang in (0,.35,.7,1.5,3,6,10,20,34):
        th=-math.radians(ang); X=[]      # le rail vu du volet : recule de ang
        for t in (-7,-3.5,0,3.5,7): f=np.arctan2(D[:,0],D[:,1])+th; q=np.hypot(D[:,0],D[:,1]); X.append(np.stack([q*np.sin(f),q*np.cos(f),np.full(len(D),float(t))],1))
        X=np.concatenate(X); X=X[X[:,0]>-1]; d,i=T.query(X); m=int(d.argmin()); print(k,"angle %4.1f"%ang,"distance mini a la face exterieure %.2f mm"%d[m],"au point du rail (repere du volet)",X[m],"coque",E[i[m]])

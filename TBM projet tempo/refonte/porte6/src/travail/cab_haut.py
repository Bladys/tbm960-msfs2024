# ce que voit un rayon lance vers le haut depuis la cabine et la soute : hauteur, e devant S, matiere
import sys, numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/exterieur/travail",T+"refonte/porte6/src"]; sys.argv=sys.argv[:1]
from rendu import Modele
import peau as K
D=T+"cockpit_d/integration/final/projet/model/"; TR=[];NM=[]
for m in ("CABINE","COCKPIT","PORTES"):
    d=Modele(D+"TBM960_%s_LOD0.gltf"%m)
    for n,(i,k),ma,X,I in d.morceaux(None):
        P=(X/.0254)[np.asarray(I).reshape(-1,3)]; P=P[(P[:,:,2].min(1)<-160)&(P[:,:,1].max(1)>15)]; TR.append(P); NM+=[n+"/"+ma.get("name","")[7:]]*len(P)
P=np.concatenate(TR); NM=np.array(NM)
A,B,C=P[:,0],P[:,1],P[:,2]
for a in (-172,-190,-215,-235,-239,-241,-243,-246,-252,-258):
    for x in (0,6.6,8.6,10.5,-10.5,14):
        o=np.array([x+.013,10.,a+.017]); v=np.array([0,1.,0]); e1,e2=B-A,C-A; h=np.cross(v,e2); det=(e1*h).sum(1); ok=np.abs(det)>1e-9; f=1/np.where(ok,det,1); s=o-A; u=f*(s*h).sum(1); q=np.cross(s,e1); w=f*(q@v); t=f*(e2*q).sum(1); g=ok&(u>=0)&(w>=0)&(u+w<=1)&(t>0)&((np.cross(e1,e2)@v)<0)
        if g.any(): i=np.flatnonzero(g)[t[g].argmin()]; y=10+t[i]; qq,e=K.vers_carte([[x,y,a]]); print("a %5d x %5.1f  y %6.2f  e %6.1f mm  %s"%(a,x,y,e[0],NM[i]))
        else: print("a %5d x %5.1f  rien"%(a,x))

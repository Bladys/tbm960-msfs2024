# k44.py : position des vis du capot de guignol sur le dessous de la profondeur (N2PD de profil, RIAT), gouverne ramenée au neutre
import numpy as np
from sansblender import E
from k39 import cam,J
c=lambda t: np.array([t,float(E.milieu_plan(t,E.axe_prof(t))),float(E.axe_prof(t))])
o=c(44.5); w=c(90.)-c(40.); w/=np.linalg.norm(w)
def rot(v,deg):
    t=np.radians(deg); v=np.asarray(v,float); return v*np.cos(t)+np.cross(w,v)*np.sin(t)+w*(w@v)*(1-np.cos(t))
def coupe(n,uv,etat,k=1.0):
    C=J[n]; R=np.array(C["R"]); pos=np.array(C["pos"]); f=C["f"]; d=np.array([(uv[0]/k-C["w"]/2)/f,(uv[1]/k-C["h"]/2)/f,1.])@R; best=None
    s=1 if rot([0,0,-1.0],1)[1]>0 else -1        # signe : + = bord de fuite vers le haut
    p=o+rot(pos-o,-s*etat); d=rot(d,-s*etat); lo=None; T=np.linspace(20,900,20000); P=p+T[:,None]*d; g=P[:,1]-E.y_plan(np.clip(P[:,0],6,97),P[:,2],-1); m=(P[:,0]>30)&(P[:,0]<55)&(P[:,2]<-380)&(P[:,2]>-396); i=np.where(m[:-1]&(np.sign(g[:-1])!=np.sign(g[1:])))[0]
    q=P[i[0]] if len(i) else None; return q
from PIL import Image
for n,f,pts,et in (("p2","n2pd_4210_3840.jpg",{"avant":(3040+505/11.875,1215+217/11.875),"arriere":(3040+840/11.875,1215+128/11.875),"pointe carenage":(3040+610/11.875,1215+215/11.875)},-10),("ri","riat19_orig.jpg",{"avant":(4995+(1095-954)/10.556,1945+395/10.556),"arriere":(4995+(1450-954)/10.556,1945+190/10.556),"pointe":(4995+(1150-954)/10.556,1945+355/10.556)},-5.0)):
    im=Image.open("../../recherche/empennage/photos/"+f); k=im.size[0]/J[n]["w"]
    for nom,uv in pts.items():
        q=coupe(n,uv,et,k)
        if q is None: print(n,nom,"rate"); continue
        print("%s %-16s x %.2f y %.2f a %.2f   repere carenage: x %.2f a' %.2f"%(n,nom,*q,q[0],q[2]-.0609*(q[0]-42.32)))
print("modele : vis arriere (44.58,-390.47) ; pointe de bride (42.32,-384.75) ; pointe du carenage (42.34,-385.72)")

# pieces qui depassent de S (e > 0,5 mm) dans la zone cabine (a < -150), sieges exclus ; et garniture d'entourage de porte cabine : e selon l'ecart a la courbe
import sys, numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/exterieur/travail",T+"refonte/porte6/src"]; sys.argv=sys.argv[:1]
from rendu import Modele
import peau as K
D=T+"cockpit_d/integration/final/projet/model/"; ro=np.random.default_rng(0)
for m in ("FUSELAGE","PORTES","CABINE","COCKPIT"):
    d=Modele(D+"TBM960_%s_LOD0.gltf"%m)
    for n,(i,k),ma,X,I in d.morceaux(None):
        nm=ma.get("name","")
        if "SIEGE" in nm or n.startswith(("SIE_","VOL_")) or "COLL" in nm or "CLIC" in nm: continue
        P=(X/.0254)[np.asarray(I).reshape(-1,3)]; c=P.mean(1); P=P[(c[:,2]<-150)&(c[:,2]>-262)]
        if len(P)<2: continue
        g=ro.dirichlet((1,1,1),2); Q=np.concatenate([P.reshape(-1,3),np.einsum("ij,tjk->tik",g,P).reshape(-1,3)]); Q=Q[np.abs(Q[:,1])<40]
        if len(Q)>9000: Q=Q[ro.choice(len(Q),9000,False)]
        q,e=K.vers_carte(Q); f=(e>.5)&(e<120)
        if f.sum()>3:
            R=Q[f]; print("%-9s %-24s %-36s %5.1f%% devant S ; e max %6.1f ; |x| %5.1f..%5.1f x>0 %3d%% y %5.1f..%5.1f a %7.1f..%7.1f"%(m,n[:24],nm[7:],100*f.mean(),np.percentile(e[f],98),np.abs(R[:,0]).min(),np.abs(R[:,0]).max(),100*(R[:,0]>0).mean(),R[:,1].min(),R[:,1].max(),R[:,2].min(),R[:,2].max()))

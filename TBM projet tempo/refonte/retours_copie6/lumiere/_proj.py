import sys,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/exterieur/travail"); sys.argv=sys.argv[:1]
import rendu; from rendu import Scene,regarde; PR=T+"cockpit_d/integration/final/projet/"; rendu.PROJET=PR
S=Scene(["COCKPIT"],{},livree=None,niveau=0,dossier=PR+"model"); o=np.array((.32,.566,-3.62)); 
for d in ((0,-.15,1),(1,-.2,0)):
    K=np.asarray(regarde(tuple(o),tuple(o+np.array(d,float)),1.0),float); print("K",np.round(K,4)); W=520; I,u,v,z=S.lance(S.C==0,K,W,W); ok=I>=0; y,x=np.nonzero(ok); t=I[ok]; Po=(np.c_[1-u[ok]-v[ok],u[ok],v[ok]][...,None]*S.P[t].reshape(-1,3,3)).sum(1); D=Po-o; fw,r=K[3:6],K[6:9]; h=np.cross(r,fw); zz=D@fw
    sx=(x+.5)/W*2-1; sy=1-(y+.5)/W*2; g=np.abs(sx)>.3; k=np.abs(sy)>.3
    print("z/profondeur",np.quantile(z[ok]/zz,(.01,.5,.99)),"z/distance",np.quantile(z[ok]/np.linalg.norm(D,axis=1),(.01,.5,.99)),"tan x/sx",np.quantile(((D@r)/zz/sx)[g],(.01,.5,.99)),"tan y/sy",np.quantile(((D@h)/zz/sy)[k],(.01,.5,.99)),"|fw|,|r|",np.linalg.norm(fw),np.linalg.norm(r))

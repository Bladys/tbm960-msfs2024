import sys,numpy as np; Q="H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/porte/"; sys.path[:0]=[Q+"src6"]
import pieces6_prise as PR,pieces6_porte as PO,peau as K
D=PR.etiquette_prise(); o,n,x=(np.array(D[k]) for k in("o","n","x")); y=np.cross(n,x); m=np.load(Q+"w/mod.npz",allow_pickle=True)["pieces"]
V=[p["P"].reshape(-1,3)/.0254 for p in m if "VOYANTS_BAGUES" in p["nom"]]; V=np.concatenate(V); V=V[np.linalg.norm(V-o,axis=1)<4]; a,b=(V-o)@x*25.4,(V-o)@y*25.4
h=D["h"]*25.4/2; print("bague : x",a.min().round(1),a.max().round(1),"y",b.min().round(1),b.max().round(1)," plaque x +-30, haut",round(h,1))
b0=-h+9; R=PR.contour(); 
for t in np.linspace(b0,h,6):
    p=o+y*t/25.4-x*0; q=K.vers_carte(np.array([o+y*t/25.4+x*30/25.4*s for s in(-1,1)]))[0]; print(round(t),"bord plaque -> glace, porte mm",R.proche(q)[1].round(1),K.C("porte_pilote").proche(q)[1].round(1))

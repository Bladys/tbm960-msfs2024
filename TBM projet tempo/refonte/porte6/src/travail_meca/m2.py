import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]; import numpy as np, peau as K, cotes_fuselage as F, mouv_fus_porte_pilote as MV
import tolerie as TO
KA,C0=F.contour("pilote"); X=KA.point(C0,0.0); q,e=K.vers_carte(X,"X"); print("ecart peau X mm",e.min(),e.max()); v=K.verre("porte_pilote"); print("ecart contour",np.percentile(v.proche(q)[1],[0,50,100])); c=K.C("porte_pilote")
CF=TO.serre(C0,.2,.2); LS=TO.longueur(CF); print("TOUR",LS[-1])
l=np.arange(0,2911,100.); P=K.exterieur(c.a(l)); qo=KA.de_points(P); s=LS[((qo[:,None]-CF)**2).sum(2).argmin(1)]
E=K.exterieur(v.a(v.proche(c.a(l))[0]))
for a in zip(l,s,E): print("l %5.0f s %6.1f  tole x%6.2f y%6.2f a%7.2f"%(a[0],a[1],*a[2]))
for n,p in MV.PENES.items():
    o,y=MV.axe_pene(p); M=np.stack([np.array(p[k]) for k in"xn"]); z=np.array(p["n"]);x=np.array(p["x"]);Y=np.cross(z,x); pt=np.array(p["p"]); b=pt+x*p["bout"][0]+Y*p["y"]+z*p["bout"][1]
    for nom,W in(("p",pt),("pivot",o),("bout",b)):
        q,e=K.vers_carte(W[None]); lc,d=c.proche(q); lv,dv=v.proche(K.vers_carte(W[None],"X")[0]); print(n,nom,W.round(2),"l %.0f  prof sous S %.1f  dist C %.1f  dist tole %.1f  ep %.1f"%(lc[0],-e[0],d[0],dv[0],K.epaisseur(q)[0]))

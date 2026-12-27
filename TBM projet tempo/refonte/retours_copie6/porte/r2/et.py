import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src")
import numpy as np, peau as K, pieces6_prise as PR, pieces6_porte as M
E=np.array([.32,.566,-3.62])/.0254; T="H:/TBM 980/TBM 960/TBM projet tempo/refonte/"; L=[]
for r in(0.,.85): 
    PR.REDRESSE=r; d=PR.etiquette_prise(); o,z,x=(np.array(d[k]) for k in "onx"); y=np.cross(z,x); up=y if y[1]>0 else -y
    v=o-E; f=v/np.linalg.norm(v); R=np.cross(f,[0,1,0]); R/=np.linalg.norm(R); U=np.cross(R,f)
    pr=lambda p:np.array([(p-E)@R/((p-E)@f),(p-E)@U/((p-E)@f)])
    a=pr(o+x*.5)-pr(o-x*.5); b=pr(o+up*.5)-pr(o-up*.5); print("redresse",r,"ligne vue a",round(float(np.degrees(np.arctan2(a[1],a[0]))),1),"deg ; montants de lettres a",round(float(np.degrees(np.arctan2(b[1],b[0]))),1),"deg")
    C=[o+sx*x*d["l"]/2+sy*up*d["h"]/2 for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]; c=PR.contour(); cc=c.proche(K.vers_carte(np.array(C))[0])[1]; p=K.C("porte_pilote").proche(K.vers_carte(np.array(C))[0])[1]; print("  coins : distance au bord de l'ouverture",np.round(cc,1),"au bord de porte",np.round(p,1),"x,l",d["l"]*25.4,d["h"]*25.4)
    for v_ in M.places_voyants()[:3]: print("   voyant a",np.round(np.linalg.norm(K.point(v_[0])[0]-o)*25.4,1),"mm du centre")

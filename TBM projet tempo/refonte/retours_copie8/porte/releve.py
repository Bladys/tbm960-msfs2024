# releve.py : pixels des photos (p14 = w1, N964BL = w2) projetes sur notre porte (module.npz) -> pouces H (x, y, a) et (l, d) mm sur vitre_porte
import sys, json, numpy as np; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]; D="refonte/retours_copie8/porte/"; d=np.load(D+"module.npz"); no=d["noms"].astype(str); g=np.isin(d["O"],[i for i,n in enumerate(no) if n in ("PP_GARNITURE_HAUT","PP_GARNITURE_BAS","PP_JOINT_GLACE")]); P=d["P"][g].astype(float)
def rot(r): t=np.linalg.norm(r)+1e-12; k=r/t; X=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*X+(1-np.cos(t))*X@X
def tir(w,px,py):
    R=rot(w[:3]); o=w[3:6]; v=R.T@np.array([(px-w[7])/w[6],(py-w[8])/w[6],1.]); e1,e2=P[:,1]-P[:,0],P[:,2]-P[:,0]; h=np.cross(v,e2); q=(e1*h).sum(1); q=np.where(abs(q)<1e-12,1e-12,q); s=o-P[:,0]; u=(s*h).sum(1)/q; k=np.cross(s,e1); m=(k*v).sum(1)/q; t=(e2*k).sum(1)/q; ok=(u>=-1e-6)&(m>=-1e-6)&(u+m<=1+1e-6)&(t>1)
    return o+v*t[ok].min() if ok.any() else np.full(3,np.nan)
import peau as K; c=K.C("vitre_porte")
w1=np.load(D+"cale3_0.npy"); w2=np.load(D+"cale964_0.npy"); z1=lambda X,Y:(300+X/1.7,620+Y/1.7); z2=lambda X,Y:(X/1.4255,1150+Y/1.4255); z3=lambda X,Y:(330+X/1.1471,250+Y/1.1471)
S={"fente_coin":(w1,z1,[(541,880),(540,920),(530,975),(512,1030),(487,1080)]),
"bande_p14 bas arriere":(w1,z2,[(3,122),(50,155),(250,160),(440,165)]),"bande_p14 biseau+bas avant":(w1,z2,[(497,201),(680,201),(858,201)]),"bande_p14 dessus":(w1,z2,[(250,133),(530,148),(740,157),(825,178)]),
"bande_N964 bas arriere":(w2,z3,[(33,360),(75,380),(320,286),(560,193)]),"bande_N964 bas avant":(w2,z3,[(605,222),(765,152),(925,82)]),"bande_N964 dessus":(w2,z3,[(870,52),(700,110),(400,222),(100,335)]),
"prise fente":(w1,z1,[(140,185),(163,200),(180,265),(205,325),(238,385)]),"prise creux dehors":(w1,z1,[(160,145),(300,150),(335,260),(385,350),(430,420)]),"prise creux dedans":(w1,z1,[(195,240),(290,238),(330,330),(400,420)])}
for n,(w,z,L) in S.items():
    print(n)
    for X,Y in L:
        p=tir(w,*z(X,Y)); q,e=K.vers_carte(p[None]) if np.isfinite(p).all() else (None,None); l,dd=c.proche(q) if q is not None else ([np.nan],[np.nan]); print("   (%d,%d) x %.2f y %.2f a %.2f | l %.0f d %.1f mm"%(X,Y,*p,l[0],dd[0]))

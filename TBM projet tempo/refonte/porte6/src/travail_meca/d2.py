import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]; sys.dont_write_bytecode=True
import numpy as np, pieces6_mecanisme as Z, mouvement_fus as KM; from mathutils.bvhtree import BVHTree
z=np.load(T+"refonte/porte6/src/travail_meca/voisins.npz"); AR={}
for k in z.files:
    n,g,m=k.split("|")
    if n in("PP_POCHES","PP_BRAS","PP_BRAS_NEZ","PP_BRAS_PLAQUES","PP_BOSSAGES","PEAU_AV_G","PP_PEAU","PP_POCHES_VIS"): c=z[k].reshape(-1,3).astype(float); AR[n]=(g,c,np.arange(len(c)).reshape(-1,3).tolist())
print({k:v[0] for k,v in AR.items()}); ap=lambda m,p:(np.c_[p,np.ones(len(p))]@m.T)[:,:3]; TT=[0,.14,.2,.25,.3,.35,.4,.45,.5,.55,.6,.66]; TE={}
for t in TT: M=KM.etat(pilote=t); TE[t]=(M["PORTE_PILOTE"],{n:BVHTree.FromPolygons((ap(M[g],c) if g in M else c).tolist(),f) for n,(g,c,f) in AR.items()})
A0,B0=np.array([23.60,-4.03,-116.66]),np.array([23.45,-4.0,-117.43]); G=Z.TR_.M(2478.,12.)
e=lambda y,zz:(Z.TR_.p(2478.,12.)[0]*0+A0+G[:3,1]*y/25.4+G[:3,2]*zz/25.4, )[0]
f_=lambda y,zz:B0+G[:3,1]*y/25.4+G[:3,2]*zz/25.4
for nom,A,B in [("A y%+d z%+d  B y%+d"%(a,zz,b),e(a,zz),f_(b,0)) for a in (0,4,8) for zz in (-3,0,4) for b in (4,8,12)]:
    R=[]; ys=[]; l,u=Z.TR_.pied(B,2420,2540); Gi=np.linalg.inv(Z.TR_.M(l,u))
    for t in TT:
        P,arb=TE[t]; b=ap(P,B[None])[0]; q=A+(b-A)*np.linspace(0,1,60)[:,None]
        for n,a in arb.items():
            d=[(a.find_nearest(x.tolist())[3] or 9)*25.4 for x in q]; R.append((min(d),n,t))
        a_,b_=ap(Gi@np.linalg.inv(P),np.array([A,b]))*25.4; f=(0-a_[2])/(b_[2]-a_[2]); ys.append(u+(a_+(b_-a_)*f)[1])
    R.sort(); print(nom,"| plus pres",[(round(a,1),n,t) for a,n,t in R[:3]],"| fente u %.1f..%.1f / %.1f"%(min(ys),max(ys),Z.TR_.w(l)))

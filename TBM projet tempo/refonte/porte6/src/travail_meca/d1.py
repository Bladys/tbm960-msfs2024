import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]; sys.dont_write_bytecode=True
import numpy as np, pieces6_mecanisme as Z, mouvement_fus as KM
Z.applique_mouvement(); A,B=[np.array(v,float) for v in Z.MV.TIGE]; l,u=Z.Q_TIGE; G=Z.TR_.M(l,u); Gi=np.linalg.inv(G)
for t in np.linspace(.14,.66,19):
    M=KM.etat(pilote=float(t)); P=M["PORTE_PILOTE"]; C=M["PP_CORDON_BAS"]; ap=lambda m,p:(m@[*p,1])[:3]; R=Gi@np.linalg.inv(P)@C; a,b=ap(R,A)*25.4,ap(R,B)*25.4; r=[]
    for z in (0,-7): f=(z-a[2])/(b[2]-a[2]) if abs(b[2]-a[2])>1e-6 else 9; q=a+(b-a)*f; r+=[q[0],q[1]]
    print("t %.2f A %s B %s traverse z0 (%.1f %.1f) z-7 (%.1f %.1f)"%(t,a.round(1),b.round(1),*r))

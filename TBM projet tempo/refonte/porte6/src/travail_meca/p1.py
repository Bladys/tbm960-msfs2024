import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]; sys.dont_write_bytecode=True
import numpy as np, pieces6_mecanisme as Z
for l in list(range(0,2911,150))+[2178,2300,2478,2560,2600,2624,2650]: print(l,"tranche %.1f clair %.1f noir %.1f  h0 %.1f D0 %.1f"%(Z.TR_.w(l),Z.CL.w(l),Z.BN.w(l),Z.h0(l),Z.D0(l)))
for n,P in(("tigeA",Z.MV.TIGE[0]),("tigeB",Z.MV.TIGE[1]),("corA",Z.MV.CORDON[0]),("corB",Z.MV.CORDON[1])):
    for nn,N in(("tr",Z.TR_),("cl",Z.CL),("bn",Z.BN)): q=N.pied(np.array(P),2380,2720); d=(np.array(P)-N.p(*q)[0])*25.4; print(n,nn,[round(v) for v in q],"hauteur devant la face %.1f  ecart %.1f"%(d@N.n(*q)[0],np.linalg.norm(d)))

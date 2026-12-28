import sys, numpy as np; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]
import pieces6_prise as PR; np.set_printoptions(precision=2,suppress=True)
S=PR.Creux(1); print("k",S.k)
for t in (-60,-20,10,50,90,130,170,220):
    T=np.array([float(t)]); W=S.large(S.l_(T))[0]; a=S.nu(T,np.array([4.]))[0][0]; m=S.nu(T,np.array([W/2])); b=S.nu(T,np.array([W-3]))[0][0]; n=m[1][0]
    r=[]
    for X,Z in ((-8,-139),(-8,-150),(12.6,-142.5)):
        r.append(m[0][0][1]-((X-m[0][0][0])*n[0]+(Z-m[0][0][2])*n[2])/n[1])
    print("t %4d large %.0f mm  pli"%(t,W),a,"glace",b,"normale",n,"| oeil dans le plan de l'ebrasement a y =",np.round(r,1),"pour x,a = (-8,-139) (-8,-150) (12.6,-142.5)")

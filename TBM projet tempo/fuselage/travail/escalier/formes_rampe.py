import json, sys; sys.path.insert(0,".")
import numpy as np, rampe7 as Q
A0,PSI,X0=-197.06,3.64,24.2
def H(p,z=0.):
    c,s=np.cos(np.radians(PSI)),np.sin(np.radians(PSI)); return [float(X0+(p[0]-X0)*c+z*s),float(p[1]),float(A0+(p[0]-X0)*s-z*c)]
def formes(q):
    P,S,K,I,b=Q.lire(q); S2,k,h2,L1,L2=Q.range_(P,S,K,I,b); r=lambda X:Q.rot(X,P,-b); J={}
    J["tube"]=[H(r(Q.A0+s*Q.T))+[.5] for s in np.linspace(0,19.8,100)]
    J["col"]=[H(r(p),z)+[.12] for p in [(24.1,9.8),(24.6,9.68),(25.2,9.5),(23.6,9.8),(23.0,9.7),(22.6,9.45),(24.0,9.05),(25.3,8.7),(25.8,9.2)] for z in (-.3,0,.3)]
    J["bielle"]=[H(S2+(k-S2)*t,z)+[.28] for t in np.linspace(0,1,25) for z in (-.3,-.1)]
    J["barre"]=[H(k+(I-k)*t,z)+[.42] for t in np.linspace(0,1,30) for z in (-.24,)]
    return J
if __name__=="__main__": json.dump(formes(np.load("rampe7.npy")),open("formes.json","w"))

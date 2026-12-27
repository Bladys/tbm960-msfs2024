import sys, numpy as np
sys.path[:0]=["H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe","H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/controle"]
from yeux import *
z=np.load("y_fo.npz"); r=Scene(modele(REF)); vu=z["vu"]; a=np.linalg.norm(r.N,axis=1)/2*1e4; c=r.X.mean(1); i=vu>0
print("rayons (sur 300) : faces, cm2"); 
for lo,hi in ((1,3),(3,10),(10,30),(30,100),(100,2001)): k=(vu>=lo)&(vu<hi); print(lo,hi,k.sum(),a[k].round(1).sum())
print("aire : "); 
for lo,hi in ((0,.01),(.01,.1),(.1,1),(1,10),(10,1e4)): k=i&(a>=lo)&(a<hi); print(lo,hi,k.sum())
av=c[:,2]>-2.9; print("devant z=-2.9 :",(i&av).sum(), "derriere", (i&~av).sum())

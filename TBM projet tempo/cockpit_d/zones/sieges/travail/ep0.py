import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src")
import numpy as np, siege as SG, cuirs as C, time
np.set_printoptions(precision=1,suppress=True,linewidth=200)
c,ts,P,B=SG.dossier(); L=c.L
pc=[p for p in P if p.nom=="dossier_coque"][0]
print("L",L,"ts fin",ts[-14:])
for q in (0,.5,.95,1.3,1.6,1.9,2,2.25,2.5,2.75,3): print("q",q,"X,h,f a L-20,L-8,L:",c.dessus(np.array([L-20,L-8,L]),q).ravel())
for t in ts[-9:]: print("t",round(t,1),"flanc 0,.5,1:",c.flanc(t,np.array([0,.5,1.0])).ravel()," coque x 1,.96,.93,0", pc.F(t,np.array([1,.96,.93,0])).ravel())
h=np.array([c.flanc(t,1.0)[1] for t in ts]); X=np.array([c.flanc(t,1.0)[0] for t in ts])
import quincaillerie as Q
for t,a,b in zip(ts,h,X): print("t %.0f h %.0f  .93X %.1f  r %.1f"%(t,a,.93*b,Q._r(a)))

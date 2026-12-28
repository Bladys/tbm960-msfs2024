import sys, io, contextlib, numpy as np; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage","refonte/retours_copie8/prise"]
with contextlib.redirect_stdout(io.StringIO()): import tri_pli as T
from tri_pli import cherche, wf, w1, S, K, PR
f=lambda x,y:np.array((395+x/5.0133,600+y/5.0133))
print("rampe du haut sur F-HAHF : (t, d) selon la hauteur")
for n,q,H in (("pied cote glace",(200,115),(0,)),("pied milieu",(350,170),(0,)),("pointe",(500,235),(0,8,16,24)),("haut cote levre",(265,385),(20,26)),("haut au pli de plaque",(430,350),(16,20,24)),("bas de levre",(325,890),(20,26)),("bas : trait au milieu",(450,880),(0,20)),("bas : trait au pli",(580,850),(0,8))):
    print("  %-24s"%n,"  ".join("h%2d t %.0f d %.0f"%(h,*cherche(wf,f(*q),h,(30,30))) for h in H))
def u(v): return v/np.linalg.norm(v)
for t in (30.,60.,90.):
    l=S.l_(np.array([t])); c=S.c; o=K.point(c.a(l))[0]; m1=K.point(c.a(l)+c.normale(l)*.5)[0]; m2=K.point(c.a(l)-c.normale(l)*.5)[0]; p20,n20,_,_=S.nu(np.array([t]),np.array([60.])); g=p20[0]-o; fa=u(o-m1) if (o-m1)@g>(o-m2)@g else u(o-m2)
    p0=S.nu(np.array([t]),np.array([4.]))[0][0]; chord=u(p20[0]-o); r=[]
    for hf in (16,18,20,22,24,26):
        q,n,_,_=S.nu(np.array([t]),np.array([25.])); r.append((hf,round(float(np.degrees(np.arccos(np.clip(u(q[0]+n[0]*hf/25.4-p0)@fa,-1,1)))*np.sign((np.cross(fa,u(q[0]+n[0]*hf/25.4-p0)))@np.cross(fa,chord))),1)))
    print("t %.0f face -> tranche %.0f deg ; cassure bande/face selon la hauteur du pli (positif = vers la tranche)"%(t,np.degrees(np.arccos(fa@chord))),r)

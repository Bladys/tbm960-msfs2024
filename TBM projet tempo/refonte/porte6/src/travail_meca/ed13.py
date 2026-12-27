f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/pieces6_mecanisme.py"; s=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b,n)
r('NICHE = (2150.0, 2178.0, 2596.0, 2632.0)','NICHE = (2131.0, 2149.0, 2606.0, 2624.0)')
r('(Q_TIGE[0], 8.0, -17.8)])','(Q_TIGE[0], 8.0, -17.8)], extra=np.r_[np.linspace(NICHE[0], NICHE[1], 5), np.linspace(NICHE[2], NICHE[3], 5)])')
r('u = float(TR_.w(l)) * .54; h = 21.0','u = float(TR_.w(l)) * .50; h = 20.0'); r('float(TR_.w(l)) * .54 + 1.5 if quoi','float(TR_.w(l)) * .50 + 1.5 if quoi')
open(f,"w",encoding="utf-8").write(s)

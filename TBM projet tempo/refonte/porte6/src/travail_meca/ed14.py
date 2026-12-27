f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/pieces6_mecanisme.py"; s=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b,n)
r('NICHE = (2131.0, 2149.0, 2606.0, 2624.0)','NICHE = (2129.0, 2149.0, 2594.0, 2613.0)')
r('np.arange(a, c, 7.0)','np.arange(a, c, 4.5)'); r('lisse_(l, 2290, 2350) * (1 - lisse_(l, 2430, 2470))','lisse_(l, 2240, 2350) * (1 - lisse_(l, 2430, 2530))')
open(f,"w",encoding="utf-8").write(s)

f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/pieces6_mecanisme.py"; s=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b,n)
r('8.0 + 26.0 * lisse_','8.0 + 28.2 * lisse_'); r('IN_(l, -2.6 - .9 * (np.asarray(h0(l)) - 8) / 26, h0(l))','IN_(l, -3.4 - .2 * (np.asarray(h0(l)) - 8) / 28, h0(l))'); r('IN_(l, 2.6, 8)','IN_(l, 3.4, 8)')
r('R["tige"] = _rec(TR_, Q_TIGE[0], 11.9, 16, 16.2, 5, .7, 3)','R["tige"] = _rec(TR_, Q_TIGE[0], 8.9, 16, 17.8, 4.5, .7, 3)')
r('[(Q_CORDON[0], 8.0, float(TR_.w(Q_CORDON[0])) - 13.0)])','[(Q_CORDON[0], 8.0, float(TR_.w(Q_CORDON[0])) - 13.0), (Q_TIGE[0], 8.0, -17.8)])'); r('("PP_PENE_BAS", "centreur", "anneau", "tige")','("PP_PENE_BAS", "centreur", "anneau")')
i=s.index(' + _plaque(TR_, l, 11.9,'); j=s.index('\n',i); s=s[:i]+s[j:]
r('float(CL.w(l)) * .50, -3.4)','float(CL.w(l)) * .62, -3.4)'); r('r0, r1 = 10.5, 19.5','r0, r1 = 9.0, 16.5'); r('((13.0, 15.2, 17.4))','((11.0, 12.8, 14.6))')
open(f,"w",encoding="utf-8").write(s)

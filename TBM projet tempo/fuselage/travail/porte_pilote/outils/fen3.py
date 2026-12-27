"""coupe (v, d) de la fente de la poignee a plusieurs q : bord de la levre, paroi de l'embrasure"""
from pts25 import *
f = Q.f_haut; P0 = Q.REL
for q in (-.4, 0.0, .3, .8, 1.5, 2.2, 3.0, 3.4):
    out = []
    for d in (-1.45, -1.55, -1.62, -1.68, -1.74, -1.80, -1.86, -1.95, -2.1, -2.4):
        v = np.arange(-2.2, .8, .02); P = np.array([Q.pt_qvd(q, x, d) for x in v]); g = f(P); i = np.nonzero(g <= 0)[0]; out.append("%5.2f" % v[i[0]] if len(i) else "  -- ")
    print("q %5.2f  v du bord a d (-1.45..-2.4) :" % q, " ".join(out))

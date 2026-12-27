# -*- coding: utf-8 -*-
"""Compare quelques repartitions d'os et d'anneaux, sans rien ecrire."""
from ajuste import *
for M_, fin, k1, k2 in ((13, 31, 2, 3), (13, 31, 3, 3), (13, 31, 3, 2), (14, 31, 3, 3), (12, 31, 3, 3)):
    sk = repartition(24, fin, M_); O, m, base, vr = tous(sk, M_, True, k1=k1, k2=k2, lin=True); bilan("%d/%d %d+%d %d anneaux" % (M_, fin, k1, k2, len(base["s"])), m, vr)

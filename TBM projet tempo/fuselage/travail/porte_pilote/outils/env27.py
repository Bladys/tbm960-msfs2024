"""habillage par ses vraies stations (interpolation lineaire entre elles) contre l'enveloppe de env_a.txt"""
from pts25 import *
import re
s_ar = Q.s_y(Q.Y_CLAIR_AR, True); st = Q.pas_s(s_ar, Q.S_RECEPT[0] - Q.DEMI_REC, pas=2.6, tol=.02, fin=.55); H = Q.habit(st); D_ = np.arange(-.9, -2.7, -.2)
for l in open("../vues/env_a.txt"):
    if not l.startswith("s "): continue
    s = float(l[2:8]); v = re.findall(r"(-?\d+\.\d+)/\s*(?:-?\d+\.\d+|nan)", l); e = np.array([float(x) for x in v[:len(D_)]]); i = int(np.clip(np.searchsorted(st, s) - 1, 0, len(st) - 2)); u = (s - st[i]) / (st[i + 1] - st[i]); P = H[i] * (1 - u) + H[i + 1] * u; h = np.interp(-D_, -P[:, 1], P[:, 0]); print("s %5.1f  marge " % s, " ".join("%6.2f%s" % (x, "*" if x < .025 else " ") for x in h - e))

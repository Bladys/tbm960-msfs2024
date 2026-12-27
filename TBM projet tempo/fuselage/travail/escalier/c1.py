import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/escalier")
from coupe import *; import mouv_fus_escalier as K, cotes_fuselage as F
import passages as Q
V = charge("voisins.npz"); e1, e2, f = K.RE.T
for nom, w, P in (("av", -7.75, Q.AV), ("ar", 7.75, Q.AR), ("mi", .9, Q.AR)):
    o = K.OE - w * f; ax = (1, 0, 0); ay = (0, 1, 0)
    L = [(n, segments(v, t, (0, 0, o[2]), ax, ay)) for n, g, m, v, t in V]
    y = np.linspace(-17.6, 8.2, 60); lim = np.c_[F.x_escalier(y, np.full(60, o[2])), y]
    r = [(F.applique(K.place("ESCALIER", s, 0), np.c_[P, np.full(len(P), -w)])[:, :2], c, True) for s, c in ((1, (0, 0, 0)), (0, (220, 0, 0)))]
    trace(L, "c_%s.png" % nom, (15, -20, 29, 9), 52, "a = %.1f (w %.2f)" % (o[2], w), r + [(lim, (0, 160, 0), False)])

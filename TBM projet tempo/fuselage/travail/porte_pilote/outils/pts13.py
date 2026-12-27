import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *
import pieces_fus_porte_pilote as Q
# effet d'un deplacement du sommet de la crete le long de la limite du linteau
for s, p, t in ((67.4, (371.8, 56.8), (.98, .17)), (68.8, (397.3, 63.2), (.96, .28)), (69.8, (413.6, 68.6), (.85, .5))):
    n = np.array([t[1], -t[0]]) / np.hypot(*t); q, w, _ = au([s])
    for d in (-3.4, -3.57, -3.8, -4.0, -4.2):
        e = -.93 * d - 1.49; P = K.point(q + e * w, d)[0]; print(s, "d", d, "e %.2f" % e, "H", P.round(2), "ecart px %+.1f" % ((p980(P[None])[0] - np.array(p)) @ n))
    for d in (-3.3, -3.4, -3.5, -3.6, -3.7):
        P = K.point(q + 1.93 * w, d)[0]; print("   e 1.93 d", d, "H", P.round(2), "ecart px %+.1f" % ((p980(P[None])[0] - np.array(p)) @ n))
# trajectoire de la crete a l'ouverture, dans le repere (e, d) de la baie
A, B = F.AXES["PORTE_PILOTE"][:2] if not isinstance(F.AXES["PORTE_PILOTE"], dict) else (None, None); print(F.AXES["PORTE_PILOTE"])
for s in (64.0, 66.0, 68.0, 69.5, 71.0):
    q, w, _ = au([s]); P = K.point(q + 1.78 * w, -3.57)[0]; L = []
    for k in (0, .02, .04, .06, .08, .1, .13, .16):
        M = F.etat("pilote", k)[0]["PORTE_PILOTE"] if False else None
    print(s, P.round(2))

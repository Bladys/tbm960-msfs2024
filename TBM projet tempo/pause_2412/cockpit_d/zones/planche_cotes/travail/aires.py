# -*- coding: utf-8 -*-
"""aires.py : compare l'aire de chaque face plane triangulee (tole, plan_) a l'aire de son contour moins ses trous : revele un triangle manquant ou en trop."""
import sys
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src"); sys.argv = ["apercu.py"]
import apercu as Q, geo, gtc, numpy as np, traceback, familles
vrai = familles.tole; N = [0, 0]
def espion(contour, trous=(), e=1.6, ch=.4, pas=22.0, fin="planche", fin_cote=None, z=0.0, dos=False, haut=False):
    p = vrai(contour, trous, e, ch, pas, fin, fin_cote, z, dos, haut); V = np.array(p.v, float); s = 0.0; petit = 0
    for f in p.f:
        q = V[list(f)]
        if len(f) == 3 and abs(q[:, 2] - z).max() < 1e-7: a = geo.aire(q[:, :2]); s += a; petit += a < 1e-3
    from formes import rentre
    A = lambda c, d: abs(geo.aire(np.array(rentre(c if geo.aire(c) > 0 else c[::-1], d)) if d else np.array(c, float)))
    att = A(contour, ch) - sum(A(t, -ch) for t in trous); N[0] += 1
    if abs(s - att) > .02 or petit: N[1] += 1; print("aire %.3f attendue %.3f ecart %+.3f petits %d" % (s, att, s - att, petit), "|", " < ".join("%s:%d" % (x.name, x.lineno) for x in reversed(traceback.extract_stack()[-5:-1])), flush=True)
    return p
import construit as K, structure
for m in list(sys.modules.values()):
    if getattr(m, "tole", None) is vrai: m.tole = espion
K.objet = Q.objet; K.tourne = Q.tourne; gtc.mot = lambda *a, **k: geo.Piece(); K.monte(); print("toles", N[0], "en defaut", N[1])

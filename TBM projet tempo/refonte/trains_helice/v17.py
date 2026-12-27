from outils_rendu import *
import sys
etat = sys.argv[1]; t = dict(drapeau=.13, petit=2.35, inverse=3.31)[etat]
S = charge(["HELICE"], {"HELICE": {"PROPELLER_PITCH": t}}); S = net(S); S = [s for s in S if s["noeud"] not in ("PROP_ROTATION_MESH", "CONE_OMBRE")]
for n in sorted({s["noeud"] for s in S}):
    a, b = cadre(S, n); print(n, a.round(3), b.round(3))
vues = dict(face=((0, .05, 3.6), (0, 0, 0), .36), trois=((1.55, .45, 1.75), (0, 0, .0), .36), pied=((.55, .52, .62), (0, .20, .02), .30), dos=((.85, .35, -1.0), (0, .05, -.03), .36))
for n in sys.argv[2:]:
    o, v, d = vues[n]; im, Q, X = rend(S, regarde(o, v, d), 1200, 950, MOI + "v17_helice_%s_%s.png" % (etat, n), soleil=(.6, .7, .5))

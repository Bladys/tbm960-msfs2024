import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
import time
O = MOI + "images/"; quoi = sys.argv[1:] or ["porte20"]
S = charge(["FUSELAGE", "COCKPIT"], scene.OUVERT, lambda n, m: not n.startswith(("IMMAT", "GPU_CABLE", "CABLE_PP", "WINDSHIELD")))
F = scene.charge(["FUSELAGE", "COCKPIT"], scene.OUVERT); F = [s for s in F if not s["noeud"].startswith(("IMMAT", "GPU_CABLE", "CABLE_PP", "WINDSHIELD"))]
V = dict(porte20=((1.28, -.02, -4.86), (.16, .13, -5.86), .74, 700, 1244), porte=((1.55, .25, -5.35), (0, .02, -5.25), .50, 1200, 800), allee_ar=((0, .32, -4.15), (0, .10, -5.9), .62, 1200, 800), allee_av=((0.02, .40, -6.0), (0, .12, -4.2), .62, 1200, 800), assis=((-.31, .42, -4.55), (.25, .02, -5.75), .70, 1200, 800), table=((.32, .45, -4.75), (-.45, .02, -5.15), .62, 1200, 800), sol=((0, .55, -5.2), (0, -.4, -5.21), .7, 1200, 800))
for q in quoi:
    o, v, g, L, H = V[q]; K = regarde(o, v, g); t = time.time()
    rend(S, K, L, H, O + "cabine_%s.png" % q, x2=1, cle=(.55, .55, .1), force=.45, expo=1.5, fond=(.45, .6, .8)); im, Q, X = scene.rend(F, K, L, H, O + "cabine_%s_faux.png" % q, faux=True); print("==", q, "%.0f s" % (time.time() - t)); scene.noms(F, Q, .004)

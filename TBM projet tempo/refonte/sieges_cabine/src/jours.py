# -*- coding: utf-8 -*-
"""Cherche les jours (on voit dehors a travers un joint) depuis la cabine, portes fermees : rayons qui sortent de l'avion sans rien toucher, hors des vitrages.
On trace depuis l'oeil avec tous les modules de peau ; un pixel de fond isole (tache fine) = jour. Les vitres sont chargees, donc un hublot n'est pas un trou."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
from scipy import ndimage as nd
O = MOI + "images/"; S = scene.charge(["FUSELAGE", "COCKPIT"], scene.FERME); S = [s for s in S if not s["noeud"].startswith(("IMMAT", "GPU_CABLE", "CABLE_PP"))]
V = dict(allee_ar=((0, .32, -4.15), (0, .10, -5.9), .62), allee_av=((0.02, .40, -6.0), (0, .12, -4.2), .62), droite=((.30, .40, -5.0), (-.6, .35, -5.0), .75), gauche=((-.30, .40, -5.45), (.6, .30, -5.45), .75), soute=((0, .45, -5.6), (0, .0, -6.8), .7), haut=((0, .0, -5.0), (0.001, .9, -5.0), .9))
for q in (sys.argv[1:] or V):
    o, v, g = V[q]; im, Q, X = scene.rend(S, regarde(o, v, g), 1200, 800, O + "tmp_jour.png", faux=True); f = Q < 0; l, n = nd.label(f, np.ones((3, 3))); t = nd.sum(f, l, range(1, n + 1)); print("==", q, "pixels de fond", int(f.sum()), "taches", n, "tailles", sorted(t.astype(int).tolist(), reverse=True)[:12])
    b = nd.find_objects(l); 
    for i in np.argsort(-t)[:8]: ys, xs = b[i]; print("    tache", int(t[i]), "px, boite x", xs.start, xs.stop, "y", ys.start, ys.stop)
    a = np.asarray(Image.open(O + "tmp_jour.png").convert("RGB")).copy(); a[nd.binary_dilation(f, iterations=2)] = (255, 0, 0); Image.fromarray(a).save(O + "jours_%s.png" % q)

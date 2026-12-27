import json
from libre import *
from zoom import scenes
from campagne import ETATS
r, n, rm = scenes("ferme")
occ = grille(Scene(refg(), ETATS["ferme"]))
for it in range(3):
    g = occ.copy()
    for ax in range(3):
        for d in (1, -1): g |= np.roll(occ, d, ax)
    occ = g
A = json.load(open("agrege.json"))
cibles = [(-0.351,-0.196,-3.771), (0.246,-0.13,-3.031), (-0.319,-0.028,-3.851), (0.333,-0.086,-3.911), (0.347,-0.018,-4.314), (-0.098,-0.054,-4.15), (0.262,-0.138,-4.314), (-0.353,-0.187,-4.246), (0.225,-0.143,-3.848)]
for c in cibles:
    o = next(o for o in A if np.allclose(o["eye"], c, atol=.002))
    zm, ir = render(r, o["eye"], o["look"], 1.0, 640, 640, mask=rm); zn, _ = render(n, o["eye"], o["look"], 1.0, 640, 640, mask=~n.blend); h = holes(zm, zn, .002)
    print(c, "libre a 4,5 cm :", not ou(occ, c), "; portes fermees : trou", int(h.sum()), "px dont ciel", int((h & ~np.isfinite(zn)).sum()))

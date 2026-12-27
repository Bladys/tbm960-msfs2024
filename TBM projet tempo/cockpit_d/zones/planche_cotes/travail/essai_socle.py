import sys; sys.dont_write_bytecode = True
from socle_neuf import *
_a = sys.argv; sys.argv = ['apercu.py']; import apercu; sys.argv = _a
import sur
from PIL import Image
o = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}; 
for k in ("frein", "statique"):
    if k + "_v" in o: sur.POSE[k] = tuple(o.pop(k + "_v"))
if "incl" in o: sur.INCL = math.radians(o.pop("incl"))
m = module(o); vues = sys.argv[1].split(",")
CAD = {"E": ("frein", (2090, 2468, 2345, 2720), 3.6, 2.2), "03e": ("frein", None, 9, 1.0), "D": ("statique", (3160, 2235, 3300, 2366), 7.5, 2.4), "05c": ("statique", (712, 300, 800, 380), 12, 1.0)}
for v in vues:
    nom, cadre, z, gam = CAD[v]; fam = getattr(m, nom)(); h = fam.haut; P = []
    for k_, p in h.items():
        V = np.asarray(p.v, float)
        if v == "03e" and k_ == "MOBILE": V = np.c_[V[:, 1], -V[:, 0], V[:, 2]]      # position ON : quart de tour dans le sens des aiguilles
        P.append((V, p.f, None))
    cam = sur.camera(v)
    if cadre is None: q = cam[0](sur.monde(nom, np.vstack([x[0] for x in P]))); cadre = (q[:, 0].min() - 6, q[:, 1].min() - 6, q[:, 0].max() + 6, q[:, 1].max() + 6)
    a, b, c = sur.dessine(v, nom, P, cadre, z, gam, 1, cam); T = Image.new("RGB", (a.size[0] * 3 + 16, a.size[1])); T.paste(a, (0, 0)); T.paste(b, (a.size[0] + 8, 0)); T.paste(c, (2 * a.size[0] + 16, 0)); T.save("rendus/es_%s.png" % v); print(v, T.size, [round(float(x)) for x in cadre], "triangles bas", {k: sum(len(f) - 2 for f in p.f) for k, p in fam.bas.items()})

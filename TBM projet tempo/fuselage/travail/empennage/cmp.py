# cmp.py : photo | rendu pour une liste de vues (N14NX, N2PD de profil) -> ref/q4.jpg ; largeur par larg=, gamma par g=
from PIL import Image
import json, sys
A = [a for a in sys.argv[1:] if "=" not in a]; O = dict(a.split("=") for a in sys.argv[1:] if "=" in a); w = int(O.get("larg", 950)); g = float(O.get("g", .65))
J = json.load(open("cams.json"))["vues"]; SRC = {"nx": "../../recherche/empennage/photos/aero25_833_960.jpg", "p2": "../../recherche/empennage/photos/n2pd_4210_3840.jpg", "bl": "../../recherche/empennage/photos/bl7c0508_orig.jpg", "ri": "../../recherche/empennage/photos/riat19_orig.jpg", "ds": "../../recherche/empennage/photos/dfbnv_sep_orig.jpg", "g45": "../../recherche/empennage/g960/p45_1.png", "g06": "../../recherche/empennage/g960/p06_2.png"}; L = []
for v in A:
    q = J[v]; h = int(w * q["h"] / q["w"]); p = Image.open(SRC[q["photo"]]).convert("RGB").transform((w, h), Image.EXTENT, (q["x0"], q["y0"], q["x0"] + q["w"], q["y0"] + q["h"]), Image.BICUBIC).point(lambda t: min(255, int(255 * (t / 255) ** g))); L.append((p, Image.open("vues/r_%s.png" % v).convert("RGB").resize((w, h))))
o = Image.new("RGB", (2 * w, sum(a.height for a, _ in L))); y = 0
for a, b in L: o.paste(a, (0, y)); o.paste(b, (w, y)); y += a.height
o.save("ref/q4.jpg", quality=90); print(o.size)

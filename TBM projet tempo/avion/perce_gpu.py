# ouverture de la trappe de prise de parc dans le capot reuni, pour l'avion complet.   python perce_gpu.py <dossier des sources du capot> <dossier des sources du fuselage>
# Le contour vient de pieces_fus_coffre.py ; il est ecrit dans gpu_trou.json a cote des scripts. Sans ce fichier, le capot reste ferme a cet endroit (nez livre seul).
import ast, json, os, sys
from unittest.mock import MagicMock
D, SF = sys.argv[1], sys.argv[2]
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree", "mathutils.kdtree"): sys.modules[m] = MagicMock()
sys.dont_write_bytecode = True; sys.path.insert(0, SF)
import numpy as np, pieces_fus_coffre as C
Q = np.array(C.GPU_TROU, float); json.dump([[round(float(v), 4) for v in q] for q in Q], open(os.path.join(D, "gpu_trou.json"), "w")); print("contour :", Q.shape, "x %.2f a %.2f, y %.2f a %.2f, a %.2f a %.2f" % (*(f(Q[:, i]) for i in range(3) for f in (np.min, np.max)),))


class F:
    def __init__(s, n): s.n = n; s.p = os.path.join(D, n); s.t = open(s.p, encoding="utf-8").read().replace("\r\n", "\n"); s.k = 0
    def r(s, a, b, k=1):
        c = s.t.count(a); assert c == k, (s.n, "attendu %d, trouve %d" % (k, c), a[:110]); s.t = s.t.replace(a, b); s.k += k; return s
    def ecrit(s): ast.parse(s.t); open(s.p, "w", encoding="utf-8", newline="\n").write(s.t); print("%-28s %d corrections" % (s.n, s.k))


A = F("pieces_capot.py")
if "outil_gpu" in A.t: print("deja perce : seul le contour a ete reecrit"); sys.exit()
A.r("import math\n", "import math, os, json\n")
A.r("def panneaux():\n", '''GPU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gpu_trou.json")      # contour (x, y, a) de la trappe de prise de parc, donne par le fuselage ; absent : capot seul, ferme a cet endroit


def outil_gpu():
    """Volume qui perce la peau a la place de la trappe de prise de parc, suivant la normale moyenne de la peau."""
    Q = np.array(json.load(open(GPU)), float); c = Q.mean(0); d = np.roll(Q, -1, 0) - Q; n = norme(np.cross(Q - c, d).sum(0)); n = n if n[0] > 0 else -n
    e = 1 if np.dot(np.cross(Q - c, d).sum(0), n) > 0 else -1; Q = Q[::e]; return loft([Q - .9 * n, Q + .6 * n], EXT, bouts=(True, True), lg=60)


def panneaux():
''')
A.r("booleen(coque, creux + trous); jette(*(creux + trous)); out = {}", "trous += [objet(outil_gpu(), \"gpu\", **KW)] if os.path.exists(GPU) else []\n    booleen(coque, creux + trous); jette(*(creux + trous)); out = {}")
B = F("decors.py")
B.r('''l=2.20, h=2.20, rug=.30, met=.0),         # [P] N330KT, F-HAHF
]
''', '''l=2.20, h=2.20, rug=.30, met=.0),         # [P] N330KT, F-HAHF
]
if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gpu_trou.json")): DECORS = [d for d in DECORS if d["nom"] != "symbole_parc"]      # avion complet : la peau du fuselage remplace VIROLE_AR et porte le symbole dore
''')
for f in (A, B): f.ecrit()

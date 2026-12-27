# -*- coding: utf-8 -*-
"""tour 7, issue de secours : re-base sur le fichier commun actuel, puis modifie seulement les fonctions issue_*. Installer ensuite avec installe_vitrage.sh."""
R = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/"; C = open(R + "avion/src/fuselage/pieces_fus_vitrage.py", encoding="utf-8", newline="").read(); s = C
def change(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), a[:90]); return s.replace(a, b)
if "joues_cuir" in s: print("deja fait"); raise SystemExit
s = change(s, "anneau(KI, _ci(.014, 4.8), [(-.10, -.52)", "anneau(KI, _ci(.007, 4.8), [(-.10, -.52)")
s = change(s, "d0=D_GARNI, d1=-2.64, maille=(3.6, 9.0)", "d0=D_GARNI, d1=-2.53, maille=(3.6, 9.0)")
s = change(s, "h = np.where(T.distance(P, C) < .002, -2.6805, np.where(T.distance(P, lo) < .002, -2.655, -2.50))", "h = np.where(T.distance(P, C) < .002, -2.5705, np.where(T.distance(P, lo) < .002, -2.545, -2.50))")
s = change(s, "    return p, _dalle(V, (-.45, 0, 0), \"cuir_noir\", NOIR)", """    def joues_cuir(q, s):      # joues : elles ferment les deux bouts du volume entre la garniture, la tablette et le cuir
        xg = lambda y: float(KI.point([(_u_y(y, q, -2.60), q)], -2.60)[0, 0]); ys = [y0 + .10, .5 * (y0 + y1), yt - .74]; c = [(-mur(q) - .10, ys[0]), (-mur(q) - .10, ys[2])] + [(xg(y), y) for y in ys[::-1]]; c = c if X.aire(c) > 0 else c[::-1]; e = q - s * .06; return extrusion(c, min(q, e), max(q, e), fin=NOIR)
    p = p + joues_cuir(A_TABLE[0] - .04, 1) + joues_cuir(A_TABLE[1] + .04, -1)
    return p, _dalle(V, (-.45, 0, 0), "cuir_noir", NOIR)""")
open(R + "escalier_coffre/base_vitrage.py", "w", encoding="utf-8", newline="").write(C); open(R + "escalier_coffre/essai_vitrage.py", "w", encoding="utf-8", newline="").write(s); print("ecrit")

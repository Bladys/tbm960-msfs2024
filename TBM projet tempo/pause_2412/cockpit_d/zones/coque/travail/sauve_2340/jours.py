# -*- coding: utf-8 -*-
"""jours.py : cherche les jours. Coque + autres zones deja modelisees + fuselage exterieur, vus de l'oeil et penche de 20 cm. Fond en magenta (rien derriere), tole nue de l'exterieur en vert vif, vitres en bleu pale."""
import sys, json, os, numpy as np; sys.dont_write_bytecode = True
from apercu import *
import apercu
def coque(cle="b", saute=("COQ_ARRIERE_PROVISOIRE",), seul=None):
    with np.load("nappes.npz") as z: d = {k: z[k] for k in z.files}
    I = json.loads(bytes(d["info"]).decode()); o = []
    for k, n in enumerate(I):
        if "%d_%s_v" % (k, cle) not in d or n["noeud"] in saute or (seul and n["noeud"] not in seul): continue
        v, q, m = d["%d_%s_v" % (k, cle)], d["%d_%s_q" % (k, cle)], d["%d_%s_m" % (k, cle)]
        for j, f in enumerate(n["fin"]):
            g = q[m == j]
            if len(g): o.append((v, g, COUL.get(f, (200, 100, 200))))
    return o
ZC = dict(planche_centre=(70, 74, 92), planche_cotes=(92, 78, 70), sieges=(150, 120, 90), console=(70, 92, 74), plafond=(120, 120, 150), volants=(110, 70, 110), g3000=(60, 90, 120), moteur=(100, 100, 60), socle=(90, 90, 90))
def voisins(sauf=()):
    if not os.path.exists("voisins.npz"): return []
    z = np.load("voisins.npz"); return [(z[k], z[k[:-1] + "t"], ZC.get(k[:-2], (110, 110, 80))) for k in z.files if k.endswith("|v") and k[:-2] not in sauf]
ANNEAUX = {"PP_FERRURES_PORTE": ((21.2, 24.1, -4.3, -1.6, -140.2, -138.7),), "PP_FERRURES_CADRE": ((21.5, 24.4, -5.0, -2.9, -140.6, -138.3),)}      # deux anneaux ronds de l'exterieur, mal places (ils sortent de 20 mm de la garniture) : a retirer, la coque a les siens
def sans_anneaux(n, V, F):
    for x0, x1, y0, y1, a0, a1 in ANNEAUX.get(n, ()):
        g = (V[:, 0] > x0) & (V[:, 0] < x1) & (V[:, 1] > y0) & (V[:, 1] < y1) & (V[:, 2] > a0) & (V[:, 2] < a1); F = F[~g[F].all(1)]
    return F
def exterieur():
    z = np.load("ext_mesh.npz"); inf = json.load(open("ext_info.json", encoding="utf-8")); o = []
    for k in z.files:
        if not k.endswith("|v"): continue
        n = k[:-2]
        if n.startswith(("CABINE_", "PP_ACC", "PP_BAGUE", "PP_BORDS", "PP_BOUCHE", "PP_BOUTON", "PP_COUT", "PP_GARN", "PP_HAB", "PP_LEV", "PP_PLAC", "PP_PLAQUE", "PP_TIR", "PP_VOY", "VITRE_DROITE_AER", "VITRE_DROITE_CADRE_INT", "VITRE_PB_CADRE_INT", "VITRE_PB_DEG", "VITRE_PB_MONTANT_INT", "VITRE_PILOTE_CADRE_INT", "ETIQUETTE_PP", "EQ_", "MP_")): continue
        verre = n in ("VITRE_DROITE", "VITRE_PILOTE", "VITRE_PB_D", "VITRE_PB_G", "PARE_BRISE_D", "PARE_BRISE_G") or n.startswith("VITRE_HUBLOT_F") or n.startswith("VITRE_HUBLOT_R"); o.append((z[k], sans_anneaux(n, z[k], z[n + "|t"]), (150, 190, 235) if verre else (30, 230, 40), n))
    return o
if __name__ == "__main__":
    inf = json.load(open("ext_info.json", encoding="utf-8")); E = exterieur()
    if "noms" in sys.argv: print([(e[3], len(e[1])) for e in E]); raise SystemExit
    M = coque() + voisins() + [e[:3] for e in E]; o = np.array([11.4, 25.2, -135.0]); r = 7.87; V = dict(oeil=((0, 0, 0), (0, -9, 25)), gauche=((r, 0, 0), (-4, -9, 25)), droite=((-r, 0, 0), (4, -9, 25)), haut=((0, r * .6, 0), (0, -13, 25)), bas=((0, -r, 0), (0, -4, 25)), avant=((0, 0, r), (0, -14, 18)), arriere=((0, 0, -r), (0, -8, 25)), regard_g=((0, 0, 0), (13, -14, 8)), regard_d=((0, 0, 0), (-30, -20, 8)), regard_sol=((0, 0, 0), (-5, -30, 16)), pieds=((-3, -12, 6), (0, -12, 14)))
    noms = [a for a in sys.argv[1:] if a in V] or list(V)
    for n in noms:
        d, v = V[n]; X = rend(M, camera(o + d, o + d + np.array(v, float), .95), 1500, 950, D + "images/j_" + n + ".png", ciel=(1.0, 0, .9), deux=True, lisse=30)
        t = X[..., 0].astype(int); nb = np.cumsum([sum(len(f) * (2 if f.shape[1] == 4 else 1) for f in [m[1]]) for m in M]); print(n, "fond %.2f %%" % (100 * (t < 0).mean()))

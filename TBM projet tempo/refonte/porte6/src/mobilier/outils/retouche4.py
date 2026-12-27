import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "retouche1.py"), encoding="utf-8").read().split("# ---------------------------------------------------------------- formes")[0])
p = os.path.join(M, "commun", "matieres.py"); s = open(p, encoding="utf-8").read(); a = s.index("def moquette():"); b = s.index("def carbone():")
s = s[:a] + '''def moquette():
    """velours coupe ras et serre (photos 04, 13a, nuancier 24) : pointes de fil de 0,6 mm sans contour, brins un peu couches, ton brun-gris presque uni, zones peignees tres pales. Aucune cellule visible."""
    c = Carreau(192.0, 2048, 33); p1 = c.bruit(.62, .32, k=1); p2 = c.bruit(1.05, .35, (1.0, .62), k=2); brin = c.bruit(.30, .30, (.55, 1.0), k=3); chine = c.bruit(1.5, .40, k=4); peigne = c.bruit(34, .45, (1.0, .6), k=5)
    pile = np.tanh(.75 * p1 + .50 * p2 + .30 * brin); h = .085 * pile + .02 * p2 + .015 * peigne; ton = 1 + .15 * pile + .055 * np.clip(chine, -2, 2) + .035 * peigne
    base = np.array((.036, .034, .033) if NOIR else (.104, .090, .077), np.float32); chaud = np.array((1.05, 1.0, .94), np.float32); m = np.clip(.5 + .35 * c.bruit(.85, .35, k=6), 0, 1)[..., None]
    return c, h.astype(np.float32), base * (m * chaud + (1 - m) * (2 - chaud)) * ton[..., None], .95 + .02 * pile, np.zeros_like(h), np.clip(.86 + .14 * pile, 0, 1)


''' + s[b:]
s = s.replace('sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))', 'sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(1, os.environ.get("COMMUN", "."))')
s = s.replace('L.save(os.path.join(ICI, "images",', 'os.makedirs(os.path.join(ICI, "images"), exist_ok=True); L.save(os.path.join(ICI, "images",')
compile(s, p, "exec"); open(p, "w", encoding="utf-8").write(s)
change("pieces_fus_cabine_meubles.py", [
 ("X_LE = sorted(e * (k + .5) * LE for e in (-1, 1) for k in range(5)); D_LE, P_LE = .055, .065          # demi-largeur et profondeur du sillon de couture",
  "X_LE = [XR[1], XR[2]]; D_LE, P_LE = .024, .012          # sol uni : deux joints fins seulement, au droit des rails du milieu ; demi-largeur et creux du joint (0,6 et 0,3 mm)"),
 ("(P_LE if k or abs(a - A_TR) < 1e-6 else 0)", "(P_LE if k else 0)"),
 ("h = D_LE + .055", "h = 0.0"),
 ("for e in (-h, h): K += RB.ruban(np.array([(q + e, YP, A_RAIL - .42), (q + e, YP, b)]), n, FIL_SOL, largeur=.10, leve=.006, u0=.37 * q)", "K += RB.ruban(np.array([(q, YP, A_RAIL - .42), (q, YP, b)]), n, FIL_SOL, largeur=.10, leve=.004, u0=.37 * q)"),
 ("    for e in (-h, h): K += RB.ruban(np.array([(-16.6, YP, A_TR + e), (14.95, YP, A_TR + e)]), n, FIL_SOL, largeur=.10, leve=.006)\n", ""),
 ("\"Coutures des lés de moquette, tous les 93 mm\"", "\"Deux joints fins de moquette, au droit des rails du milieu\""),
])

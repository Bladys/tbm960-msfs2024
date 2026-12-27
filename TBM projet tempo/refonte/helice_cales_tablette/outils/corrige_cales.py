# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils")
from remplace import remplace
S = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/atelier/cales/"
remplace(S + "cotes_cales.py", [
('''TROU = (0.0, 48.0, 12.4)                                                           # trou de la corde, de part en part : u, z, rayon
''', '''TROU = (0.0, 48.0, 12.4)                                                           # trou de la corde, de part en part : u, z, rayon
RUBAN = (-139.0, 61.0)                                                             # ruban orange : 200 mm sur les 300, du bout du noeud vers celui de la corde [P] N960SA, Jersey 2023 : il s'arrete aux deux tiers de la cale
'''),
('''def torons(P, phase=0.0):
    """les trois torons enroules autour de la ligne moyenne P (helice a droite) : [(points, 'j' ou 'n')]"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = np.cross(T[0], (0, 1, 0) if abs(T[0][1]) < .9 else (1, 0, 0)); N = []
    for t in T: n = n - (n @ t) * t; n = n / np.linalg.norm(n); N.append(n)
    N = np.array(N); B = np.cross(T, N); R = []
''', '''def triedre(P):
    """tangente, deux directions en travers (sans torsion propre) et abscisse le long de la ligne moyenne P"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = np.cross(T[0], (0, 1, 0) if abs(T[0][1]) < .9 else (1, 0, 0)); N = []
    for t in T: n = n - (n @ t) * t; n = n / np.linalg.norm(n); N.append(n)
    N = np.array(N); return T, N, np.cross(T, N), l


# section du tube de la corde, par toron : (angle autour de la corde depuis le milieu du toron, rayon / rayon de la corde) ; le premier point est au fond du sillon. Le galbe rond des torons est dans le relief de la planche (patine_cales.py)
SECTION = dict(fine=((-60.0, .66), (-32.0, .86), (0.0, 1.025), (32.0, .86)), simple=((-60.0, .68), (-22.0, .965), (22.0, .965)))
PAS_ANNEAU = dict(fine=.155, simple=PAS_CORDE / 8)                                  # pouces entre deux anneaux : noeuds, brin exterieur


def torons(P, phase=0.0):
    """les trois torons enroules autour de la ligne moyenne P (helice a droite) : [(points, 'j' ou 'n')]"""
    P = np.asarray(P, float); T, N, B, l = triedre(P); R = []
'''),
])
remplace(S + "pieces_cales_blocs.py", [
('''    """ruban colle au fond du creux d'un flanc ; cote = +1 ou -1 (signe de u)"""
    e = .012; l, h = (G.LONG - 3.0) / IN, 25.0 / IN; p = f.bloc(f.rect(l, h, .03), 0.0, e, .004, "ruban_reflechissant");''', '''    """ruban colle au fond du creux d'un flanc, sur les deux tiers de la cale ; cote = +1 ou -1 (signe de u)"""
    e = .012; l, h, xm = (G.RUBAN[1] - G.RUBAN[0]) / IN, 25.0 / IN, sum(G.RUBAN) / 2 / IN; p = f.bloc(f.rect(l, h, .07), 0.0, e, .004, "ruban_reflechissant");'''),
('''M[:3, 3] = X, Y, Z, (0, c[1], c[0]); assert''', '''M[:3, 3] = X, Y, Z, (xm, c[1], c[0]); assert'''),
('''    r = G.D_RONDELLE / 2; e = G.EP_RONDELLE; p = revolution([(0, .42), (0, r - .02), (.02, r), (e - .02, r), (e, r - .02), (e, .42)], 32, "acier_galva", ferme=True); return''', '''    r = G.D_RONDELLE / 2; e = G.EP_RONDELLE; p = revolution([(e, .42), (.012, .42), (0, .432), (0, r - .02), (.02, r), (e, r)], 28, "acier_galva"); return      # la face contre le bloc ne se voit pas
'''.rstrip("\n")),
('''def brin(P, phase=0.0, n=7):
    return lisse(somme([f.balaye(Q, G.R_TORON * 1.045, n, "corde_noire" if c == "n" else "corde_jaune", lg=9.0) for Q, c in G.torons(P, phase)]), 75)      # sept cotes : arrondis a l'ombrage
''', '''def brin(P, phase=0.0, genre="simple", bout=False, lg=8.0):
    """corde commise a trois torons, d'un seul tube : la section a trois lobes tourne avec le commettage, chaque face appartient a un toron. Un brin compte ainsi trois fois moins de triangles que trois torons balayes, et la moitie de la planche.
    Depliage : le cylindre developpe, tourne pour que les torons y soient droits, coupe au fond d'un sillon. bout : le premier point est le bout libre de la corde, coupe et fondu."""
    P = np.asarray(P, float); T, N, B, l = G.triedre(P); m = max(2, int(round(l[-1] / G.PAS_ANNEAU[genre]))) + 1; s = np.linspace(0, l[-1], m); lit = lambda A: np.stack([np.interp(s, l, A[:, i]) for i in range(3)], 1)
    Q, T, N = lit(P), lit(T), lit(N); T /= np.linalg.norm(T, axis=1, keepdims=True); N -= (N * T).sum(1, keepdims=True) * T; N /= np.linalg.norm(N, axis=1, keepdims=True); B = np.cross(T, N); S = [(120.0 * k + a, r, k) for k in range(3) for a, r in G.SECTION[genre]]; n = len(S); R = G.D_CORDE / 2; w = 2 * np.pi / G.PAS_CORDE
    a = np.radians([x[0] for x in S] + [S[0][0] + 360.0]); r = np.array([x[1] for x in S] + [S[0][1]]) * R; q = phase + w * s[:, None] + a[None]; V = Q[:, None] + r[None, :, None] * (np.cos(q)[..., None] * N[:, None] + np.sin(q)[..., None] * B[:, None]); V = V[:, :n].reshape(-1, 3)
    rm = .86 * R; b = math.atan(rm * w); U = np.stack([rm * a[None] * math.cos(b) + 0 * s[:, None], rm * a[None] * math.sin(b) + s[:, None] / math.cos(b)], -1); F, UV, fin = [], [], []; lot, deb = 0, 0.0      # torons droits dans la planche
    for i in range(m - 1):
        if s[i + 1] - deb > lg * math.cos(b) and s[-1] - s[i] > 1.2: lot += 1; deb = s[i]
        for j in range(n):
            k = (j + 1) % n; c = "corde_noire" if S[j][2] == 2 else "corde_jaune"; o = np.array([100.0 * lot, 0]); A, D, E, H = (i * n + j, U[i, j] + o), (i * n + k, U[i, j + 1] + o), ((i + 1) * n + k, U[i + 1, j + 1] + o), ((i + 1) * n + j, U[i + 1, j] + o)
            for t in ((A, D, H), (D, E, H)): F.append([x[0] for x in t]); UV.append([tuple(x[1]) for x in t]); fin.append(c)      # diagonale courte : elle suit le galbe
    if bout:                                                                         # bout fondu : legerement bombe, un secteur par toron
        c0 = len(V); V = np.vstack([V, Q[0] - T[0] * .055]); L_ = n // 3
        for j in range(n): F.append([c0, (j + 1) % n, j]); UV.append([(9000.0, 0.0), tuple(9000.0 * (i_ == 0) + r[x] * f_(a[x]) for i_, f_ in enumerate((np.cos, np.sin)) for x in (j + 1,)), tuple(9000.0 * (i_ == 0) + r[x] * f_(a[x]) for i_, f_ in enumerate((np.cos, np.sin)) for x in (j,))]); fin.append("corde_noire" if j // L_ == 2 else "corde_jaune")
    return lisse(Piece().ajoute(V, F, UV, fin), 75)
'''),
('''p=lisse(brin(C, .4) + brin(A, 1.3, 9) + brin(B, 2.6, 9), 75)''', '''p=lisse(brin(C, .4) + brin(A, 1.3, "fine", True) + brin(B, 2.6, "fine", True), 75)'''),
('''ref="[M] diamètre 16 mm [P]", eclate=(8, 0, 0), atlas="P", densite=1.75, niv=0)''', '''ref="[M] diamètre 16 mm [P]", eclate=(8, 0, 0), atlas="P", densite=1.55, niv=0)'''),
('''    R = []; un = "cale_pr_nid_0"
''', '''    R = []; un = "cale_pr_nid_0"; xm = sum(G.RUBAN) / 2 / IN
'''),
('''o=tuple(G.applique(M, (0, o[1], o[0])))''', '''o=tuple(G.applique(M, (xm, o[1], o[0])))'''),
('''l=(G.LONG - 4.0) / IN, h=24.4 / IN''', '''l=(G.RUBAN[1] - G.RUBAN[0] - 1.0) / IN, h=24.4 / IN'''),
])
remplace(S + "dessins_cales_blocs.py", [
('''"""Ruban reflechissant jaune : cellules hexagonales de 4 mm bordees d'un filet clair, comme sur le ruban du fabricant ; redessine, fond transparent."""''', '''"""Ruban reflechissant orange : cellules hexagonales de 4 mm bordees d'un filet clair, comme sur le ruban du fabricant ; redessine, fond transparent."""'''),
('''    k = 7.0; l, h = 296.0, 24.4; s = 3;''', '''    k = 7.0; l, h = 199.0, 24.4; s = 3;'''),
('''fill=(196 + e, 134 + e, 4, 130)); g.line(P + P[:1], fill=(250, 180, 22, 235)''', '''fill=(214 + e, 112 + e, 6, 130)); g.line(P + P[:1], fill=(252, 160, 34, 235)'''),
])
remplace(S + "famille.py", [
('''    "cale_caoutchouc": ((.0110, .0117, .0128), .46, 0, .10, .08, ((.040, .040, .041), .35), .10, "caoutchouc vulcanisé noir"),
    "ruban_reflechissant": ((.730, .365, .0030), .28, 0, .03, .05, ((.60, .32, .010), .15), .05, "ruban rétroréfléchissant jaune à nid d'abeille"),
    "corde_jaune": ((.740, .375, .0030), .44, 0, .05, .06, ((.72, .42, .015), .10), .10, "toron jaune en polypropylène"),
    "corde_noire": ((.0125, .0127, .0132), .44, 0, .10, .06, ((.045, .045, .046), .15), .12, "toron noir en polypropylène"),
    "acier_galva": ((.430, .440, .450), .40, 1, .08, .08, ((.60, .60, .60), .3), .22, "acier galvanisé"),
}
GRAIN = {"cale_caoutchouc": ("grain", .13, .0020)}
ARRONDI = {"cale_caoutchouc": .030, "ruban_reflechissant": .008, "corde_jaune": .010, "corde_noire": .010, "acier_galva": .015}
LISSAGE = {"CALE_PR_CORDE": 75, "CALE_AV_CORDE": 75}                                 # torons a sept cotes, ronds a l'ombrage
''', '''    "cale_caoutchouc": ((.0122, .0123, .0126), .72, 0, .04, .02, ((.046, .045, .043), .45), .0, "caoutchouc vulcanisé noir"),
    "ruban_reflechissant": ((.780, .270, .0045), .30, 0, .01, .02, ((.62, .26, .012), .10), .0, "ruban rétroréfléchissant orange à nid d'abeille"),
    "corde_jaune": ((.740, .375, .0030), .50, 0, .02, .03, ((.72, .42, .015), 0), .0, "toron jaune en polypropylène"),
    "corde_noire": ((.0125, .0127, .0132), .52, 0, .04, .03, ((.045, .045, .046), 0), .0, "toron noir en polypropylène"),
    "acier_galva": ((.430, .440, .450), .40, 1, .04, .05, ((.60, .60, .60), .25), .055, "acier galvanisé"),
}
GRAIN = {"cale_caoutchouc": ("grain", .075, .0024)}                                  # peau du moule : grain fin et mat
ARRONDI = {"cale_caoutchouc": .030, "ruban_reflechissant": .008, "corde_jaune": .004, "corde_noire": .004, "acier_galva": .015}
LISSAGE = {"CALE_PR_CORDE": 75, "CALE_AV_CORDE": 75}                                 # tube a trois lobes, rond a l'ombrage
'''),
('''(("CALE_PR_CORDE", "CALE_AV_CORDE"), dict(part1=.24))''', '''(("CALE_PR_CORDE", "CALE_AV_CORDE"), dict(part1=.42))'''),
('''        M = G.place(cle, bout); L2 = (G.LONG - 3) / G.IN / 2; p = lambda x, u, z:''', '''        M = G.place(cle, bout); L2 = (G.RUBAN[1] - G.RUBAN[0]) / G.IN / 2; xm = sum(G.RUBAN) / 2 / G.IN; p = lambda x, u, z:'''),
('''        for s in (1, -1): P = [p(L2 * s, ub * s, zb), p(-L2 * s, ub * s, zb), p(-L2 * s, uh * s, zh), p(L2 * s, uh * s, zh)][::-1]; R.append((P, sum(P) / 4))
        return R
    return f
''', '''        for s in (1, -1): P = [p(xm + L2 * s, ub * s, zb), p(xm - L2 * s, ub * s, zb), p(xm - L2 * s, uh * s, zh), p(xm + L2 * s, uh * s, zh)][::-1]; R.append((P, sum(P) / 4))
        return R
    return f
'''),
])

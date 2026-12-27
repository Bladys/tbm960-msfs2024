import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/helice/outils"); from ed import Ed
e=Ed("cotes.py")
e.r('''# contrepoids [E]
CP_X = (-1.45, 0.80)
CP_Z = (6.25, 7.50)
CP_Y = (1.95, 4.30)
''','''# contrepoids : forme [P] figures 6-1 et 6-4 du manuel Hartzell 486 (helices de la meme famille), taille [E]
CP_X = (-1.45, 0.80)
CP_PROFIL = [(1.95, 7.46), (1.95, 6.34), (2.75, 6.32), (3.65, 5.22), (4.05, 5.28), (4.42, 5.85), (2.50, 7.46)]      # section (y, z) : bloc incline vers l'avant et vers l'axe
CP_PUITS = (0.45, 2.42)          # puits des deux vis : rayon, y du fond
CP_TROU = (-0.325, 6.07, 0.15)   # trou traversant pres du bout : x, z, rayon
''')
e.r('''THETA_BETA = [115.3, -28.7, -100.7]''','''THETA_BETA = [115.3, -28.7, -100.7]''')
e.fin()
t=open(e.f,encoding="utf-8").read()
assert "PISTES" not in t
e=Ed("cotes.py")
i=e.t.index("# ------------------------------------------------------------------ cone [F]")
e.t=e.t[:i]+'''# ------------------------------------------------------------------ degivrage electrique des pales [E]
# trois pistes : le manuel de vol dit que les zones interieure et exterieure sont chauffees tour a tour (deux circuits et un retour)
PISTES = [(6.82, 7.04), (7.13, 7.35), (7.44, 7.66)]
R_BARRETTE = 7.30                # barrette a bornes sur la face avant de la cloison, une par pale

'''+e.t[i:]
e.fin()
e=Ed("pieces_pale.py")
e.r('''import cotes as C
from geo import *

STATIONS''','''import cotes as C
from geo import *
from formes import adouci, rentre

STATIONS''')
i=e.t.index("def contrepoids(q=0):"); j=e.t.index("def equerre(q=0):")
e.t=e.t[:i]+'''def plaque(boucles, place, fin, dec=0.0):
    """Face plane, contour puis trous en deux dimensions, posee dans l'espace par la fonction place ; UV en pouces."""
    plat = [q for b in boucles for q in b]; tri = tessellate_polygon([[Vector((x, y, 0)) for x, y in b] for b in boucles])
    return Piece().ajoute([place(*q) for q in plat], tri, [[(plat[i][0] + dec, plat[i][1]) for i in t] for t in tri], fin)


def paroi(A, B, fin, dec=0.0):
    """Paroi entre deux contours fermes de meme nombre de points."""
    n = len(A); s = [0.0]; h = max(math.dist(a, b) for a, b in zip(A, B))
    for i in range(n):
        s.append(s[-1] + math.dist(B[i], B[(i + 1) % n]))
    return Piece().ajoute(list(A) + list(B), [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)],
                          [[(dec + s[i], 0), (dec + s[i + 1], 0), (dec + s[i + 1], h), (dec + s[i], h)] for i in range(n)], fin)


def contrepoids(q=0):
    """Bloc d'acier nu incline : deux longs puits, vis douze pans au fond, trou traversant, trous taraudes et goupilles elastiques."""
    fin = "contrepoids"; (x0, x1), c = C.CP_X, .06; P = adouci(C.CP_PROFIL, .07, 45); Q = rentre(P, c); m = len(P); p = Piece()
    L = [math.dist(P[i], P[(i + 1) % m]) for i in range(m)]; long_ = sorted(range(m), key=lambda i: -L[i]); dessus, dessous = long_[0], long_[1]      # face avant inclinee, face tournee vers l'axe
    y_, s_ = ((lambda i, z, a=a: (lambda t: P[i][0] + t * (P[(i + 1) % m][0] - P[i][0]) if a else t * L[i])((z - P[i][1]) / (P[(i + 1) % m][1] - P[i][1]))) for a in (1, 0))
    rond = lambda x, z, r, n: [(x + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    xt, zt, rt = C.CP_TROU; trous = {dessus: [], dessous: []}
    for x, z, r, n, fond in [(x, C.BOSSE_VIS_Z, C.CP_PUITS[0], 28, C.CP_PUITS[1]) for x in C.BOSSE_VIS_X] + [(xt, zt, rt, 14, None)] + [(xt + d, zt, .075, 10, 3.80) for d in (-.60, .60)]:
        o = rond(x, z, r, n); haut = [(a, y_(dessus, b), b) for a, b in o]; trous[dessus].append([(s_(dessus, b), a) for a, b in o])
        if fond is None:                                                                                          # traverse jusqu'a la face tournee vers l'axe
            trous[dessous].append([(s_(dessous, b), a) for a, b in o]); p = p + paroi(haut, [(a, y_(dessous, b), b) for a, b in o], fin, 100)
        else:
            p = p + paroi(haut, [(a, fond, b) for a, b in o], fin, 110 + 10 * n) + plaque([o], lambda a, b, f=fond: (a, f, b), fin, 200 + 10 * n)
    for i in range(m):                                                                                            # flancs du bloc
        a, b = P[i], P[(i + 1) % m]; d = ((b[0] - a[0]) / L[i], (b[1] - a[1]) / L[i])
        p = p + plaque([[(0, x0 + c), (L[i], x0 + c), (L[i], x1 - c), (0, x1 - c)]] + trous.get(i, []), lambda s, x, a=a, d=d: (x, a[0] + s * d[0], a[1] + s * d[1]), fin, 10 + 5 * i)
    d = np.subtract(C.CP_PROFIL[6], C.CP_PROFIL[5]); d = -d / np.linalg.norm(d); n = np.array([d[1], -d[0]]); n = n if n[1] < 0 else -n      # long de la face inclinee, vers l'interieur
    for x, s in ((x0, 1), (x1, -1)):                                                                              # joues, avec trous taraudes et goupilles elastiques
        bords_ = []
        for k, h, prof, g in ((.75, .55, [(0, .115), (.02, .095), (.28, .095), (.33, 0)], 12), (1.72, .24, [(0, .075), (.02, .075), (.02, .035), (.22, .035), (.22, 0)], 10), (1.80, .56, [(0, .115), (.02, .095), (.28, .095), (.33, 0)], 12)):
            o = np.array(C.CP_PROFIL[6]) + d * k + n * h; bords_.append(cercle(*o, prof[0][1], g))
            p = p + revolution(prof, g, fin).T(np.array([[0, 0, s, x], [1, 0, 0, o[0]], [0, 1, 0, o[1]], [0, 0, 0, 1.0]]))
        p = p + plaque([Q] + bords_, lambda y, z, x=x: (x, y, z), fin, 60 + 5 * s) + paroi([(x, *q_) for q_ in Q], [(x + s * c, *q_) for q_ in P], fin, 80 + 5 * s)
    for x in C.BOSSE_VIS_X:
        p = p + boulon_y(x, C.BOSSE_VIS_Z, C.CP_PUITS[1] - .01, .46, .30)
    return p


'''+e.t[j:]
e.fin()
e=Ed("pieces_moyeu.py")
e.r('''from pieces_pale import mat_pale
''','''from pieces_pale import mat_pale
from formes import balaye, souple, bloc, rect
''')
e.r('''    for r0, r1 in ((6.86, 7.14), (7.32, 7.60)):
''','''    for r0, r1 in C.PISTES:
''')
e.t=e.t.rstrip("\n")+'''


def faisceaux_degivrage():
    """Par pale : collier noir autour du pied, gaine souple avec du mou, trois fils, barrette a bornes sur la face avant de la cloison [E].
    Pose de repos ; dans le repere local, x = tangente, y = vers le nez, z = rayon. La gaine suit la pale par un bout et la cloison par l'autre."""
    b = C.BETA_MILIEU * RAD; R = C.R_BARRETTE; noir = "caoutchouc"
    col = revolution([(7.50, 1.45), (7.50, 1.53), (7.53, 1.555), (7.71, 1.555), (7.74, 1.53), (7.74, 1.45)], 32, noir).T(tra(.058 * math.cos(b), .058 * math.sin(b)))      # le pied de pale est rond a cet endroit, decale de .058 in
    p = col + bloc(rect(.34, .30, .05), 1.50, 1.74, .04, noir).T(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 7.62], [0, 0, 0, 1.0]]))
    p = p + balaye(souple([(0, -1.60, 7.62), (.04, -1.88, 7.64), (.34, -2.10, 7.58), (.70, -2.28, 7.34), (.76, -2.42, 7.02), (.52, -2.51, 6.79), (.22, -2.57, 6.73), (.03, -2.61, 6.82), (0, -2.63, 6.92)], .24), .105, 8, noir)
    for t in (-.34, 0, .34):
        p = p + balaye(souple([(t * .12, -2.63, 6.90), (t * .7, -2.60, 7.02), (t, -2.61, 7.16), (t, -2.65, 7.26)], .16), .042, 6, noir)
        p = p + six_pans(.17, .08, fin="cadmium").T(np.array([[1, 0, 0, t], [0, 0, 1, -2.67], [0, -1, 0, R], [0, 0, 0, 1.0]]))
    dos = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, R], [0, 0, 0, 1.0]])
    p = p + bloc(rect(1.10, .40, .04), -2.862, -2.68, .025, "isolant").T(dos)
    for t in (-.51, -.17, .17, .51):
        p = p + boite((t - .02, t + .02), (-.17, .17), (-2.70, -2.61), "isolant").T(dos)
    return somme([p.T(mat_pale(k, 0)) for k in range(5)])
'''
e.fin()
e=Ed("construire.py")
e.r('''pose(bc, "BAGUE_DEGIVRAGE", E, "FIXE", "Bague collectrice du dégivrage électrique", "", -14.5, atlas="B", densite=.8)
''','''pose(bc, "BAGUE_DEGIVRAGE", E, "FIXE", "Bague collectrice du dégivrage électrique", "", -14.5, atlas="B", densite=.8)
pose(lisse(PM.faisceaux_degivrage(), 50), "FAISCEAUX_DEGIVRAGE", E, "FIXE", "Faisceaux du dégivrage des pales et barrettes à bornes", "", -12.0, atlas="B", densite=.5)
''')
e.r('''"Contrepoids : rappelle la pale vers le drapeau"''','''"Contrepoids en acier : rappelle la pale vers le drapeau"''')
e.r('''        a = -co[:, 1] / IN; w = np.clip((-2.08 - a) / (-2.08 - (C.ANNEAU_620["avant"] + .54)), 0, 1); paires = (("BETA", w), ("FIXE", 1 - w))
''','''        a = -co[:, 1] / IN; w = np.clip((-2.08 - a) / (-2.08 - (C.ANNEAU_620["avant"] + .54)), 0, 1); paires = (("BETA", w), ("FIXE", 1 - w))
    elif o.name == "FAISCEAUX_DEGIVRAGE":                     # collier et depart de gaine avec la pale, barrette avec la cloison
        w = np.clip((-co[:, 1] / IN + 2.60) / (2.60 - 1.76), 0, 1); w = w * w * (3 - 2 * w); th = np.degrees(np.arctan2(co[:, 2], co[:, 0]))
        paires = [("PALE_%d" % (k + 1), w * (np.abs((th - t + 180) % 360 - 180) < 36)) for k, t in enumerate(C.THETA_PALES)] + [("FIXE", 1 - w)]
''')
e.fin()
e=Ed("cuire.py")
e.r('''    "contrepoids": ((.115, .115, .12), .47, 1, .18, .10, ((.45, .45, .45), .55), .30),
''','''    "contrepoids": ((.31, .308, .30), .46, 1, .12, .10, ((.58, .575, .565), .50), .30),
''')
e.fin()
e=Ed("exporter.py")
e.r('''"CLOISON_AR": (.40, 0, 0), "BAGUE_DEGIVRAGE": (.42, .16, 0),''','''"CLOISON_AR": (.40, 0, 0), "BAGUE_DEGIVRAGE": (.42, .16, 0), "FAISCEAUX_DEGIVRAGE": (.40, 0, 0),''')
e.fin()

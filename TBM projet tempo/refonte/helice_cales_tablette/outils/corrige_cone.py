# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils")
from remplace import remplace
S = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/"
remplace(S + "pieces_cone.py", [
('''def secteur(q, interieur=False):
    """Un cinquieme de coque centre sur un plat. Coordonnees developpees (x = angle*R, y = arc)."""
''', '''M_COUPE = (10.0, 19.6)                   # arcs ou la peau exterieure est fendue dans la planche : trois morceaux, donc plus de pixels par pouce ; la laque y est unie et le relief plat, la couture ne se voit pas
M_DEDANS = 15.0                          # la face interieure n'existe qu'a partir de cet arc : plus en avant, aucun regard n'y arrive (essai de rayons de construire.py)


def secteur(q, interieur=False):
    """Un cinquieme de coque centre sur un plat. Coordonnees developpees (x = angle*R, y = arc)."""
'''),
('''    ys = [y for y in ys if y > 0.12]
    droite = [(d36, y) for y in ys if y < m0 - .18] + dec
''', '''    ys = [y for y in ys if y > 0.12]
    for m in () if interieur else M_COUPE:                         # une rangee de points exactement sur chaque couture de la planche
        ys[int(np.argmin(np.abs(np.array(ys) - m)))] = m
    droite = [(d36, y) for y in ys if y < m0 - .18] + dec
'''),
('''    vs, _, fs, *_ = delaunay_2d_cdt([Vector(p) for p in P], [], [list(range(len(B)))], 1, 1e-6)
''', '''    lignes = []
    for m in () if interieur else M_COUPE:                         # la couture est une suite d'aretes du maillage
        k = sorted((i for i, p in enumerate(P) if abs(p[1] - m) < 1e-9), key=lambda i: P[i][0]); lignes += list(zip(k[:-1], k[1:]))
    vs, _, fs, *_ = delaunay_2d_cdt([Vector(p) for p in P], lignes, [list(range(len(B)))], 1, 1e-6)
'''),
('''def coque(q=0, uv_ext=None, uv_int=None, uv_bord=None, fin="cone", epaisseur=None, nom="CONE_HELICE"):
    """Maillage Blender de la coque ; normales calculees sur la vraie meridienne."""
    e = C.E_CONE if epaisseur is None else epaisseur
    Vx, Fx, libre = secteur(q); Vi, Fi, _ = secteur(q, True)
    V, F, N, UV, MF = [], [], [], [], []; o = 0
    uv_ext = uv_ext or (lambda x, y: (x + 7, y)); uv_int = uv_int or (lambda x, y: (x + 22, y)); uv_bord = uv_bord or (lambda s, k: (30 + k * e, s))
    for th in C.THETA_PLATS:
        P, n = sur_cone(Vx[:, 0], Vx[:, 1], th); V.append(P)
        for f in Fx:
            # vu de l'exterieur, x (angle) a droite et y (arc) vers l'arriere : sens inverse
            g = f[::-1]; F.append(tuple(i + o for i in g)); N += [n[i] for i in g]; UV += [uv_ext(*Vx[i]) for i in g]; MF.append(0)
        o += len(P)
        P, n = sur_cone(Vi[:, 0], Vi[:, 1], th, e); V.append(P)
        for f in Fi:
            F.append(tuple(i + o for i in f)); N += [-n[i] for i in f]; UV += [uv_int(*Vi[i]) for i in f]; MF.append(1)
        o += len(P)
        L = np.array(libre); Pe, ne = sur_cone(L[:, 0], L[:, 1], th); Pi, _ = sur_cone(L[:, 0], L[:, 1], th, e); m = len(L)
        V += [Pe, Pi]; T = np.gradient(Pe, axis=0); nb = np.cross(T, ne); nb /= np.linalg.norm(nb, axis=1)[:, None]
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Pe, axis=0), axis=1))])
        c = (Pe.mean(0) - Pe[m // 2]); sg = 1.0
        for i in range(m - 1):
            f = (i, i + 1, m + i + 1, m + i); g = np.cross(Pe[i + 1] - Pe[i], Pi[i] - Pe[i])
            if np.dot(g, nb[i]) < 0:
                f = f[::-1]
            F.append(tuple(k + o for k in f)); N += [nb[k % m] for k in f]; UV += [uv_bord(s[k % m], k // m) for k in f]; MF.append(2)
        o += 2 * m
''', '''ILOTS = ("nez", "milieu", "arriere", "dedans", "bord0", "bord1", "bord2")      # morceaux de la planche du cone


def uv_brut(k, x, y):
    """Place en pouces, avant rangement, du point (x, y) du morceau k : morceaux ecartes de 20 pouces. Le dedans, noir mat et dans l'ombre, est moins fin que le dehors."""
    return (x * .55 + 60, y * .55) if k == "dedans" else (x + 20 * ILOTS.index(k), y)


def uv_range(A):
    """Placement range par construire.py : A[morceau] = (a, b, c, d, e, f), u = a x + b y + c, v = d x + e y + f. Garde dans la scene du fichier maitre (UV_CONE), pour les niveaux lointains."""
    return lambda k, x, y: (A[k][0] * x + A[k][1] * y + A[k][2], A[k][3] * x + A[k][4] * y + A[k][5])


def releve_uv(avant, apres):
    """Transformation de chaque morceau, a partir des UV de la coque avant et apres rangement."""
    A = {}; k = np.round(avant[:, 0] / 20).astype(int)
    for i, nom in enumerate(ILOTS):
        g = k == i; x, y = (avant[g, 0] - 60) / .55 if nom == "dedans" else avant[g, 0] - 20 * i, avant[g, 1] / (.55 if nom == "dedans" else 1); M = np.c_[x, y, np.ones(len(x))]
        S = np.linalg.lstsq(M, apres[g].astype(float), rcond=None)[0]; assert np.abs(M @ S - apres[g]).max() < 2e-4, (nom, np.abs(M @ S - apres[g]).max()); A[nom] = [float(z) for z in S.T.ravel()]
    return A


def coque(q=0, uv=uv_brut, fin="cone", epaisseur=None, nom="CONE_HELICE", casse=.016):
    """Maillage Blender de la coque ; normales calculees sur la vraie meridienne. casse : au premier niveau, l'arete exterieure de la tole est cassee de 0,4 mm, avec des normales continues."""
    e = C.E_CONE if epaisseur is None else epaisseur; casse = casse if q == 0 else 0.0
    Vx, Fx, libre = secteur(q); Vi, Fi, _ = secteur(q, True)
    if q < 2:                                                      # dedans : seulement la ou un regard peut arriver
        Fi = [f for f in Fi if sum(Vi[i][1] for i in f) / 3 > M_DEDANS]; u = sorted({i for f in Fi for i in f}); rang = {a: b for b, a in enumerate(u)}; Vi = Vi[u]; Fi = [tuple(rang[i] for i in f) for f in Fi]
    V, F, N, UV, MF = [], [], [], [], []; o = 0; L = np.array(libre); m = len(L); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))])
    c1, c2 = (next(i for i in r if L[i][1] > M_TOTAL - .15) for r in (range(m), range(m - 1, -1, -1)))      # coins arriere : la bande du bord est coupee en trois dans la planche
    kn = lambda y: "nez" if y < M_COUPE[0] else "milieu" if y < M_COUPE[1] else "arriere"; bords_ = [int(np.argmin(np.hypot(*(Vx - p).T))) for p in L]
    for th in C.THETA_PLATS:
        Pe, ne = sur_cone(L[:, 0], L[:, 1], th); Pi, _ = sur_cone(L[:, 0], L[:, 1], th, e); T = np.gradient(Pe, axis=0)
        for i, a in ((0, th + 36), (-1, th - 36)):                 # au milieu avant d'une decoupe, le bord est d'equerre au meridien : pas de pli entre deux secteurs
            T[i] = (math.sin(a * RAD), -math.cos(a * RAD), 0)
        nb = np.cross(T, ne); nb /= np.linalg.norm(nb, axis=1)[:, None]; nb *= np.sign((nb * (Pe - Pe.mean(0) * (1, 1, 1))).sum()) if False else 1.0
        nb = nb if nb[m // 2][2] < 0 else -nb                      # au milieu du bord arriere, elle regarde vers l'arriere : partout, elle sort de la matiere
        P, n = sur_cone(Vx[:, 0], Vx[:, 1], th)
        if casse:
            P[bords_] = Pe - casse * nb
        V.append(P)
        for f in Fx:
            # vu de l'exterieur, x (angle) a droite et y (arc) vers l'arriere : sens inverse
            g = f[::-1]; k = kn(sum(Vx[i][1] for i in g) / 3); F.append(tuple(i + o for i in g)); N += [n[i] for i in g]; UV += [uv(k, *Vx[i]) for i in g]; MF.append(0)
        o += len(P)
        P, n = sur_cone(Vi[:, 0], Vi[:, 1], th, e); V.append(P)
        for f in Fi:
            F.append(tuple(i + o for i in f)); N += [-n[i] for i in f]; UV += [uv("dedans", *Vi[i]) for i in f]; MF.append(1)
        o += len(P)
        R_, R_n, larg = ([Pe - casse * nb, Pe - casse * ne, Pi], [ne, nb, nb], (0, .045, .045 + e)) if casse else ([Pe, Pi], [nb, nb], (0, e)); V += R_
        for r in range(len(R_) - 1):
            for i in range(m - 1):
                f = (r * m + i, r * m + i + 1, (r + 1) * m + i + 1, (r + 1) * m + i); g = np.cross(R_[r][i + 1] - R_[r][i], R_[r + 1][i] - R_[r][i])
                if np.dot(g, R_n[r][i] + R_n[r + 1][i]) < 0:
                    f = f[::-1]
                k_ = "bord%d" % (0 if i < c1 else 1 if i < c2 else 2); F.append(tuple(k + o for k in f)); N += [R_n[k // m][k % m] for k in f]; UV += [uv(k_, larg[k // m], s[k % m]) for k in f]; MF.append(2)
        o += len(R_) * m
'''),
('''PX_CONE = 66.0                           # pixels par pouce sur la coque, atlas 2048


def uvc(x, y, x0, px):
    return (x0 + x * px) / 2048, (2048 - 12 - y * px) / 2048


UV_CONE = dict(uv_ext=lambda x, y: uvc(x + 6.4, y, 6, PX_CONE), uv_int=lambda x, y: uvc(x + 6.4, y, 862, PX_CONE * .5),
               uv_bord=lambda s, k: ((1300 + 9 * k) / 2048, (12 + s * 50) / 2048))


''', ''),
])
remplace(S + "pieces_cone.py", [('''; nb *= np.sign((nb * (Pe - Pe.mean(0) * (1, 1, 1))).sum()) if False else 1.0
''', '''
''')])

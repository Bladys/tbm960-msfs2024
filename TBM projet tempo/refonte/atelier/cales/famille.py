# -*- coding: utf-8 -*-
"""Famille « cales de roue » : deux jeux de deux cales reliees par une corde, un pour la roue avant, un pour chaque roue principale."""
NOM, TITRE, RACINE, COLLECTION = "cales", "Cales de roue", "SOL", "CALES_DE_ROUE"
MODULES = ["blocs"]
ATLAS = (("P", "CALES", 2048),)
MINI = dict(P=.06); BUDGET = dict(blocs=48000)
CLES = dict(pose=0.0); ANIMS = dict(pose=("CALES_POSE", 10)); GOUV, LIMITES = (), {}      # aucune partie mobile : les cales se montrent ou se cachent
CACHES, JEUX, MOITIE = {}, {}, ""      # reliefs fins de la corde : cartes entieres, pas a la moitie
_P, _A = (4, 2.5, 0), (4, 2.5, 60)
VUES = dict(PR=(_P, (.75, .5, .8), 34), PR_DESSUS=(_P, (0, 1, .001), 36), PR_G=(_P, (1, .12, 0), 32), PR_BOUT=((5.5, 2.4, 9), (1, .15, .25), 9), PR_NOEUD=((-7, 2.2, 9), (-1, .35, .5), 7), PR_FLANC=((0, 2.6, 9), (0, .45, 1), 14), AV=(_A, (.75, .5, .8), 34), AV_DESSUS=(_A, (0, 1, .001), 36), PRODUIT=((3, 1.5, 9), (.86, .52, .66), 17))
FINITIONS = {                                                                     # nom : couleur lineaire, rugosite, metal, variations, usure d'arete (couleur, force), crasse, libelle
    "cale_caoutchouc": ((.0122, .0123, .0126), .72, 0, .04, .02, ((.072, .069, .064), .80), .0, "caoutchouc vulcanisé noir"),
    "ruban_reflechissant": ((.780, .270, .0045), .38, 0, .01, .02, ((.62, .26, .012), .10), .0, "ruban rétroréfléchissant orange à nid d'abeille"),
    "corde_jaune": ((.740, .375, .0030), .50, 0, .02, .03, ((.72, .42, .015), 0), .0, "toron jaune en polypropylène"),
    "corde_noire": ((.0125, .0127, .0132), .52, 0, .04, .03, ((.045, .045, .046), 0), .0, "toron noir en polypropylène"),
    "acier_galva": ((.330, .336, .342), .56, 1, .05, .05, ((.42, .42, .42), .20), .055, "acier galvanisé"),
}
GRAIN = {"cale_caoutchouc": ("grain", .075, .0024)}                                  # peau du moule : grain fin et mat
ARRONDI = {"cale_caoutchouc": .030, "ruban_reflechissant": .008, "corde_jaune": .004, "corde_noire": .004, "acier_galva": .015}
LISSAGE = {"CALE_PR_CORDE": 75, "CALE_AV_CORDE": 75}                                 # tube a trois lobes, rond a l'ombrage
_AV = lambda n, o: "CALE_AV_" in n
_PR = lambda n, o: "CALE_PR_" in n
_S = (34, 12, 4, 1.2, 0)
MODELES = {"TBM960_CALES_AVANT": dict(cote="", pieces=_AV, seuils=_S, origine=(0, 0, 60.0)), "TBM960_CALES_GAUCHE": dict(cote="", pieces=_PR, seuils=_S), "TBM960_CALES_DROITE": dict(cote="", pieces=_PR, seuils=_S, tour=180)}      # roue droite : le meme jeu retourne, la corde reste vers l'exterieur
REGLAGES = ((("CALE_PR_BLOC", "CALE_AV_BLOC"), dict(niv=5, part2=.12)), (("CALE_PR_RUBAN", "CALE_AV_RUBAN"), dict(part2=.10, petit2=0.0, surface2=0.0)), (("CALE_PR_CORDE", "CALE_AV_CORDE"), dict(part1=.42)))


def _bloc_loin(cle, bout):
    """niveaux 3 et 4 : prisme net a deux flancs, sans dessous ; le ruban a sa propre forme (_ruban_loin)"""
    def f(q):
        if q < 3: return None
        import numpy as np, cotes_cales as G
        M = G.place(cle, bout); L2 = G.LONG / G.IN / 2; (u0, z0), (u1, z1) = (69.5, 4.0), (8.0, 128.0); p = lambda x, u, z: G.applique(M, (x, z / 25.4, u / 25.4)); R = []
        for s in (1, -1): P = [p(L2 * s, u0 * s, z0), p(-L2 * s, u0 * s, z0), p(-L2 * s, u1 * s, z1), p(L2 * s, u1 * s, z1)][::-1]; R.append((P, p(0, 54 * s, 38)))
        P = [p(L2, u1, z1), p(-L2, u1, z1), p(-L2, -u1, z1), p(L2, -u1, z1)][::-1]; R.append((P, sum(P) / 4))
        for s in (1, -1): P = [p(L2 * s, u, z) for u, z in ((u0, z0), (u1, z1), (-u1, z1), (-u0, z0))]; R.append((P if s < 0 else P[::-1], p(L2 * s, 40, 25)))
        return R
    return f


def _ruban_loin(cle, bout):
    """niveaux 3 et 4 : un rectangle jaune par flanc, 3 mm devant la pente"""
    def f(q):
        if q < 3: return None
        import cotes_cales as G
        M = G.place(cle, bout); L2 = (G.RUBAN[1] - G.RUBAN[0]) / G.IN / 2; xm = sum(G.RUBAN) / 2 / G.IN; p = lambda x, u, z: G.applique(M, (x, z / 25.4, u / 25.4)); (ub, zb), (uh, zh) = G.flanc(14.0, 3.0), G.flanc(-14.0, 3.0); R = []
        for s in (1, -1): P = [p(xm + L2 * s, ub * s, zb), p(xm - L2 * s, ub * s, zb), p(xm - L2 * s, uh * s, zh), p(xm + L2 * s, uh * s, zh)][::-1]; R.append((P, sum(P) / 4))
        return R
    return f


def _corde_loin(cle):
    """niveaux 2 et 3 : un simple tube et deux petites boules pour les noeuds ; au niveau 2, un troncon sur trois est noir, comme le toron noir vu de loin ; au niveau 4, plus de corde"""
    def f(q):
        if q < 2: return None
        if q > 3: return []
        import numpy as np, cotes_cales as G
        R = []; r = G.D_CORDE * .46; n = 4 if q == 2 else 3
        for nl, C in enumerate(G.corde(cle)):
            T = G.torons(C, (1.3, .4, 2.6)[nl]); noir, jaune = next(P for P, c in T if c == "n"), np.vstack([P for P, c in T if c == "j"])
            if nl != 1:                                                           # noeud : petite boule a huit faces
                o = C.mean(0); e = np.ptp(C, axis=0) / 2 * .85; dirs = [(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0)]; k = 0
                for i in range(4):
                    for z in (1, -1):
                        a, b, h = (o + e * np.array(v, float) for v in (dirs[i], dirs[(i + 1) % 4], (0, 0, z))); P = np.array((a, b, h) if z > 0 else (b, a, h)); m = P.mean(0); d = np.cross(P[1] - P[0], P[2] - P[0]); d /= np.linalg.norm(d); s_ = noir if q == 2 and k in (0, 5) else jaune; j = np.argmax((s_ - o) @ d - .3 * np.linalg.norm(np.cross(s_ - m, d), axis=1)); R.append((P, s_[j] + d * G.R_TORON)); k += 1
                continue
            pas = G.PAS_CORDE / 3 * 1.5 if q == 2 else 2.6; Q = G.pas_constant(C, pas); t = np.gradient(Q, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); A = np.cross(t, (0, 1, 0)); A /= np.linalg.norm(A, axis=1, keepdims=True); B = np.cross(A, t); an = [lambda i, k=k: Q[i] + r * (np.cos(2 * np.pi * k / n + .6) * A[i] + np.sin(2 * np.pi * k / n + .6) * B[i]) for k in range(n)]
            for i in range(len(Q) - 1):
                for k in range(n): P = [an[k](i), an[k](i + 1), an[(k + 1) % n](i + 1), an[(k + 1) % n](i)]; m = sum(P) / 4; s_ = noir if q == 2 and i % 3 == 2 else jaune; j = np.argmin(np.linalg.norm(s_ - m, axis=1)); R.append((P, s_[j] + (0, G.R_TORON, 0)))
        return R
    return f


LOINTAINS = {}
for _c in ("AV", "PR"):
    LOINTAINS["CALE_%s_CORDE" % _c] = _corde_loin(_c)
    for _n, _b in (("AVANT", 1), ("ARRIERE", -1)): LOINTAINS["CALE_%s_BLOC_%s" % (_c, _n)] = _bloc_loin(_c, _b); LOINTAINS["CALE_%s_RUBAN_%s" % (_c, _n)] = _ruban_loin(_c, _b); LOINTAINS["CALE_%s_RONDELLE_%s" % (_c, _n)] = lambda q: [] if q > 2 else None


def _clics(cle, a0):
    """deux boites par cale, un peu plus grandes que le bloc mais toujours hors du pneu : une basse, contre le pneu, une haute qui commence au-dela de son rayon ; memes boites pour retirer et pour poser"""
    import cotes_cales as G
    d = G.ecart(cle); r, h = G.ROUES[cle]["r"], G.ROUES[cle]["pose"]; x = (-G.LONG / G.IN / 2 - 1.6 + G.DECALE[cle], G.LONG / G.IN / 2 + 3.2 + G.DECALE[cle]); y1 = 2.2; s0, s1, s2 = (r * r - (h - y1) ** 2) ** .5 + .1, r + .1, d + 4.2; assert s0 < d - 1.4 and s1 < d + .6, (cle, s0, s1, d); R = []
    for s in (1, -1): R += [(x, (.05, y1), tuple(sorted((a0 + s * s0, a0 + s * s2)))), (x, (y1, 6.4), tuple(sorted((a0 + s * s1, a0 + s * s2))))]
    return R


CLICS = {"TBM960_CALES_AVANT": {"CALES_RETIRER": _clics("AV", 60.0), "CALES_POSER": _clics("AV", 60.0)}, "TBM960_CALES_GAUCHE": {"CALES_RETIRER": _clics("PR", 0.0), "CALES_POSER": _clics("PR", 0.0)}, "TBM960_CALES_DROITE": {"CALES_RETIRER": _clics("PR", 0.0), "CALES_POSER": _clics("PR", 0.0)}}
FICHIER = "TBM960_CALES.blend"
CAMERA = ((1.05, -1.25, .75), (.05, -.80, .02), 40, (.05, -.8, .05), .9)


def POINTS_DE_VUE():
    """les cales posent sur le sol : on ne les voit jamais de dessous"""
    import numpy as np
    def dome(n, r, c): i = np.arange(n) + .5; ph = np.pi * (1 + 5 ** .5) * i; z = 1 - i / n * .985; s = np.sqrt(1 - z * z); return np.stack([c[0] + r * s * np.cos(ph), c[1] + r * z, c[2] + r * s * np.sin(ph)], 1)
    return [({}, np.vstack([dome(110, r, (3, .3, a)) for a in (0, 60) for r in (44, 22)]))]


def PLACES_VISIONNEUR():
    """les trois jeux a leur place sur l'avion, repere H en pouces : (cle, filtre, matrice vers H, groupe du visionneur, noeud que suit le jeu, cote) ; hauteurs prises jambe au repos de chaque fichier : amortisseur pose pour la roue avant, detendu pour le train principal"""
    import numpy as np
    def T(x, y, a, tour=0): c = -1.0 if tour else 1.0; return np.array([[c, 0, 0, x], [0, 1, 0, y], [0, 0, c, a], [0, 0, 0, 1.0]])
    return [("AV", _AV, T(0, -54.0, -46.30 - 60.0), "CALES", "T_COULISSANT", ""), ("G", _PR, T(76.26, -51.087 - 7.5, -161.08), "CALES_TRAIN", "aile:COULISSE", ""), ("D", _PR, T(-76.26, -51.087 - 7.5, -161.08, 1), "CALES_TRAIN", "aile:COULISSE", "d")]


def GROUPE_VISIONNEUR(n, o): return "CALES"

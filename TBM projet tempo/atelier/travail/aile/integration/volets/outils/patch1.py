# -*- coding: utf-8 -*-
"""remplace ou s'arrete : modules du mecanisme (mes fichiers), premiere passe"""
import os, sys, shutil, time
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
def patch(f, L):
    s = open(D + f, encoding="utf-8", newline="").read(); crlf = "\r\n" in s; s = s.replace("\r\n", "\n")
    for a, b in L:
        n = s.count(a)
        if n != 1: print("ARRET", f, n, "fois :", a[:110]); sys.exit(1)
        s = s.replace(a, b)
    compile(s, f, "exec"); t = D + f + ".neuf"; open(t, "w", encoding="utf-8", newline="").write(s.replace("\n", "\r\n") if crlf else s); os.replace(t, D + f); print("ecrit", f, len(s))
if __name__ == "__main__":
    patch("mouv_aile_mecavolet.py", [
        ('bande=oblong(R_C, DG + 5.5, DG + 5.5, *GLISSE["C"], pas=3.0)', 'bande=oblong(R_C, DG + 4.0, DG + 4.0, *GLISSE["C"], pas=3.0)'),
        ('v=coins([(-222, 272.4, 7), (-186, 252, 30), (-126, 241.6, 9), (-140, 280.5, 9), (-222, 281, 5)])', 'v=coins([(-222, 271.6, 5), (-186, 252, 30), (-126, 241.6, 9), (-140, 280.5, 9), (-222, 281, 3.4)])'),
        ('[(3, 294.6, 2.4), (-60, 307.6, 5), (-69, 300, 5)]', '[(1.5, 295.0, 4.0), (-60, 307.6, 5), (-69, 300, 5)]')])
    patch("pieces_aile_mecavolet.py", [
        # ---- ecrou : son nez et sa bague touchaient l'ame du chariot interieur (0,9 mm)
        ('n0, rn, x1, r1 = (-25.5, 9.6, 17.0, 9.8) if I else (-16.0, 8.4, 13.6, 8.6)', 'n0, rn, x1, r1 = (-25.5, 8.7, 17.0, 9.0) if I else (-16.0, 8.2, 13.6, 8.6)'),
        ('(-c - 1.5, rn + .8), (-c + .5, rn + .8)', '(-c - 1.5, rn + .5), (-c + .5, rn + .5)'),
        ('rev([(-.5, 0), (-.5, 6.4), (.75, 6.4), (.75, 4.55)', 'rev([(-.5, 0), (-.5, 6.4), (.5, 6.4), (.5, 4.55)'),
        # ---- axes : ecrou externe plus bas (il touchait la plaque de bout), entretoises arretees dans la patte du volet
        ('+ crenele(15.0, 6.6, 4.6).T(m(s, h, -12.4, -1, ', '+ crenele(15.0, 6.6 if k == "I" else 5.8, 4.6).T(m(s, h, -12.4, -1, '),
        ('else p + rev([(29.9, 0), (29.9, 6.0), (34.6, 6.0), (34.6, 0)], 10, "visserie")', 'else p + rev([(29.9, 0), (29.9, 6.0), (32.4 if k == "E" and i else 34.6, 6.0), (32.4 if k == "E" and i else 34.6, 0)], 10, "visserie")'),
        # ---- verin externe : carter, bride, cable
        ('I4, 8.6 * K, 33.5 * K, 3.0 * K)', 'I4, (8.6 if k == "I" else 9.4) * K, 33.5 * K, 3.0 * K)'),
        ('rq, yb = (1.6, -.6) if I else (4.5, 8.6)', 'rq, yb = (1.6, -.6) if I else (5.5, 11.0)'),
        ('externe : bas de la bride rogne de 8 mm, au ras de la peau (le carenage passe la)', 'externe : bas de la bride rogne de 11 mm, au ras de la peau (le carenage passe la)'),
        ('def _sortie_cable(dehors=5.0):', 'def _sortie_cable(dehors=9.0):'),
        # ---- etrier du verin externe : plus plat, la platine du capteur passe devant
        ('S["l"] / 2, S["h"] / 2; xd = l if k == "I" else 4.0;', 'S["l"] / 2, S["h"] / 2; zp = 10.4 if k == "I" else 8.7; xd = l if k == "I" else 4.0;'),
        ('(-l, h, 8)], 30), 7.06, 10.4, fin="train_blanc", ch=.7).T(MR[k] @ R)', '(-l, h, 8)], 30), 7.06, zp, fin="train_blanc", ch=.7).T(MR[k] @ R)'),
        ('(0, h, 0)], 30), 7.06, 8.4, fin="train_blanc", ch=.3).T(MR[k] @ R)', '(0, h, 0)], 30), 7.06, 8.0, fin="train_blanc", ch=.3).T(MR[k] @ R)'),
        ('n=12).T(Mk(s, y, 8.4)) if k == "E" and i % 2 else p + hexa(8.0, 3.8, 1.8, "visserie", 5.6).T(Mk(s, y, 10.3))', 'n=12).T(Mk(s, y, 8.0)) if k == "E" and i % 2 else p + hexa(8.0, 3.8, 1.8, "visserie", 5.6).T(Mk(s, y, zp - .1))'),
        ('(6.4, 8.2)], .5, 1.0, fin="pion_raye").T(Mk(s, y, 10.3))', '(6.4, 8.2)], .5, 1.0, fin="pion_raye").T(Mk(s, y, zp - .1))'),
        ('blo([(-19, 10.2), (-12.4, 10.2), (-12.4, 24.2)', 'blo([(-19, 8.5), (-12.4, 8.5), (-12.4, 24.2)'),
        ('e = MV["E"] @ np.array([*(_sortie_cable(0) * K), 1.0]); e = (np.linalg.inv(MR["E"]) @ e)[:3] / K; p = p + (rev([(.3, 9.6), (.3, 15.0), (1.6, 15.0), (3.4, 13.0), (4.4, 10.6), (4.0, 9.6)], 16, "caoutchouc_noir", ferme=True) + rev([(.2, 0), (.2, 10), (.7, 10), (.7, 0)], 12, "fond_vis")).T(loc("E", S_LONG["E"], e[1], e[2], (1, 0, 0)))      # passe-fil du cable dans le longeron',
         'p = p + (rev([(-3.3, 8.2), (-3.3, 9.2), (.25, 9.2), (.25, 13.6), (1.5, 13.6), (3.0, 12.2), (3.8, 10.0), (3.4, 8.2)], 16, "caoutchouc_noir", ferme=True) + rev([(-14, 0), (-14, 9.1), (-3.2, 9.1), (-3.2, 8.0), (-13, 8.0), (-13, 0)], 14, "caoutchouc_noir")).T(loc("E", S_LONG["E"], *TROU_CABLE, (1, 0, 0)))      # passe-fil dans le trou du longeron (AILE_LONGERON_AR est perce la, rayon 9,5) et manchon ferme derriere : le cable y monte de 4,5 mm quand le verin pivote'),
        ('rev([(4.6 if k == "I" else 9.9, 0), (4.6 if k == "I" else 9.9, 6.4), (7.4 if k == "I" else 11.2, 6.4), (7.4 if k == "I" else 11.2, 4.6)', 'rev([(4.6 if k == "I" else 8.4, 0), (4.6 if k == "I" else 8.4, 6.4), (7.4 if k == "I" else 11.0, 6.4), (7.4 if k == "I" else 11.0, 4.6)'),
        # ---- bielles
        ('r=12.0 if i == 4 else 21.5) + rev([(z0 + 54, 0)', 'r=11.0 if i == 4 else 21.5) + rev([(z0 + 54, 0)'),
        ('p = _joint(z0, 1, n=8 if i == 0 else 12, r=19.8 if i == 1 else 21.5) + _joint(z1, -1, n=8 if i == 0 else 12, r=', 'p = _joint(z0, 1, i > 0, n=8 if i == 0 else 12, r=19.8 if i == 1 else 21.5) + _joint(z1, -1, i > 0, n=8 if i == 0 else 12, r='),
        # ---- ferrures des paliers : pied et bas au-dessus de la doublure et des semelles du longeron
        ('def ferrure(j):', '''def _plancher(M, X, z, jeu):
    """hauteur Y (mm, repere M) du point (X, z) situe `jeu` pouces au-dessus de la face exterieure de la peau d'intrados"""
    y = -40.0
    for _ in range(8): P = (M @ np.array([X * K, y * K, z * K, 1.0]))[:3]; y += (float(G.y_bas(float(P[0]), float(P[2]))) + jeu - float(P[1])) / float(M[1, 1]) * 25.4
    return y


def ferrure(j):'''),
        ('- P[2]) * 25.4 + .6; hb = lambda X:', '- P[2]) * 25.4 + 2.9; hb = lambda X:'),
        ('    C = [(av, -46 * f), (av + 26, -46 * f), (ar - 4, -26 * f), (ar, -20 * f), (ar, hb(ar)), (av, hb(av))]; arcb =', '''    bas = lambda X, y, z=17.4: max(y, _plancher(M, X, z, .25 if X < av + 24 else .19))      # au-dessus de la semelle du longeron, puis de la doublure : les ferrures 3 et 4 sortaient de l'aile de 6 et 11 mm
    C = [(av, bas(av, -46 * f), 2), (av + 23, bas(av + 23, -46 * f), 3), (av + 27, bas(av + 27, -46 * f), 3), (ar - 4, bas(ar - 4, -26 * f), 5), (ar, bas(ar, -20 * f), 5), (ar, hb(ar), 5), (av, hb(av), 5)]; arcb ='''),
        ('T1 = coins([(-54 * f, -36 * f, 5), (-33, 1, 5)] + arcb(28, 186, 252, 4)[1:] + [(-3, -30 * f, 4), (-20, -35 * f, 6)], 30);', 'q = max(-36 * f, bas(-30, -99) + 5.5); T1 = coins([(-54 * f, q, 5), (-33, 1, 5)] + (arcb(28, 186, 252, 4)[1:] + [(-3, -30 * f, 4), (-20, max(-35 * f, q), 6)] if q < -27 else arcb(28, 186, 180 + math.degrees(math.asin((-1.5 - q) / 28)), 3)[1:]), 30);'),
        ('else: F = [(coins([(av + 9, -28 * f, 9), (ar - 15, -16 * f, 9),', 'else: F = [(coins([(av + 9, max(-28 * f, bas(av + 9, -99) + 6), 9), (ar - 15, max(-16 * f, bas(ar - 15, -99) + 6), 9),'),
        ('p = plaque(coins([(*c, 5) for c in C], 46), 16.3, 18.4, F,', 'p = plaque(coins(C, 46), 16.3, 18.4, F,'),
        ('    z0, z1 = -44 * f, hb(av) - 2; p = p + blo(', '    z0, z1 = max(-44 * f, bas(av, -99, 35)), hb(av) - 2; p = p + blo('),
        # ---- chapes
        ('S_LONG = dict(I=-333.1, C=-285.4, E=-232.8)', 'TROU_CABLE = (291.2, -101.5)                                                         # (h, t) du trou du longeron ou passe le cable du verin externe\nS_LONG = dict(I=-333.1, C=-285.4, E=-232.8)'),
        ('''    p = Piece(); L = [("I", (-309, 552), FO.enveloppe([(-309, 552, 10.5), (-331, 557, 2), (-331, 541, 2)], 12)), ("I", (-296, 399), FO.enveloppe([(-296, 399, 11.5), (-331, 414, 2), (-331, 384, 2)], 12)),
                     ("E", (-209, 336), FO.enveloppe([(-209, 336, 10.5), (-231, 349, 2), (-231, 324, 2)], 12)), ("E", (-208, 216), [(-232.8, 247), (-224.0, 243.4), (-218.2, 214.5), (-214, 207.6), (-206, 206.0), (-199.6, 211), (-198.6, 219), (-212, 262), (-232.8, 276)])]
    for k, (s, h), C in L:
        x0 = S_LONG[k]; M = MR[k]''',
         '''    # (rail, trou de l'oreille, contour des joues, decalage devant l'aile verticale de la semelle, bord de la platine cote fuselage) ; en haut du rail interne la paroi d'emplanture est a 16 mm du rail ; en bas du rail externe les joues contournent l'aile horizontale de la semelle
    p = Piece(); L = [("I", (-309, 552), FO.enveloppe([(-309, 552, 10.5), (-331, 557, 2), (-331, 541, 2)], 12), 2.7, -14.6), ("I", (-296, 399), FO.enveloppe([(-296, 399, 11.5), (-331, 414, 2), (-331, 384, 2)], 12), 0, -22),
                     ("E", (-209, 336), FO.enveloppe([(-209, 336, 10.5), (-231, 344.5, 2), (-231, 324, 2)], 12), 0, -22), ("E", (-208, 216), [(-232.8, 247.6), (-207.6, 243.4), (-207.6, 237.4), (-216.8, 227), (-218.2, 214.5), (-214, 207.6), (-206, 206.0), (-201.5, 211), (-202, 222), (-198, 238), (-204, 258), (-232.8, 276)], 2.7, -22)]
    for k, (s, h), C, d, tb in L:
        x0 = S_LONG[k] + d; M = MR[k]'''),
        ('blo(coins([(-22, y0, 4), (22, y0, 4), (22, y1, 4), (-22, y1, 4)], 46), x0 + .3, x0 + 4.6,', 'blo(coins([(tb, y0, 4), (22, y0, 4), (22, y1, 4), (tb, y1, 4)], 46), x0 + .3, x0 + 4.6,'),
        ('        for t in (-17, 17): p = p + hexa(8.0, 3.6, 1.8, "cadmium_jaune").T(M @ FO.repere(((x0 + 4.5) * K, (y0 + y1) / 2 * K, t * K), (1, 0, 0)))', '        for t, e in ((-17, 0), (17, 0)) if tb < -20 else ((17, 4.8), (17, -4.8)): p = p + hexa(8.0, 3.6, 1.8, "cadmium_jaune").T(M @ FO.repere(((x0 + 4.5) * K, ((y0 + y1) / 2 + e) * K, t * K), (1, 0, 0)))'),
        ('+ hexa(11.0, 5.4, 2.4, "acier_usine", 7.0, 4.0).T(loc(k, s, h, -11.5, (0, 0, -1)))', '+ (hexa(11.0, 5.4, 2.4, "acier_usine", 7.0, 4.0) if tb < -20 else hexa(11.0, 2.8, 0, "acier_usine", 7.0)).T(loc(k, s, h, -11.5, (0, 0, -1)))'),
        # ---- semelle du carenage externe fixe
        ('30), 0, 1.4, fin="fuselage_ext", ch=.3)); o = np.array([1, 0, 0]);', '30), 0, 1.4, fin="fuselage_ext", ch=.3), .6); o = np.array([1, 0, 0]);'),
    ])

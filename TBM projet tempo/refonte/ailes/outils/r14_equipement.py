# -*- coding: utf-8 -*-
"""equipements : radome aux cotes reparties (60 au raccord, 30 puis 15 pres du nez : jamais plus de 6 degres entre deux faces), pitot a 16 cotes, purges a 26, petites vis a 8, mastic a deux bandes, coques de la nacelle un peu moins denses."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
F = R + "/aile/pieces_aile_equipement.py"
change(F, apres={"PAS_F": '''

def calotte(P, n0, fin):
    """bout d'une surface de revolution [(z, r)] jusqu'a l'axe, dont le nombre de cotes baisse de moitie quand la normale est assez couchee vers l'axe : au nez, 60 cotes ne se voient pas. Le premier anneau a n0 cotes (memes places que revolution). Image a plat, comme vue de face"""
    V, F, U = [], [], []; n = n0; prec = None; pente = [math.degrees(math.atan2(a[1] - b[1], b[0] - a[0])) for a, b in zip(P[:-1], P[1:])]; dec = 40.0
    def anneau(z, r, k): o = len(V); V.extend((r * math.cos(2 * PI * j / k), r * math.sin(2 * PI * j / k), z) for j in range(k)); return o
    prec = anneau(*P[0], n)
    for i, (z, r) in enumerate(P[1:-1], 1):
        m = n // 2 if n % 2 == 0 and 360.0 / (n // 2) * math.cos(math.radians(pente[i - 1])) <= 6.1 and n > 15 else n; o = anneau(z, r, m)
        if m == n: F += [(prec + j, prec + (j + 1) % n, o + (j + 1) % n, o + j) for j in range(n)]
        else:
            for j in range(m): a, b, c_ = prec + 2 * j, prec + 2 * j + 1, prec + (2 * j + 2) % n; F += [(a, b, o + j), (b, o + (j + 1) % m, o + j), (b, c_, o + (j + 1) % m)]
        prec, n = o, m
    V.append((0.0, 0.0, P[-1][0])); F += [(prec + j, prec + (j + 1) % n, len(V) - 1) for j in range(n)]; U = [[(dec + V[k][0], V[k][1]) for k in f] for f in F]
    return garde_sens(Piece().ajoute(np.array(V), F, U, [fin] * len(F)))
'''}, textes=[
('    R = revolution(prof, 64, "noir_brillant", fins=fins, ang0=0.0).T(MR); rub = bandes(); L = []',
 '    k0 = next(i for i in range(7, len(prof) - 1) if math.degrees(math.atan2(prof[i][1] - prof[i + 1][1], prof[i + 1][0] - prof[i][0])) > 40); R = revolution(prof[:k0 + 1], 60, "noir_brillant", fins=fins[:k0], ang0=0.0) + calotte(prof[k0:], 60, "noir_brillant"); R = lisse(R, 40).T(MR); rub = bandes(); L = []'),
('"EQ_RADAR_COLLIER", triangles=850,', '"EQ_RADAR_COLLIER", triangles=640,'),
('"EQ_RADAR_CORPS", triangles=800,', '"EQ_RADAR_CORPS", triangles=640,'),
('"EQ_RADAR_QUEUE", triangles=500,', '"EQ_RADAR_QUEUE", triangles=420,'),
('i = stations(PEAU.point(C1, H), .010, 1.5)', 'i = stations(PEAU.point(C1, H), .013, 1.8)'),
('def tube_pitot(prof, r, tip, z0=.90, conge=.28, coude=1.15, xc=3.20, m=10):', 'def tube_pitot(prof, r, tip, z0=.90, conge=.28, coude=1.15, xc=3.20, m=8):'),
('for b in np.radians(np.linspace(0, 90, 8))] + [math.radians(g) for g in (56, 73, 90)]      # le dos du coude avance de 13 degrés par section', 'for b in np.radians(np.linspace(0, 90, 7))] + [math.radians(g) for g in (57, 74, 90)]      # le dos du coude avance de 15 degrés par section'),
('X[:, m]\n', 'X[:, m]      # ligne du dessous\n'),
('pc = (dos[7] + dos[8]) / 2; nc = norme(np.cross((0, 1, 0), dos[8] - dos[7]))', 'pc = (dos[6] + dos[7]) / 2; nc = norme(np.cross((0, 1, 0), dos[7] - dos[6]))'),
('vis = T.seme(petite_vis(.21, 12), [M @ q for q in L]); vis = vis + T.seme(petite_vis(.20, 12),', 'vis = T.seme(petite_vis(.21, 9), [M @ q for q in L]); vis = vis + T.seme(petite_vis(.20, 9),'),
('br = revolution([(-.05, 1.10), (.014, 1.10), (.028, 1.07), (.032, .52)], 40, "alu_noir_fond")', 'br = revolution([(-.02, 1.105), (.028, 1.075), (.032, .52)], 28, "alu_noir_fond")'),
('(.046, .074), (.036, 0)], 10, "acier_sombre", seuil=60)', '(.046, .074), (.036, 0)], 8, "acier_sombre", seuil=60)'),
], essai=essai)

# -*- coding: utf-8 -*-
"""points de vue de l'exporteur hors du fuselage et de l'aile ; logos de l'ailerette : marge transparente autour de l'encre et decalcomanie rentree dans cette marge (de loin, l'etiquette voisine de la planche debordait : trait gris vu par le joueur) ; biellettes refermees et plus rondes."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
change(R + "/commun/atlas.py", textes=[('nx, ny = max(2, round(l / px)), max(2, round(h / py)); e = .006; K = []', 'nx, ny = max(2, round(l / px)), max(2, round(h / py)); e = 2 * d.get("rentre", .003); K = []      # d["rentre"] : pouces, bord de l\'image laisse hors du decor : sa marge transparente le separe des etiquettes voisines, meme de loin\n       ')], essai=essai)
change(R + "/aile/famille.py", apres={"FINITIONS": None} if False else {}, textes=[
('def POINTS_DE_VUE():\n', '''def _dehors(P):
    """points de vue qui sont vraiment dehors : ni dans le fuselage, ni dans l'epaisseur de l'aile a 1,5 pouce pres (le puits du train, ouvert, reste). Enfermes, ils montraient des faces que personne ne voit"""
    import cotes_aile as G
    x, y, a = P.T; X = np.clip(x, 29.7, 240.0); d = (x > 28) & (x < 241) & (a < G.a_ba(X)) & (a > G.a_bf(X))
    if d.any(): i = np.nonzero(d)[0]; d[i] = (y[i] < G.y_haut(X[i], a[i]) + 1.5) & (y[i] > G.y_bas(X[i], a[i]) - 1.5)
    return P[~((x < 28) & (y > -32) & (y < 60)) & ~(d & ~((x > 30.7) & (x < 79.1) & (a > -166.5) & (a < -146.2)))]


def POINTS_DE_VUE():
'''),
('    return [({}, np.vstack([loin, bout, train, puits, volets, dessus])), (dict(volet=1.0', '    loin, bout, train, puits, volets, dessus, ailerons = map(_dehors, (loin, bout, train, puits, volets, dessus, ailerons))\n    return [({}, np.vstack([loin, bout, train, puits, volets, dessus])), (dict(volet=1.0'),
], essai=essai)
change(R + "/aile/dessins_aile_saumon.py", textes=[
('PENTE, LARG, HAUT, PX, E = .44, 9.264, 1.04, 150, 4 ', 'MARGE = .30                                                                      # marge transparente tout autour (hauteurs de lettre) : la decalcomanie s\'arrete dedans, l\'etiquette voisine de la planche ne deborde plus de loin\nPENTE, LARG, HAUT, PX, E = .44, 9.264 + 2 * MARGE, 1.04 + 2 * MARGE, 150, 4 '),
('LARG_960 = 10.28; X_960 = -.528 ', 'LARG_960 = 10.28 + 2 * MARGE; X_960 = -.528 - MARGE '),
('LARG, -.02, NOIR)', 'LARG, -.02 - MARGE, NOIR)'),
], essai=essai)
change(R + "/aile/pieces_aile_saumon.py", textes=[
('LOGOS = dict(ext=(261.48, 3.75, 9.35, 43.5, "e"), int=(261.19, -4.29, 9.42, 44.5, "i"))', '_KM = 9.864 / 9.264      # marge transparente de .30 hauteur de lettre autour des images (dessins_aile_saumon.py)\nLOGOS = dict(ext=(261.48, 3.75, 9.35 * _KM, 43.5, "e"), int=(261.19, -4.29, 9.42 * _KM, 44.5, "i"))'),
('H_TBM, L_960, H_960, DX_960, DY_960 = .1123, 1.1097, .1123, 0.0, .1310 ', 'H_TBM, L_960, H_960, DX_960, DY_960 = 1.64 / 9.864, 10.88 / 9.864, 1.64 / 9.864, 0.0, .1310 / _KM '),
('l=l, h=l * H_TBM, image="logo_winglet_tbm",', 'l=l, h=l * H_TBM, rentre=.28, pas=(.30, .55), image="logo_winglet_tbm",'),
('l=l * L_960, h=l * H_960, image="logo_winglet_960",', 'l=l * L_960, h=l * H_960, rentre=.28, pas=(.30, .55), image="logo_winglet_960",'),
], essai=essai)
change(R + "/aile/pieces_aile_mecavolet.py", textes=[
('p = rev([(0, 0), (0, rm - .8), (.8, rm), (23, rm)], n, CR).T(S)', 'p = rev([(0, 0), (0, rm - .8), (.8, rm), (23, rm), (23, 0)], n, CR).T(S)      # bouts fermes : leger() retire ce qui est cache, il lui faut des volumes'),
('p = p + rev([(19, 9), (19, g(12.4)),', 'p = p + rev([(19, 0), (19, g(12.4)),'),
('(58, min(12, r - .7)), (58, 9)], n, "joint_caoutchouc")', '(58, min(12, r - .7)), (58, 0)], n, "joint_caoutchouc")'),
('n=6 if i == 0 else 11, r=19.8 if i == 1 else 21.5) + _joint(z1, -1, i > 0, n=6 if i == 0 else 11, r=10.6 if i == 4 else 21.5) + rev([(z0 + 54, r), (z1 - 54, r)], 8 if i == 0 else 14, "bielle_alu")',
 'n=6 if i == 0 else 13, r=19.8 if i == 1 else 21.5) + _joint(z1, -1, i > 0, n=6 if i == 0 else 13, r=10.6 if i == 4 else 21.5) + rev([(z0 + 54, 0), (z0 + 54, r), (z1 - 54, r), (z1 - 54, 0)], 8 if i == 0 else 16, "bielle_alu")'),
('C = FO.enveloppe([(0, 0, 20), (-13.5, 15.5, 7.6), (13.5, 15.5, 7.6)], 26); B = FO.enveloppe([(0, 0, 22.4), (-14.5, 17, 8.8), (14.5, 17, 8.8)], 26)', 'C = FO.enveloppe([(0, 0, 20), (-13.5, 15.5, 7.6), (13.5, 15.5, 7.6)], 22); B = FO.enveloppe([(0, 0, 22.4), (-14.5, 17, 8.8), (14.5, 17, 8.8)], 22)'),
], essai=essai)

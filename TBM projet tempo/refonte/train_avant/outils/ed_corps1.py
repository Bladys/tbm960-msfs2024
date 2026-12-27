# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, __file__.rsplit("ed_", 1)[0])
from edite import edite
edite("pieces_train_corps.py", [
    ('CONTOUR_BRAS = [(18.16, -2.21), (17.93, -2.14), (16.43, -2.16), (15.88, -2.44), (16.03, -2.94), (15.97, -3.27), (15.80, -3.53), (15.09, -3.98), (14.49, -4.25), (13.93, -4.58), (13.84, -4.81), (14.13, -5.29), (14.33, -5.35), (15.18, -5.01), (15.52, -4.94), (18.17, -3.51), (18.30, -3.13), (18.30, -2.50)]\n',
     '# contour de cote (Y, Z) et rayon de chaque coin : releve sur l\'image a 1086,5 s du film de 2025 (camera affine, ecarts de 1 a 12 px pour 119 px/in) [V]. Devant, une face droite puis un seul grand arc de .9 sous le boulon ; derriere, une courbe tres douce ; pied arrondi, cache par le galet\n'
     'CONTOUR_BRAS = [((18.16, -2.21), .05), ((17.93, -2.14), .05), ((16.43, -2.16), .08), ((15.88, -2.44), .08), ((15.99, -2.80), .30), ((15.99, -3.32), .90), ((13.701, -4.723), .37), ((14.181, -5.507), .37), ((14.60, -5.255), 1.2), ((15.72, -4.87), 2.0), ((18.17, -3.45), .10), ((18.30, -3.13), .10), ((18.30, -2.50), .10)]\n'),
    ('    f = prisme(adouci(CONTOUR_BRAS, [.05, .05, .05, .05, .10, .25, .40, .60, .30, .05, .05, .05, .05, .4, .3, .05, .05, .05]), PYZ, -X_BRAS, X_PIED, .035)\n',
     '    f = prisme(adouci([p for p, _ in CONTOUR_BRAS], [r for _, r in CONTOUR_BRAS], 6), PYZ, -X_BRAS, X_PIED, .055)\n'),
    ('for t in range(0, 91, 9)] + [(X_BRAS, 7), (-3, 7), (-3, -2)]\n', 'for t in range(0, 91, 6)] + [(X_BRAS, 7), (-3, 7), (-3, -2)]\n'),
    ('    f = union(inter(f, prisme(g, MOEIL, -4, 4, 0), r=.035), cylindre((1.4, YG, ZG), (X_BOSSE, YG, ZG), R_BOSSE, .03), r=.02)\n',
     '    f = union(inter(f, prisme(g, MOEIL, -4, 4, 0), r=.055), cylindre((1.4, YG, ZG), (X_BOSSE, YG, ZG), R_BOSSE, .03), r=.03)\n'
     '    f = moins(union(f, cylindre(_oe(-.12, .05, .2), _oe(-.12, .05, .50), .25, .02), r=.05), cylindre(_oe(-.12, .05, -.42), _oe(-.12, .05, -1.2), .27, 0), r=.03)          # portees planes de la tete et de l\'ecrou qui bloquent l\'axe\n'),
    ('    poche = prisme(adouci([(18.9, -3.34), (16.45, -3.34), (15.95, -3.62), (14.9, -4.28), (13.5, -6.2), (18.9, -6.2)], [0, .5, .5, 0, 0, 0]), PYZ, -.52, .52, .12)\n',
     '    poche = prisme(adouci([(18.9, -3.34), (16.45, -3.34), (15.95, -3.62), (14.9, -4.28), (13.5, -6.2), (18.9, -6.2)], [0, .5, .5, 0, 0, 0], 8), PYZ, -.52, .52, .12)\n'),
])

# pieces_aile_jambe.py : peinture du train, grands conges des fonderies (constats 7 et 16)
R = [
('def forge(fonction, lo, hi, nom, triangles, fin="train_blanc", M=None', 'def forge(fonction, lo, hi, nom, triangles, fin="train_laque", M=None'),
('FIN_ALESAGE = "train_blanc" ', 'FIN_ALESAGE = "train_laque" '),
('q = bloc(c, -.115, 0, .025, "train_blanc").T(PATTE)', 'q = bloc(c, -.115, 0, .025, "train_laque").T(PATTE)'),
('[.05, .05, .3, .2, .1], 30), -.01, .12, .02, "train_blanc").T(CT @ XZ)', '[.05, .05, .3, .2, .1], 30), -.01, .12, .02, "train_laque").T(CT @ XZ)'),
('[0, .2, .5, .42, .3, .2], 30), 2.74, 2.88, .03, "train_blanc", bas=.02).T(CT)', '[0, .2, .5, .42, .3, .2], 30), 2.74, 2.88, .03, "train_laque", bas=.02).T(CT)'),
('.91, 1.05, .015, "train_blanc", bas=.015).T(CT @ YZ)', '.91, 1.05, .015, "train_laque", bas=.015).T(CT @ YZ)'),
('(11.48, 1.20), (10.60, 1.14), (10.60, 0)], 18, "train_blanc")', '(11.48, 1.20), (10.60, 1.14), (10.60, 0)], 18, "train_laque")'),
('(.32, 1.12), 2.05, 2.252, 7, "train_blanc")', '(.32, 1.12), 2.05, 2.252, 7, "train_laque")'),
# bras du fut : aretes de 5 mm, douces sur la photo Daher b, au lieu de 1 a 2 mm qui sortaient en dents de scie
('    bras = moins(prisme(CONT, PDH, -.85, .85, .08), prisme(FEN, PDH, -3, 3, .02), r=.11)\n',
 '    bras = moins(prisme(CONT, PDH, -.85, .85, .20), prisme(FEN, PDH, -3, 3, .02), r=.18)      # aretes de 5 mm, douces [M] photo Daher b\n'),
('inter(nu, plan(P(0, 0, 0), UX), r=.16), r=.05)', 'inter(nu, plan(P(0, 0, 0), UX), r=.20), r=.12)'),
('inter(creuse, plan(P(.70, 0, 0), (-1, 0, 0)), r=.10), r=.04)', 'inter(creuse, plan(P(.70, 0, 0), (-1, 0, 0)), r=.16), r=.10)'),
('inter(gorge, plan(P(-.40, 0, 0), (-1, 0, 0)), r=.18), r=.06)', 'inter(gorge, plan(P(-.40, 0, 0), (-1, 0, 0)), r=.20), r=.12)'),
('(-2.15, 17.7), (-1.80, HF), (-1.15, HF)], [0, .8, 1.5, 1.2, .3, .3, .9, .8, 0, 0], 20), PDH, .88, 1.46, .12), r=.40)',
 '(-2.15, 17.7), (-1.80, HF), (-1.15, HF)], [0, .8, 1.5, 1.2, .3, .3, .9, .8, 0, 0], 20), PDH, .88, 1.46, .18), r=.40)'),
# compas : piece epaisse aux formes fondues
('(1.60, 1.85), (1.94, 1.25), (1.94, -.2)], PUS, -.30, .30, .12)\n', '(1.60, 1.85), (1.94, 1.25), (1.94, -.2)], PUS, -.34, .34, .22)\n'),
('PUS, -3, 3, .02); f = moins(corps, entre, r=.14)\n', 'PUS, -3, 3, .02); f = moins(corps, entre, r=.20)\n'),
('f = moins(f, inter(poche, plan(P(0, 0, .08), (0, 0, -1)), r=.26), inter(poche, plan(P(0, 0, -.12), UZ), r=.26), r=.16)\n',
 'f = moins(f, inter(poche, plan(P(0, 0, .07), (0, 0, -1)), r=.28), inter(poche, plan(P(0, 0, -.12), UZ), r=.28), r=.20)\n    f = union(f, boudin([P(-1.50, 1.14, .09), P(-.95, 1.37, .13), P(-.35, 1.50, .15), P(.35, 1.50, .15), P(.95, 1.37, .13), P(1.50, 1.14, .09)], [.23, .26, .28, .28, .26, .23]), r=.16)      # gros bandeau rond d\'un pied a l\'autre, sous l\'entretoise blanche [M] photos Daher b et e\n'),
('cylindre(P(X_PIED[0], 0, 0), P(X_PIED[1], 0, 0), R_PIED, .05)), r=.16)\n', 'cylindre(P(X_PIED[0], 0, 0), P(X_PIED[1], 0, 0), R_PIED, .07)), r=.24)\n'),
('f = union(f, cylindre(P(-b, LC, 0), P(-a, LC, 0), .585, .05), r=.12)', 'f = union(f, cylindre(P(-b, LC, 0), P(-a, LC, 0), .585, .06), r=.20)'),
]

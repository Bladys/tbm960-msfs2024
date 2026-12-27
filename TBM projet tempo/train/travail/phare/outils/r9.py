L=[
# plaquette -> lame pliee en L
('Y_PLAQUETTE = PIED + EP_TOLE / 2 + .012            # dessous de la plaquette',
 'EP_LAME = .058; Y_LAME = PIED + EP_TOLE / 2 + .020  # [P] lame pliée en L, serrée sous la tête du boulon vertical : épaisseur, et dessous de sa branche basse'),
('0, -90, 6) + [(-1.060, PIED), (-1.255, PIED), (-1.300, PIED)]; d = [(.592, -1.935)] + arc(.405, PIED + .187, .187, 0, -90, 5) + [(-.560, PIED)]; n = len(g)',
 '0, -90, 7) + [(-1.060, PIED), (-1.255, PIED), (-1.300, PIED)]; d = [(.592, -1.935)] + arc(.405, PIED + .187, .187, 0, -90, 7) + [(-.560, PIED)]; n = len(g)'),
('    return p + bloc(rect(.841, .600, .05, .0105, 1.515, pas=45), 0, .066, .010, f, bas=.010).T(repere((0, Y_PLAQUETTE, 0), (0, 1, 0), (1, 0, 0)))          # plaquette serrée sous la tête du boulon [P]',
 '    yl = Y_LAME + EP_LAME / 2; l = [(-.614, -1.940)] + arc(-.529, yl + .085, .085, 180, 270, 4) + [(.443, yl)]          # la lame monte contre l\'équerre gauche et finit à droite, coupée d\'équerre [P]\n'
 '    return p + tole(l, EP_LAME, [-1.690] * 5 + [-1.800] * 2, -1.215, f)'),
# boulons transversaux : ecrou plus petit, arete vers l'avant ; rondelle, filet, peinture
('revolution([(.010, 0), (.010, .285), (.022, .300), (.042, .300), (.052, .285), (.052, 0)], 20, jaune, seuil=20)',
 'revolution([(.010, 0), (.010, .295), (.020, .309), (.042, .309), (.052, .295), (.052, 0)], 20, jaune, seuil=20)'),
(' + six(.276, .105, sombre, .070)\n        q = q + revolution([(.165, 0), (.165, .128), (.205, .128), (.222, .112), (.222, 0)], 10, sombre, seuil=30) + filets(.215, .345, .098, .044, sombre, 8)\n',
 ' + six(.252, .152, sombre, .072).T(rot("Z", 30)) + filets(.216, .362, .088, .040, sombre, 8)\n'),

('extrusion([(.13, -.050), (.19, -.085), (.246, -.040), (.272, .030), (.238, .062), (.252, .108), (.198, .148), (.160, .100), (.120, .090)], .040, .057, fin="rouge_vif") + secteur([(.168, .110), (.168, .134), (.207, .134), (.226, .112), (.226, .100)], 12, 84, 2, "rouge_vif") + secteur([(.236, .080), (.236, .102), (.322, .102), (.322, .080)], 2, 96, 2, "rouge_vif")',
 'secteur([(.004, .290), (.004, .3145), (.058, .3145), (.058, .160), (.046, .160), (.046, .290)], 13, 38, 2, "rouge_vif") + secteur([(.284, .068), (.284, .093), (.349, .093), (.349, .068)], -12, 54, 2, "rouge_vif")\n'
 '        q = q + extrusion([(.118, -.036), (.150, -.030), (.186, -.048), (.214, -.030), (.214, .050), (.196, .064), (.118, .058)], -.006, .006, fin="rouge_vif").T(repere((.1091, .063, 0), (.866, .5, 0), (0, 0, 1)))'),
# rivet du pied gauche
('    # vis du pied gauche : tête plate peinte sur le pied, bout rivé sous le bras\n    x, z = -1.047, -1.400; p = p + revolution([(0, 0), (0, .117), (.022, .108), (.044, .066), (.048, 0)], 14, "train_blanc", seuil=60).T(MC @ repere((x, PIED + EP_TOLE / 2 - .022, z), (0, 1, 0), (0, 0, 1)))\n'
 '    return p + revolution([(-.02, 0), (-.02, .125), (.052, .125), (.074, .106), (.074, .050), (.040, .044), (.040, 0)], 14, "train_blanc", seuil=40).T(MC @ repere((x, y1, z), (0, -1, 0), (0, 0, 1)))',
 '    # rivet du pied gauche : tête épaisse sur le pied, bout creux refoulé de travers sous le bras [P]\n    x, z = -1.040, -1.305; p = p + revolution([(0, 0), (0, .128), (.067, .122), (.089, .085), (.100, .035), (.100, 0)], 14, "train_blanc", seuil=40).T(MC @ repere((x, PIED + EP_TOLE / 2 - .015, z), (0, 1, 0), (0, 0, 1)))\n'
 '    return p + revolution([(-.045, 0), (-.045, .084), (.118, .092), (.130, .084), (.130, .050), (.095, .044), (.095, 0)], 14, "train_blanc", seuil=40).T(MC @ repere((x, y1, z), (-.40, -.9165, 0), (0, 0, 1)))'),
('y2 = Y_PLAQUETTE + .066;','y2 = Y_LAME + EP_LAME;'),
('tête ronde plate sur la plaquette','tête ronde plate sur la lame'),
# fil de masse
('((.530, -1.930, -1.50), (.507, -2.167, -1.50), (.489, -2.283, -1.50), (.486, -2.360, -1.50), (.484, Y_PLAQUETTE + .045, -1.50))])',
 '((.515, -1.930, -1.55), (.496, -2.060, -1.55), (.490, -2.140, -1.55), (.475, -2.190, -1.55), (.471, -2.300, -1.55), (.468, PIED + EP_TOLE / 2 + .008, -1.55))])'),
('balaye(m[:3], .0235, 6, "cable_blanc") + balaye(m[2:], .0105, 5, "ruban_brun")',
 'balaye(m[:4], [.0205, .0205, .0205, .0125], 6, "cable_blanc") + balaye(np.vstack([m[3] + .3 * (m[2] - m[3]), m[3:]]), .0098, 5, "ruban_brun")'),
('libelle="Berceau du phare : anneau arrière et deux pattes pliées, posées sur le bras du support", ref="[P] pattes, plaquette et anneau ;',
 'libelle="Berceau du phare : anneau arrière, deux équerres et une lame pliées, serrées sur le bras du support", ref="[P] équerres, lame et anneau ;'),
]

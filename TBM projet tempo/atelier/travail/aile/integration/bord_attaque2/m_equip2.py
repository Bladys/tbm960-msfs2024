M = [
 ('vf = (.20, 1.35); fente = np.array(F.rect(.34, vf[1] - vf[0], .12, -x, sum(vf) / 2))', 'vf = (.80, 1.18); fente = np.array(F.rect(1.02, vf[1] - vf[0], .06, -x, sum(vf) / 2))      # [M] N961PG, caméra calée sur les quatre vis de la platine (écart .05 px) : trait noir de .9 in de large à v = .95, lame de .9 in dessous ; F-HAHF : même fente en travers'),
 ('np.array(F.rect(.42, vf[1] - vf[0] + .08, .1, -x, sum(vf) / 2)), d0=-.02, d1=.046', 'np.array(F.rect(1.10, vf[1] - vf[0] + .08, .08, -x, sum(vf) / 2)), d0=-.02, d1=.046'),
 ('M = T.reperes(PEAU, [(-x, 1.02)], .03, (0, 1.0))[0]', 'M = T.reperes(PEAU, [(-x, 1.05)], .03, (0, 1.0))[0]'),
 ('F.adouci([(-.10, 0), (.10, 0), (.10, .30), (.34, .34), (.34, .74), (-.34, .74), (-.34, .34), (-.10, .30)], [0, 0, .04, .05, .10, .10, .05, .04], 45), -.022, .022, fin="inox").T(M @ rot("Y", 12)', 'F.adouci([(-.43, 0), (.43, 0), (.43, .56), (-.43, .56)], [0, 0, .08, .08], 30), -.022, .022, fin="acier_nu").T(M @ rot("Y", 8)'),
 ('ref="[P] N961PG ; [E] forme", eclate=(0, 0, 14)', 'ref="[M] N961PG : largeur et place, saillie .5 in ; [P] F-HAHF", eclate=(0, 0, 14)'),
]

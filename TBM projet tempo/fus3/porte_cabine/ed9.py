exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/ed2.py", encoding="utf-8").read().split("\ned(")[0])
ed("pieces_fus_porte_cabine.py",
 ("    q = C[h & (X[:, 2] > EN0 - .5) & (k < -.02) & (t > -.62)]; q = q[np.argsort(-q[:, 1])]; a = np.linspace(b[1], EN0 - .5, 9)[1:];", "    m = h & (X[:, 2] > EN0 - 1.5) & (k < -.02); q = (C + .025 * W)[m]; q = q[np.argsort(-q[:, 1])]; f = EN0 - .5; q = np.concatenate([q[q[:, 1] > f], [(np.interp(-f, -q[:, 1], q[:, 0]), f)]]); a = np.linspace(b[1], f, 9)[1:];"),
 ("d0=-.08, d1=0.0, maille=(.6, 1.2), bord=(.15, .9), biseau=.004, fin_dos=\"peinture_noire\")", "d0=-.08, d1=-.004, maille=(.6, 1.2), bord=(.15, .9), biseau=.004, fin_dos=\"peinture_noire\")"),
 ("    a = np.linspace(EN0 - .55, EN1 - .05, 8); O, t, n, h = _coupe_axe(a); g = np.radians(np.linspace(-35, -180, 7));", "    a = np.linspace(EN0 - .55, CH1 - .05, 8); O, t, n, h = _coupe_axe(a); g = np.radians(np.linspace(-35, -180, 7));"),
 ("+ [(-.25, -.24), (.25, -.24)];", "+ [(-.25, -.11), (.25, -.11)];"),
 ("def rivets_feuille():\n    a = np.arange(-201.4, -236.6, -1.574); return T.seme(revolution([(-.02, .105), (.030, .092), (.062, 0)], 6,", "def rivets_feuille():\n    a = np.arange(-201.4, -236.6, -1.574); return T.seme(revolution([(-.02, 0), (-.02, .105), (.030, .092), (.062, 0)], 6,"),
)

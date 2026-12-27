exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/ed2.py", encoding="utf-8").read().split("\ned(")[0])
ed("pieces_fus_escalier.py",
 ("def marche(nom, u0, u1, v, nez_bas, joue, n, u_tapis, garni):\n", "def marche(nom, u0, u1, v, nez_bas, joue, n, u_tapis, garni, joue_av=None, plus=None, recul=0.0):\n"),
 ("garni : epaisseurs du dessous (avant, arriere).\"\"\"", "garni : epaisseurs du dessous (avant, arriere) ; joue_av : joue du cote avant si elle differe ; plus : pieces ajoutees ; recul : longueur du dessous garni derriere la tole.\"\"\""),
 ("+ gauche_droite(lambda s: dalle(joue, *JZ, .035, .02, [], NOIR)), \"ESC_%s\" % nom,", "+ gauche_droite(lambda s: dalle(joue_av if joue_av and s > 0 else joue, *JZ, .035, .02, [], NOIR)) + (plus or Piece()), \"ESC_%s\" % nom,"),
 ("P0 = np.array([u0 + .06, v - .44]); P1_ = np.array([b[0] - .24, b[1] + .06]); S = []", "P0 = np.array([u0 + .06 - recul, v - .44]); P1_ = np.array([b[0] - .24, b[1] + .06]); S = []"),
 ("    marche(\"MARCHE_BAS\", 13.92, 22.60, -18.80, (22.80, -19.49), jb, 17, 14.45, (1.36, .30))\n",
  "    ja = jb[1:-4] + [(13.32, -19.60), (13.34, -20.44), (13.50, -20.62), (22.46, -20.81), (22.62, -20.66)]      # du cote avant, la joue descend jusqu'au nu du dessous garni [P] F-HAHF, N960DH\n    coin = dalle([(20.55, -19.54), (22.665, -19.54), (22.665, -20.68), (22.50, -20.85), (20.55, -20.81)], 6.470, 6.515, .015, .01, [], \"plaque_alu\") + dalle([(22.625, -19.56), (22.675, -19.56), (22.675, -20.66), (22.625, -20.66)], 5.95, 6.515, .012, .01, [], \"plaque_alu\")      # corniere claire a l'angle avant [P] N960DH\n    marche(\"MARCHE_BAS\", 13.92, 22.60, -18.80, (22.80, -19.49), jb, 17, 14.45, (1.36, .30), ja, coin, .60)\n"),
)

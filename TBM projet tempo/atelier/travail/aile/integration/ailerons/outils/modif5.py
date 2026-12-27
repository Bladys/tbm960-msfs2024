import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/outils"]
from remplace import applique
FD = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(FD + "pieces_aile_saumon.py", [
('LOGOS = dict(ext=(261.48, 3.89, 8.55, 40.1, "e"), int=(257.4, -9.2, 9.9, 27.0, "i"))      # centre (q, v) du mot TBM, longueur, pente [M] exterieur : leve sur F-HAHF (EB237651, camera calee) ; interieur : N2PD\n',
 'LOGOS = dict(ext=(261.48, 3.75, 9.35, 43.5, "e"), int=(261.19, -4.29, 9.42, 44.5, "i"))      # centre (q, v) de la toile du mot TBM, longueur de la toile, pente a donner pour 42,8 degres vus de cote [M] F-HAHF vu de gauche, N961PG vu de droite : vues de cote, les deux faces portent leur marquage au meme endroit, centre (a -174,56 ; y 18,87) ; ecart restant aux deux photos .20 a .25 in\n'),
('    """TBM noir, et 960 rouge dessous, sous la fin du mot. L\'etiquette du nombre est centree sur le mot et vide a gauche : sur l\'aile droite, ou l\'image est retournee pour rester lisible, 960 tombe encore sous la fin du mot, comme sur F-HEGM"""\n',
 '    """TBM noir, et 960 rouge dessous, sous la fin du mot. Les deux toiles ont le meme centre et des marges inegales (dessins_aile_saumon.py) : sur l\'aile droite, ou l\'image est retournee pour rester lisible, mot et nombre tombent encore a la place mesuree"""\n'),
('r = "[M] F-HAHF" if face == "e" else "[M] N2PD, F-HAHF"', 'r = "[M] F-HAHF, N961PG"'),
('H_TBM, L_960, H_960, DX_960, DY_960 = .1182, 1.2205, .1182, 0.0, .1435      # fractions de la longueur du mot TBM, comme les toiles de dessins_aile_saumon.py [M] F-HAHF',
 'H_TBM, L_960, H_960, DX_960, DY_960 = .1123, 1.1097, .1123, 0.0, .1310      # fractions de la longueur de la toile du mot TBM, comme dans dessins_aile_saumon.py ; lettres de 25 mm, 31 mm d\'une ligne a l\'autre [M]'),
])
applique(FD + "dessins_aile_saumon.py", [
('proportions relevées sur F-HAHF : 24 degrés de pente, mot long de 8,8 fois sa hauteur."""', 'proportions relevées sur F-HAHF : lettres penchées de 24 degrés, mot long de 8,8 fois sa hauteur."""'),
('PENTE, LARG, HAUT, PX, E = .44, 8.80, 1.04, 150, 4  ', 'PENTE, LARG, HAUT, PX, E = .44, 9.264, 1.04, 150, 4 '),
('LARG_960 = 10.74; X_960 = -.99                                                   # toile du nombre et son début dans le repère du mot : centrée sur le mot, pour que le miroir de l\'aile droite garde 960 sous la fin du mot',
 'LARG_960 = 10.28; X_960 = -.528                                                  # toile du nombre et son début dans le repère du mot. Les deux toiles sont centrées à 4,612 hauteurs : c\'est le point qui tombe au même endroit vu de gauche et vu de droite (F-HAHF, N961PG), donc celui qui reste en place quand l\'aile droite retourne l\'image'),
])

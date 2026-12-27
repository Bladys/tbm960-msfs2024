# pieces_aile_roue_princ.py, tour 4 : rondelles et ecrous brun sombre, bouts des filets beige dore mat, marque rouge du pneu presque noire [M] photo Daher b agrandie
R = [
('''    w = "ecrou_sombre"; q = revolution([(-1.345, 0), (-1.345, .325), (-1.41, .325), (-1.41, 0)], 18, "acier_usine") + etoile12(-1.70, -1.39, .262, .222, w) + revolution([(-1.68, 0), (-1.68, .186), (-1.85, .186), (-1.88, .155), (-1.88, 0)], 12, "cadmium_jaune", seuil=40)''',
 '''    w = "ecrou_sombre"; q = revolution([(-1.345, 0), (-1.345, .325), (-1.395, .325), (-1.41, .31), (-1.41, 0)], 18, w, seuil=30) + etoile12(-1.70, -1.39, .262, .222, w) + revolution([(-1.68, 0), (-1.68, .186), (-1.85, .186), (-1.88, .155), (-1.88, 0)], 12, "cadmium_pale", seuil=40)'''),
('''    """Six tirants de 3/8 in : la tete cote frein, cachee par le disque et les garnitures, n'est pas faite ; ecrou sombre a douze pointes cote fuselage, bout dore du filet a 1,1 in derriere la levre [O] [P]"""''',
 '''    """Six tirants de 3/8 in : la tete cote frein, cachee par le disque et les garnitures, n'est pas faite ; rondelle et ecrou sombres a douze pointes cote fuselage, bout beige dore du filet a 1,1 in derriere la levre [O] [P]"""'''),
('''q = bande(S, .03, .20, PHI_REPERE, .95, "repere_rouge", .014)''', '''q = bande(S, .03, .20, PHI_REPERE, .95, "repere_pneu", .014)'''),
]

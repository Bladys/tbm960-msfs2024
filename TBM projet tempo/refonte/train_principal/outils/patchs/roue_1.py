# pieces_aile_roue_princ.py : jante gris brun, levre ronde et claire, frein uni a boulons dores
R = [
('F = "jante_argent"; LV = "alu_poli_ext"                   # peinture argent ; levre polie [P]',
 'F = "jante_grise"; LV = "jante_levre"                     # peinture gris brun satinee, .4 fois la clarte de la porte blanche ; levre plus claire [M] photo Daher b'),
('''    N = 48; n0 = 24; H = 48; p = tournee(''',
 '''    N = 48; n0 = 24; H = 48; K = 72; p = tournee('''),
('''                                  [n0] * 8 + [N] * 14, [F] * 9 + [LV] * 5 + [F] * 7, seuil=40)
''',
 '''                                  [n0] * 8 + [K] * 10 + [N] * 4, [F] * 9 + [LV] * 5 + [F] * 7, seuil=40)      # K : la levre et la marche claire, rondes a 25 cm
'''),
('NB, NF, NT = 72, 40, 20 ', 'NB, NF, NT = 72, 60, 20 '),
('q = revolution([(-1.056, 0), (-1.056, .25), (-1.012, .25), (-1.012, 0)], 10, "visserie") + etoile12(-1.02, -.875, .205, .172, "visserie")',
 'q = revolution([(-1.056, 0), (-1.056, .25), (-1.012, .25), (-1.012, 0)], 10, "acier_usine") + etoile12(-1.02, -.875, .205, .172, "cadmium_jaune")'),
('s = revolution([(.02, 0), (.02, .142), (.125, .142), (.145, .118), (.145, 0)], 6, "visserie", seuil=20); q = Piece(); A = []',
 's = revolution([(.02, 0), (.02, .142), (.125, .142), (.145, .118), (.145, 0)], 6, "cadmium_jaune", seuil=20); q = Piece(); A = []      # dorees [P] photo Daher d'),
('for t in (46, 166, 286)]; f = "jante_argent"; return plan', 'for t in (46, 166, 286)]; f = "moyeu_clair"; return plan'),
('q = q + plan([C], -2.93, "jante_argent", 3 + s)', 'q = q + plan([C], -2.93, "moyeu_clair", 3 + s)'),
('def repere_jante(): return bande(LEVRE, .29, .83, PHI_REPERE, 1.10, "rouge_vif").T(FACE[-1])', 'def repere_jante(): return bande(LEVRE, .29, .83, PHI_REPERE, .95, "repere_rouge").T(FACE[-1])'),
('q = bande(S, .03, .25, PHI_REPERE, 1.10, "rouge_vif", .014)', 'q = bande(S, .03, .20, PHI_REPERE, .95, "repere_rouge", .014)'),
]

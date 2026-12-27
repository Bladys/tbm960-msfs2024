# famille.py : repere rouge brique de la jante, pieces du train dont les grands triangles sont testes en plus de points par l'exporteur
R = [
('''    "moyeu_clair": ((.560, .550, .520), .40, 0, .010, .025, ((.62, .61, .58), .15), .050, "bride et bouchon d'essieu, peinture gris clair"),
''',
 '''    "moyeu_clair": ((.560, .550, .520), .40, 0, .010, .025, ((.62, .61, .58), .15), .050, "bride et bouchon d'essieu, peinture gris clair"),
    "repere_rouge": ((.330, .050, .032), .52, 0, .020, .030, ((.40, .12, .09), .10), .060, "repère de glissement, peinture rouge brique"),      # [M] photo Daher b
'''),
('''PEINTES, LISSES, PEAU_LISSE = ("fuselage_ext", "vis_peinte"), ("fuselage_ext",), True      # finitions repeintes selon la livree
''',
 '''PEINTES, LISSES, PEAU_LISSE = ("fuselage_ext", "vis_peinte"), ("fuselage_ext",), True      # finitions repeintes selon la livree
VUES_FINES = ("PORTE_JAMBE_CAISSON", "PORTE_BASSE_CAISSON", "PUITS_POCHE", "PUITS_TRANCHEE")      # pieces a grands triangles, presque caches par une autre : l'exporteur y cherche un jour tous les 4,5 mm avant d'effacer une face (exporter.points_fins)
'''),
]

M = [
 ('def vis_plate(d=.31, n=12, h=.006, prof=.06, fin="visserie", deg=0.0):\n    """vis fraisée affleurante, empreinte cruciforme"""\n    r = d / 2; return tete(cercle(0, 0, .90 * r, n), croix(.60 * r, .15 * r, deg), h, prof, fin, flancs=[(cercle(0, 0, r, n), h - .010)])',
  'def vis_plate(d=.31, n=12, h=.012, fin="visserie", deg=0.0):\n    """vis fraisée affleurante, empreinte cruciforme ; la surface n\'est pas percée dessous : le fond sombre du creux reste .003 in au-dessus d\'elle, sinon la croix montrerait la peinture"""\n    r = d / 2; return tete(cercle(0, 0, .90 * r, n), croix(.60 * r, .15 * r, deg), h, h - .003, fin, flancs=[(cercle(0, 0, r, n), -.012)])'),
 ('gros = T.seme(vis_plate(.46, 12, .012, .08), Mv)', 'gros = T.seme(vis_plate(.46, 12, .014), Mv)'),
 ('vis = T.seme(vis_plate(.30, 12, .004), T.reperes(PEAU, [(-x + s * (h - .34), v)', 'vis = T.seme(vis_plate(.30, 12), T.reperes(PEAU, [(-x + s * (h - .34), v)'),
]

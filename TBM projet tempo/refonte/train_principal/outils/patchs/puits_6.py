# pieces_aile_puits.py : anneaux du plafond de la poche alignes sur les points de la paroi (tous les 5 degres) : le reflet ne se froisse plus la ou le pli s'efface vers la tranchee
R = [
('''r = [np.stack(sur_mur(lin(a0, a1, 30), q), 1) for q, a0, a1 in ((9.2, 48, 292), (8.4, 48, 298), (7.4, 46, 302))]''',
 '''p = 238.3 / 48; r = [np.stack(sur_mur(43.2 + p * np.arange(k0, k1, s), q), 1) for q, k0, k1, s in ((9.62, 1, 50, 1), (9.2, 1, 51, 1), (8.4, 1, 52, 1), (7.4, 1, 53, 2))]      # memes angles que la paroi : triangles reguliers dans le pan arrondi'''),
]

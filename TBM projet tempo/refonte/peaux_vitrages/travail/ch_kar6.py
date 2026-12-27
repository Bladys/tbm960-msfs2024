# queue du karman droit : deux colonnes de plus sur l'arrondi pose sur la peau (5,4 degres d'ecart a la normale vraie)
L = [('    n = 13; y1, y2 = (lambda a', '    n = 15; y1, y2 = (lambda a'),
('# colonnes d\'une rangee de la bande : 7 au-dessus de la porte', '# colonnes d\'une rangee de la bande : 9 au-dessus de la porte'),
('h = arcs(np.repeat(A_[:, None], 8, 1), noeuds(A_, 7, 0, s1, angle=2.5))[0]', 'h = arcs(np.repeat(A_[:, None], 10, 1), noeuds(A_, 9, 0, s1, angle=2.5))[0]'),
('C = np.concatenate([hb(np.full(4, ai[0]), si[0, 7:11]), hb(ai[:-1], si[:-1, 11]), hb(np.full(5, ai[-1]), si[-1, 7:12])[::-1], hb(ai[1:-1], si[1:-1, 7])[::-1]])', 'C = np.concatenate([hb(np.full(4, ai[0]), si[0, 9:13]), hb(ai[:-1], si[:-1, 13]), hb(np.full(5, ai[-1]), si[-1, 9:14])[::-1], hb(ai[1:-1], si[1:-1, 9])[::-1]])'),
('pan(ti[:, :8], si[:, :8]), pan(ti[:, 11:], si[:, 11:])', 'pan(ti[:, :10], si[:, :10]), pan(ti[:, 13:], si[:, 13:])')]

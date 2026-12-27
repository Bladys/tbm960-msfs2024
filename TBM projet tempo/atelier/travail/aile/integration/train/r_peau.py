R = [
('''def bord_train():
    """bord plie de l'ouverture du train : anneau clair en retrait, 4 mm vers l'interieur"""
    c = ligne(G.OUVERTURE_TRAIN + G.OUVERTURE_TRAIN[:1], "b", 2.5)[:-1]; c = c[np.linalg.norm(c - np.roll(c, 1, 0), axis=1) > .25]; p = T.moulure(PEAU, c, [(-.004, -.012), (-.05, -.012), (-.05, -.17)], "composite_blanc", boucle=False, bord=(3., 3.));''',
 '''def bord_train():
    """bord plie de l'ouverture du train : anneau clair en retrait, 4 mm vers l'interieur, replie aussi au-dessus de la peau (sans cela on en voyait le dos depuis le puits) ; ses coins, le long de la tranchee, ont le rayon de ceux de la porte de jambe : la fente autour de la porte garde la meme largeur"""
    P = np.array(G.OUVERTURE_TRAIN, float); e0, e1 = P - np.roll(P, 1, 0), np.roll(P, -1, 0) - P; l0, l1 = np.linalg.norm(e0, axis=1), np.linalg.norm(e1, axis=1); t = np.tan(np.arccos(np.clip((e0 * e1).sum(1) / l0 / l1, -1, 1)) / 2); r = np.where(P[:, 0] > 52, np.minimum(2.0, .42 * np.minimum(l0, l1) / np.maximum(t, 1e-3)) + G.JEU_PORTE, 0)
    c = [tuple(q) for q in T.arrondi(P, r.tolist(), .7)]; c = ligne(c + c[:1], "b", 2.5)[:-1]; c = c[np.linalg.norm(c - np.roll(c, 1, 0), axis=1) > .25]; p = T.moulure(PEAU, c, [(.10, -.014), (-.05, -.014), (-.05, -.17), (.12, -.17)], "composite_blanc", boucle=False, bord=(3., 3.));'''),
]

R = [
('''return T.arrondi(P, [float(min(r if a else .15, l)) for a, r, l in zip(k, np.broadcast_to(np.asarray(R, float), len(P)), lim)], .5)''', '''return T.arrondi(P, [float(min(r if a else .15, l)) for a, r, l in zip(k, np.broadcast_to(np.asarray(R, float), len(P)), lim)], .34)'''),
]

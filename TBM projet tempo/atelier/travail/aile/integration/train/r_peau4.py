R = [
('''r = np.where(P[:, 0] > 52, np.minimum(2.0, .42 * np.minimum(l0, l1) / np.maximum(t, 1e-3)) + G.JEU_PORTE, 0)''',
 '''saillant = np.sign(T.aire(P)) * (e0[:, 0] * e1[:, 1] - e0[:, 1] * e1[:, 0]) > 0; r = np.where((P[:, 0] > 52) & saillant, np.minimum(2.0, .42 * np.minimum(l0, l1) / np.maximum(t, 1e-3)) + G.JEU_PORTE, 0)'''),
('''c = [tuple(q) for q in T.arrondi(P, r.tolist(), .7)]''', '''c = [tuple(q) for q in T.arrondi(P, r.tolist(), .4)]'''),
('''[(.10, -.014), (-.05, -.014), (-.05, -.13), (-.03, -.13), (-.03, -.014)]''', '''[(.18, -.014), (-.05, -.014), (-.05, -.13), (-.03, -.13), (-.03, -.014)]'''),
]

exec(open("travail/pose_grains.py",encoding="utf-8").read().split('R("jeu.py"')[0])
R("facettes_jeu.py",[
('    def un(i, i_, t, s):\n','    def un(i, i_, t, s, im=im):\n'),
('n = sum(un(i, i_, t, s) for s in points);','n = sum(un(i, i_, t, s, im if carte else None) for s in points);'),
('def normale(i, i_, t):','def normale(i, i_, t, carte=True):'),
('    saut = np.degrees(np.arccos(np.clip((normale(a, a_, ta) * normale(b, b_, tb)).sum(1), -1, 1))); return','    ang = lambda c: np.degrees(np.arccos(np.clip((normale(a, a_, ta, c) * normale(b, b_, tb, c)).sum(1), -1, 1)))\n    saut = ang(False) if im is None else np.minimum(ang(False), ang(True))      # avec la carte : le plus petit des deux, car un relief peint (couture, rainure) n\'est pas une facette de la maille\n    return'),
])
R("ensemble.py",[
('g = ND.gaussian_filter(a, s) / np.maximum(ND.gaussian_filter(m, s), 1e-6);','g = lisse(a, m, 2.5 * s);'),
('def facteur(z, taille=4096):','''def lisse(a, m, s):
    """Adoucit ilot par ilot : le bruit du calcul disparait sans que deux ilots voisins se melangent."""
    from scipy import ndimage as ND
    l, n = ND.label(m > 0, np.ones((3, 3))); g = np.zeros_like(a); b = int(3 * s) + 1
    for i, q in enumerate(ND.find_objects(l), 1):
        q = tuple(slice(max(0, x.start - b), x.stop + b) for x in q); k = (l[q] == i).astype(np.float32); v = ND.gaussian_filter(a[q] * k, s, mode="constant") / np.maximum(ND.gaussian_filter(k, s, mode="constant"), 1e-6); g[q] = np.where(k > 0, v, g[q])
    return g


def facteur(z, taille=4096):'''),
])
R("assemble.py",[]) if 0 else None

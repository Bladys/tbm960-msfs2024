f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_interieur.py"
t = open(f, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:120]); t = t.replace(a, b)


rem('5.2, 6, "tresse_metal", 30, False)', '5.2, 6, "tresse_metal", 20, False)')
rem('CAP_L + 1.8, "plaque_alu", .5)', 'CAP_L + 1.8, "plaque_alu")')
rem('306, 332, "alu_brut", 1.2)', '306, 332, "alu_brut")')
rem('''def ligne(P, largeur=.05): LIGNES.append(dict(genre="joint", largeur=largeur, P=[tuple(S2H[:3, :3] @ (np.asarray(q, float) * m)) for q in P]))''',
    '''def ligne(P, largeur=.05):
    """trait peint à la cuisson, points à 45 mm au plus les uns des autres"""
    P = [np.asarray(q, float) for q in P]; L = [P[0]]
    for a, b in zip(P, P[1:]): n = math.ceil(np.linalg.norm(b - a) / 45); L += [a + (b - a) * i / n for i in range(1, n + 1)]
    LIGNES.append(dict(genre="joint", largeur=largeur, P=[tuple(S2H[:3, :3] @ (q * m)) for q in L]))''')
open(f, "w", encoding="utf-8").write(t); print("ecrit", len(t))

# -*- coding: utf-8 -*-
"""Modifications de pieces_capot.py (copie de travail) : applique les remplacements a partir de src0."""
import re, sys
S = open("src0/pieces_capot.py", encoding="utf-8").read()


def rempl(a, b, n=1):
    global S
    if S.count(a) != n:
        raise SystemExit("motif trouve %d fois : %s" % (S.count(a), a[:90]))
    S = S.replace(a, b)


rempl('import cotes_moteur as K\nfrom pieces_alentour import loft, rivet, droite\n', 'import cotes_moteur as K\nimport cotes_train as KT                                                        # puits du train avant : ouverture du ventre\nfrom pieces_alentour import loft, rivet, droite\n')
rempl('NACA = (38.0, -18.95, 8.9, 2.3, 1.15)                                                                      # releve sur la photo\n',
      'NACA = (41.4, -18.95, 7.7, 2.3, 1.15)                                                                      # a gauche seulement : N961PG, N4MD et D-FBNV n\'en ont pas a droite ; place relevee sur F-HEGM et D-FBNV, porte gauche fermee\n')

# ------------------------------------------------------------------ panneaux
rempl('''[objet(naca(c, *NACA, fin=INT, bout=INT, e=.10), "n", **KW) for c in (1, -1)] + [objet(biais(1, i, .10).finition(INT), "v", **KW) for i in range(3)]
    booleen(creux[0], elargi[:2]); booleen(creux[2], elargi); jette(*elargi)''',
      '''[objet(naca(1, *NACA, fin=INT, bout=INT, e=.10), "n", **KW), objet(socle_ouverture(), "s", **KW)]
    booleen(creux[0], elargi[:2]); booleen(creux[2], elargi); jette(*elargi)''')
rempl('''    # rejets du separateur, volets obliques, petite entree NACA
    Q = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_S], [0, 0, 0, 1.0]])
    for x in (-3.2, 3.2):
        trous.append(objet(extrusion(rect(5.45, 6.05, .5, x, 47.6), -30, -21, fin=EXT).T(Q), "rejet", **KW))
    trous += [objet(biais(1, i), "volet", **KW) for i in range(3)] + [objet(naca(c, *NACA), "naca", **KW) for c in (1, -1)]
''', '''    # petite entree NACA gauche ; ventre : puits du train, ouies, sorties du separateur, goulotte, joints longitudinaux
    trous += [objet(naca(1, *NACA), "naca", **KW)] + [objet(q, "ventre", **KW) for q in outils_ventre()]
''')
rempl('''    for nom, q in P.items():
        o = coque.copy(); o.data = coque.data.copy(); o.name = nom; bpy.context.scene.collection.objects.link(o); k = objet(q, "k", **KW); booleen(o, [k], "INTERSECT")''',
      '''    for nom, q in P.items():
        o = coque.copy(); o.data = coque.data.copy(); o.name = nom; bpy.context.scene.collection.objects.link(o); k = objet(q, "k", **KW)
        if nom in ("CAPOT_AV_INF", "CAPOT_INF"):                                                       # sous le ventre, le joint avant s'avance vers l'arriere en arc
            a = objet(devant_joint(-JEU if nom == "CAPOT_AV_INF" else JEU), "a", **KW); booleen(k, [a], "UNION" if nom == "CAPOT_AV_INF" else "DIFFERENCE"); jette(a)
        booleen(o, [k], "INTERSECT")''')

rempl("(g(yb), yb - JEU), (g(-B), -B), (-5, -B)], -B, B)", "(g(yb), yb - JEU)] + flanc_joint(-JEU) + [(-5, -B)], -B, B)")
rempl("(z, yd(69.3) - JEU), (z, -B), (h(-B), -B)], -B, B)", "(z, yd(69.3) - JEU), (z, -B)] + flanc_joint(JEU)[::-1], -B, B)")

# ------------------------------------------------------------------ volets obliques -> ventre
i = S.index("def biais(c, i, e=0.0):"); j = S.index("# ------------------------------------------------------------------ interieur des portes et du capot avant")
S = S[:i] + open("ventre_nouveau.py", encoding="utf-8").read().rstrip("\n") + "\n\n\n" + S[j:]

# ------------------------------------------------------------------ visserie
rempl('''        for y in (-8.03, -15.28, -21.3):                                                                             # paires de part et d'autre du joint avant
            a, b = sj(y) - .5, sj(y) + .5; v("CAPOT_AV_INF", a, abscisse(a, y=y), c); v("CAPOT_INF", b, abscisse(b, y=y), c)
''', '''        for y in (-8.03, -15.28, -21.3):                                                                             # paires de part et d'autre du joint avant
            a, b = joint_fl(y) - .5, joint_fl(y) + .5; v("CAPOT_AV_INF", a, abscisse(a, y=y), c); v("CAPOT_INF", b, abscisse(b, y=y), c)
        for x in (5.1, 11.2):                                                                                        # les memes sous le ventre ; |x| = 5,1 releve sur la photo de face
            a, b = joint_av(x) - .5, joint_av(x) + .5; v("CAPOT_AV_INF", a, l_bas(x, a), c); v("CAPOT_INF", b, l_bas(x, b), c)
        for a in QUARTS:                                                                                             # vis quart de tour, a l'exterieur des joints longitudinaux
            s = A_S - a; v("CAPOT_INF", s, l_bas(joint_long(a) + .55, s), c)
        for x, a in VIS_SORTIE:                                                                                      # platine de la sortie du separateur
            v("CAPOT_INF", A_S - a, l_bas(x, A_S - a), c, .30)
''')
rempl('''        for s in (12.0, 20.0, 28.0, 36.5, 44.0, 52.0, 60.0, 67.0):                                                         # dessous
            v("CAPOT_AV_INF" if s < 31 else "CAPOT_INF", s, _coupe(s)[1][-1] - 7.2, c, .17)
''', '''        for s in (12.0, 20.0, 28.0):                                                                                       # dessous du capot avant
            v("CAPOT_AV_INF", s, _coupe(s)[1][-1] - 7.2, c, .17)
''')
rempl('''    v("CAPOT_AV_SUP", 31.4, .001, 1, .22)
    return p
''', '''    v("CAPOT_AV_SUP", 31.4, .001, 1, .22)
    for x, a in VIS_GOULOTTE:
        p["CAPOT_INF"] = p["CAPOT_INF"] + tete(.15).finition("noir_satin").T(repere(pt(A_S - a, l_bas(x, A_S - a), -1), normale(A_S - a, l_bas(x, A_S - a), -1)))
    p["CAPOT_INF"] = p["CAPOT_INF"] + bord_ouverture()
    return p
''')

# ------------------------------------------------------------------ mat de purge
i = S.index("def purges():"); j = S.index("def tirant_porte(c=1):")
S = S[:i] + open("purges_nouveau.py", encoding="utf-8").read().rstrip("\n") + "\n\n\n" + S[j:]
open("src/pieces_capot.py", "w", encoding="utf-8", newline="\n").write(S); print("pieces_capot.py ecrit", len(S))

f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_interieur.py"
t = open(f, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:120]); t = t.replace(a, b)


# pas des pales : le rotor tourne dans le sens direct vu de la gauche (groupes VENTILO_*), les pales chassent l'air vers l'exterieur
rem('''-18 + hh * (v - .5) + 3.0 * math.sin(PI * v))''', '''-18 - hh * (v - .5) - 3.0 * math.sin(PI * v))''')
rem('''        # rotor : moteur à rotor extérieur et sept pales
''', '''        # rotor : moteur à rotor extérieur et sept pales ; il tourne vers le haut du côté arrière (mouv_gpu_interieur.py), le bord d'attaque est donc le plus enfoncé : l'air entre par la grille arrière filtrée et sort par les grilles en L
''')
# barrette de terre sur la cloison inclinee
rem('''    p = p + pe(9).T(ax(*GLAND, (*INC_N, 0)))
''', '''    p = p + pe(9).T(ax(*GLAND, (*INC_N, 0))) + _ex([(128, h(1000)), (222, h(1000)), (222, h(1000) + 17), (128, h(1000) + 17)], .3, 5.3, CU, (), None).T(W)
''')
rem('''    p = p + seme(vis(6), [tuple(np.r_[a + INC_T * h(z), LG - 40]) + ((*INC_N, 0),) for z in (1010, 1140, 1270)])
''', '''    p = p + seme(vis(6, simple=True), [tuple(np.r_[a + INC_T * h(z), LG - 40]) + ((*INC_N, 0),) for z in (1010, 1140, 1270)] + [tuple(np.r_[a + INC_T * (h(1000) + 8.5) + INC_N * 5.1, l]) + ((*INC_N, 0),) for l in (142, 175, 208)])
''')
rem('''    ajoute("INT_FILS_400V", p, "Arrivée 400 V sur le disjoncteur et trois phases vers le primaire du transformateur"''',
    '''    q = lambda z, n, l: (*(np.array([INC(z), z]) + INC_N * n), l); p = p + fil([(S_GOUL[1] - 9, Z_GOUL[0] + 2, r + 28), (S_GOUL[1] - 4, 1128, r + 36), q(1080, 16, 136), q(1030, 13, 143), q(1013, 8.5, 142)], 2.6, 4, "vert_vif", 34, False)      # terre
    ajoute("INT_FILS_400V", p, "Arrivée 400 V sur le disjoncteur, terre sur sa barrette, et trois phases vers le primaire du transformateur"''')
rem('''def ajoute(nom, p, libelle, ecl, ref="[E]", os_="CHARIOT", ouvert=False, **k):
''', '''def ajoute(nom, p, libelle, ecl, ref="[E]", os_="CHARIOT", ouvert=False, **k):
    """ouvert : une face cachée n'est pas dessinée (dessous des vis et des embases, bouts de fils noyés dans une borne, pied des pales dans le moyeu, virole vue du dedans) ; les faces gardent alors le sens donné"""
''')
rem('''"Cloison arrière inclinée, parallèle à la grande diagonale du flanc : elle ferme le compartiment des ventilateurs ; presse-étoupe de l'arrivée 400 V"''', '''"Cloison arrière inclinée, parallèle à la grande diagonale du flanc : elle ferme le compartiment des ventilateurs ; presse-étoupe de l'arrivée 400 V, barrette de terre"''')
open(f, "w", encoding="utf-8").write(t); print("ecrit", len(t))

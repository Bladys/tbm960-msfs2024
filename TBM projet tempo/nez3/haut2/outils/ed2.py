# palier droit sans console, libelles du verin ; soute : cran, fente, fil, platine, rivets
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/haut2/outils/ed1.py",encoding="utf-8").read().split("# ---- cotes")[0])
t,c=lit("pieces_train_verin.py")
t=rem(t,'''def platine():
    """Palier gauche de l'arbre des trappes''','''def platine(c=1):
    """Palier gauche de l'arbre des trappes''')
t=rem(t,'''    presque verticale de la photo du 960 : x 3,58 a 4,22 a la hauteur de l'arbre, 3,82 a 4,46 plus bas, ressaut du cote exterieur [F]. Sa profondeur et son dos, caches, sont estimes [E]."""''' if '''    presque verticale de la photo du 960''' in t else '''presque verticale de la photo du 960 : x 3,58 a 4,22 a la hauteur de l'arbre, 3,82 a 4,46 plus bas, ressaut du cote exterieur [F]. Sa profondeur et son dos, caches, sont estimes [E]."""''',
'''presque verticale de la photo du 960 : x 3,58 a 4,22 a la hauteur de l'arbre, 3,82 a 4,46 plus bas, ressaut du cote exterieur [F]. Sa profondeur et son dos, caches, sont estimes [E].
    c = -1 : palier droit, sans console : le verin passe juste dessous, et l'image 6:50 d'un TBM 900 ne montre rien qui pende a cet endroit [V]."""''')
i=t.index("def platine(c=1):"); j=t.index("def trous_platine():"); s=t[i:j]
s=rem(s,"corps = prisme(enveloppe([(0, 0, .61), (-.62, .44, .16), (-.62, -.16, .16)], 26), PYZ, -.32, .32, .045); oreille","corps = prisme(enveloppe([(0, 0, .61), (-.62, .44, .16), (-.62, -.16, .16)], 26) if c > 0 else enveloppe([(0, 0, .61), (.62, .20, .24)], 26), PYZ, -.32, .32, .045)\n    if c < 0: return corps\n    oreille")
t=t[:i]+s+t[j:]
t=rem(t,'''    L = [usine(platine(), (-.40, -3.00, -.70), (.62, .70, .72), "ATTACHE_PLATINES_%d" % c, 640, NOIR_P, MP, .045, cote=c, soin=soin, plan=38, trous=trous_platine()) for c in (1, -1)]''',
'''    L = [usine(platine(c), (-.40, -3.00 if c > 0 else -.70, -.70), (.62, .70 if c > 0 else .92, .72), "ATTACHE_PLATINES_%d" % c, 640 if c > 0 else 300, NOIR_P, MP, .045, cote=c, soin=soin, plan=38, trous=trous_platine()) for c in (1, -1)]''')
t=rem(t,'''    p = (vis6(.31, .16, f) + rond(-.03, .04, .20, 12, f)).T(tra(-.08, .08, .635)) + (vis6(.34''','''    v = (vis6(.31, .16, f) + rond(-.03, .04, .20, 12, f)).T(tra(-.08, .08, .635)); p = v + (vis6(.34''')
t=rem(t,'''return reunit("ATTACHE_PLATINES", *L, p.T(MP), p.T(MP).T(S4), lisse(b, 40), lisse(b.T(S4), 40))''','''return reunit("ATTACHE_PLATINES", *L, p.T(MP), v.T(MP).T(S4), lisse(b, 40), lisse(b.T(S4), 40))''')
t=rem(t,'''d(support_ar(), "VERIN_SUPPORT_AR", "FIXE", "Pied, axe et écrou de l'œil arrière du vérin, contre la paroi droite", "écrou et œil nu [V] (TBM 900) ; pied [E]"''','''d(support_ar(), "VERIN_SUPPORT_AR", "FIXE", "Patte, axe et écrou de l'œil arrière du vérin, sur la paroi droite", "place, écrou et œil nu [V] (TBM 900) ; patte [E]"''')
t=rem(t,'''"[V] (TBM 900) ; trajet et raccords des bouts [E]"''','''"[V] (TBM 900), raccord avant [P] ; écart en largeur et raccords de la paroi [E]"''')
t=rem(t,'''"[F] gauche ; droite par symétrie, dos et tubes [E]"''','''"[F] gauche ; palier droit, dos et tubes [E]"''')
t=rem(t,"((RAC1, (-11.10, -87.25)), (RAC2, (-12.35, -86.45)))","((RAC1, (-11.75, -87.30)), (RAC2, (-12.95, -86.50)))")
ecrit("pieces_train_verin.py",t,c)
t,c=lit("pieces_train_soute.py")
t=rem(t,"def fente(): return enveloppe([(76.36, -18.00, .36), (76.36, -21.65, .36)], 12)      # paroi droite, repere MPD [V] ; mesuree a u 78,1, avancee de 1,75 in : la semelle du support du verin couvre cette place dans les cotes communes",
"def fente(): return enveloppe([(78.10, -18.00, .36), (78.10, -21.65, .36)], 12)      # paroi droite, repere MPD, a la place mesuree [V]")
t=rem(t,'''descend vers le bord de l'ouverture [V], avance avec elle."""''','''descend vers le bord de l'ouverture [V]."""''')
t=rem(t,"P = souple([q(-76.36, -21.2, -.25), q(-76.42, -21.75, .10), q(-76.75, -22.6, .20), q(-77.10, -23.3, .16), q(-77.25, -24.0, .15), q(-77.28, -24.75, .20)], .5)",
"P = souple([q(-78.10, -21.2, -.25), q(-78.16, -21.75, .10), q(-78.45, -22.6, .20), q(-78.70, -23.3, .16), q(-78.80, -24.0, .15), q(-78.82, -24.75, .20)], .5)")
t=rem(t,"rect(1.80, 5.30, .22, 86.84, -16.05)","rect(1.80, 5.30, .22, 86.84, -12.45)")
t=rem(t,"q.T(tra(86.84 + u, -16.05 + w, .075)","q.T(tra(86.84 + u, -12.45 + w, .075)")
t=rem(t,"if math.hypot(u - 79.4, v + 19.5) > 1.75 and not (86 < u < 88 and -18.9 < v < -13.2): P.append(r.T(MPD @ tra(u, v, w)))                    # place du pied de l'oeil arriere du verin et de la platine des raccords",
"if not (75 < u < 77.1 and -16.2 < v < -13.6) and not (86 < u < 88 and -15.2 < v < -9.7): P.append(r.T(MPD @ tra(u, v, w)))                    # place de l'embase de l'oeil arriere du verin et de la platine des raccords")
t=rem(t,"CRAN = (-6.34, -16.62)                                # coin du cran de droite : le corps du verin rentre passe jusqu'a x -6,19 et y -16,77 (section balayee mesuree sur le module verin)",
"CRAN = (-6.34, -13.70)                                # coin du cran de droite : le cylindre plat de l'arriere du verin y passe jusqu'a x -6,15 et y -13,9")
ecrit("pieces_train_soute.py",t,c)
print("ok")

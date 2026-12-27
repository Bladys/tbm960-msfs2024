# Libelles du constat 10 ; constat 9
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/train_haut/src/"
def lit(f): return open(S + f, encoding="utf-8", newline="").read()
def ecrit(f, t): open(S + f, "w", encoding="utf-8", newline="").write(t)
def rempl(f, L):
    t = lit(f)
    for a, b in L:
        n = t.count(a); assert n == 1, (f, n, a[:100]); t = t.replace(a, b)
    ecrit(f, t); print(f, len(L))
rempl("pieces_train_verin.py", [
    ('"Ferrure en chape de la paroi droite : elle retient l\'arrière du vérin", "[E] ; place [V]"', '"Pied, axe et écrou de l\'œil arrière du vérin, contre la paroi droite", "écrou et œil nu [V] (TBM 900) ; pied [E]"'),
    ('"Flexibles hydrauliques du vérin et gaines anti-feu le long de la paroi droite", "[V] ; trajet [E]"', '"Flexibles hydrauliques du vérin et deux grosses durites anti-feu du côté droit", "[V] (TBM 900) ; trajet et raccords des bouts [E]"')])
rempl("cotes_train.py", [
    ("RESSORT = dict(r=.675, collier=-81.25, r_collier=.86, r_tige=.36, trou=(-4.40, -23.00, -92.0))", "RESSORT = dict(r=.58, collier=-78.0, r_collier=.86, r_tige=.33, trou=(-4.40, -24.00, -92.0))"),
    ("collier blanc puis tige chromee et chape [P] ", "collier blanc puis tige chromee et chape [P] ; axe, diametre et collier releves sur trois images de la video d'un TBM 900, cameras calees [V]")])
rempl("pieces_train_direction.py", [
    ("(2.35, .675), (Z_JOINT, .675), (Z_JOINT, 0)], 20, fin, seuil=30)", '(2.35, K.RESSORT["r"]), (Z_JOINT, K.RESSORT["r"]), (Z_JOINT, 0)], 20, fin, seuil=30)'),
    ("[(2.362, 0), (2.362, .295), (3.0, .295), (3.35, .325), (4.12, .350), (4.16, rt), (zc - .50, rt), (zc - .50, 0)]", "[(2.362, 0), (2.362, .295), (2.56, .295), (2.72, .325), (2.92, .350), (2.96, rt), (zc - .50, rt), (zc - .50, 0)]"),
    ("A_GRAISSEUR = -88.0                               # graisseur, a -96,5 sur la piece reelle : sur le tube raccourci il traverserait le passe-cloison, il est pose devant et n'y touche jamais [E]",
     "A_GRAISSEUR = -87.7                               # tete a six pans du graisseur, tournee vers la roue : relevee sur trois images de la video d'un TBM 900 [V]"),
    ("(revolution([(-.06, 0), (-.06, .225), (.10, .225), (.11, .16), (.20, .16), (.21, .105), (.33, .085), (.33, 0)], 10, \"train_blanc\", seuil=30)).T(ray(zg, 90))",
     "(rond(-.06, .035, .30, 14, \"train_blanc\") + six_pans(.46, .16, fin=\"train_blanc\", z0=.02) + rond(.17, .20, .10, 8, \"acier_nu\")).T(ray(zg, 90))")])
rempl("pieces_train_soute.py", [
    ("# contour du passe-cloison : le tube, de rayon 0,675, va de x -5,73 a -3,70 selon le braquage", "# contour du passe-cloison : le tube, de rayon 0,58, va de x -5,63 a -3,80 selon le braquage"),
    ("(.225, .895), (.235, .845), (.165, .82), (.215, .795), (.225, .755), (.19, .740), (-.02, .740), (-.05, .715)]", "(.225, .895), (.235, .845), (.165, .80), (.215, .745), (.225, .685), (.19, .655), (-.02, .650), (-.05, .622)]"),
    ("((-6.35, -23.72), (-3.02, -23.72))", "((-6.35, -24.55), (-3.02, -24.55))"),
    ("(-6.25, -25.05), (-2.6, -24.95), (.9, -24.95)", "(-6.25, -25.30), (-2.6, -25.05), (.9, -24.95)")])

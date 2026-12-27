p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py"; s=open(p,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    if s.count(a)!=n: raise SystemExit("introuvable ou multiple (%d) : %s"%(s.count(a),a[:130]))
    s=s.replace(a,b)
# --- ouverture : cran du verin d'apres la section balayee, et plus de marche en bas
r('''Y_HAUT = -14.30                                       # la vraie ouverture s'arrete la en haut [V] ; la decoupe commune de la cloison monte plus haut
''','''Y_HAUT = -14.30                                       # la vraie ouverture s'arrete la en haut [V] ; la decoupe commune de la cloison monte plus haut
CRAN = (-6.34, -16.62)                                # coin du cran de droite : le corps du verin rentre passe jusqu'a x -6,19 et y -16,77 (section balayee mesuree sur le module verin)
''')
r('''K.DECOUPE_CLOISON et 0,02 de jeu. En bas il s'elargit de 0,2 pour les cornieres de charniere ;
    le cran de droite est releve de 0,28 et ecarte de 0,14 : le corps du verin rentre y passe. A gauche, tout contour de K convient ; a droite, six points."""
    g, d = ([(x, y) for x, y in K.DECOUPE_CLOISON if c * x > 0] for c in (1, -1)); xb = g[-1][0] + .02; G = []
''','''K.DECOUPE_CLOISON et 0,02 de jeu. En bas il s'elargit de 0,2 pour les poutres et les cornieres de charniere ;
    le cran de droite s'ouvre au moins jusqu'a CRAN. A gauche, tout contour de K convient ; a droite, six points."""
    g, d = ([(x, y) for x, y in K.DECOUPE_CLOISON if c * x > 0] for c in (1, -1)); xb = g[-1][0] + .22; G = []
''')
r('''    _, b, c, e, f, h = d; D = [(b[0] - .02, b[1] + .02), (c[0] - .14, c[1] + .02), (e[0] - .14, e[1] + .28), (f[0] - .02, f[1] + .28), (h[0] - .02, Y_HAUT)]
    return G + [(xb, -23.55), (xb + .20, -23.55), (xb + .20, None)], [(-xb - .20, None), (-xb - .20, -23.55), (-xb, -23.55)] + D
''','''    G[-1] = (xb, G[-1][1]); _, b, c, e, f, h = d; xc, yc = min(c[0] - .02, CRAN[0]), max(e[1] + .02, CRAN[1])
    return G + [(xb, None)], [(-xb, None), (-xb, b[1] + .02), (xc, b[1] + .02), (xc, yc), (f[0] - .02, yc), (h[0] - .02, Y_HAUT)]
''')
# --- pied des parois : la marche se fait derriere la virole
r('''def sol(x, a, d=.05): return y_peau(x, a) + (d if a < A_VIR else max(d, .23))        # d = .10 : dessus de la tole du ventre''','''def sol(x, a, d=.05): return y_peau(x, a) + (d if a < A_VIR - .05 else max(d, .23))        # d = .10 : dessus de la tole du ventre''')
r("A_BAS = np.array([-75.06, -76.3, A_VIR + .02, A_VIR - .04,","A_BAS = np.array([-75.06, -76.3, A_VIR - .02, A_VIR - .08,")
# --- bas du tuyau droit : a cote du bout de la poutre des trappes
r('''    # bas du tuyau : il se deporte pour passer derriere le bout de la corniere de charniere, et sort par une petite platine
    p = p + balaye(coude([(-6.95, -22.9, A_F + .58), (-6.98, -23.35, A_F + .56), (-7.19, -23.95, A_F + .435), (-7.19, -25.49, A_F + .435)], .8, 24), .235, 10, FLEX)
    return p + bloc(rect(.62, .72, .10, -7.05, A_F + .54),''','''    # bas du tuyau : il se deporte pour passer derriere le bout de la poutre des trappes, et sort par une petite platine
    p = p + balaye(coude([(-6.95, -22.9, A_F + .58), (-6.98, -23.35, A_F + .56), (-7.21, -23.95, A_F + .40), (-7.21, -25.49, A_F + .40)], .8, 24), .23, 10, FLEX)
    return p + bloc(rect(.62, .72, .10, -7.12, A_F + .52),''')
r("(0, sol(7.05, A_F + .54, .095), 0)","(0, sol(7.12, A_F + .52, .095), 0)")
# --- bride de l'embout de la gaine : sous le bord de la decoupe commune
r("revolution([(-.02, 1.10), (-.02, 1.60), (.07, 1.60), (.09, 1.58), (.09, 1.10)], 20,","revolution([(-.02, 1.10), (-.02, 1.53), (.07, 1.53), (.09, 1.51), (.09, 1.10)], 20,")
r('tra(1.40, 0, .08))\n    return p','tra(1.33, 0, .08))\n    return p')
open(p,"w",encoding="utf-8",newline="\n").write(s); print("ok")

p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py"; s=open(p,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    if s.count(a)!=n: raise SystemExit("introuvable ou multiple (%d) : %s"%(s.count(a),a[:110]))
    s=s.replace(a,b)
r('''A_AV, A_PAN = -75.02, -75.08                        # bord avant du caisson, face arriere du panneau avant (la cloison finit a -74,91)
''','''A_AV, A_PAN = -75.02, -75.08                        # bord avant du caisson, face arriere du panneau avant
A_CLO = -74.85                                      # face avant de la tole de la cloison pare-feu, lue sur CLOISON_PAREFEU (elle va de -74,91 a -74,85)
A_VIR = K.BANDE_VENTRE["a"][0]                      # fin de la virole arriere du capot, epaisse de 0,19 : devant ce bras le caisson s'arrete a 0,23 de la peau
''')
r('''def sol(x, a, d=.05): return y_peau(x, a) + d        # d = .10 : dessus de la tole du ventre''','''def sol(x, a, d=.05): return y_peau(x, a) + (d if a < A_VIR else max(d, .23))        # d = .10 : dessus de la tole du ventre''')
r("A_BAS = np.array([-75.06, -76.5, -78.2,","A_BAS = np.array([-75.06, -76.3, A_VIR + .02, A_VIR - .04, -78.2,")
r("(77.3, sol(XI, -77.3, .16)), (75.10, sol(XI, -75.1, .16))","(77.5, sol(XI, -77.5, .16)), (77.3, sol(XI, -77.3, .26)), (75.10, sol(XI, -75.1, .26))")
r("yb = sol(xe, a, .14); w = .35","yb = sol(xe, a, .14 if a < -78 else .26); w = .35")
r('XV, (A0V, A1V), RV = K.BANDE_VENTRE["x"], K.BANDE_VENTRE["a"], .8','XV, A0V, A1V, RV = K.BANDE_VENTRE["x"], A_VIR - .04, K.BANDE_VENTRE["a"][1], .8')
# seuil : pose sur la peau interieure du capot (0,17)
r("((.02, .13), (.46, .13), (.46, .33), (.02, .33))","((.02, .175), (.46, .175), (.46, .33), (.02, .33))")
# gaine et tige : brides sur la face avant de la cloison
r("S.append(rond((G_X, -11.86 + r, -75.03), (0, 0, -1), 1.15, 20)); p = p + anneaux(S, \"alu_brut\"); B = repere((G_X, -11.86 + r, A_PAN + .08), (0, 0, 1))","S.append(rond((G_X, -11.86 + r, A_CLO - .03), (0, 0, -1), 1.15, 20)); p = p + anneaux(S, \"alu_brut\"); B = repere((G_X, -11.86 + r, A_CLO), (0, 0, 1))")
r("# embout metallique conique, coude et bride sur le panneau avant [E]","# embout metallique conique, coude et bride sur la cloison pare-feu [E]")
r("a, b = v_(-3.97, -10.90, A_PAN + .10), v_(-.59, -14.87, -71.5)","a, b = v_(-3.97, -10.90, A_CLO + .02), v_(-.59, -14.87, -71.5)")
r("tenue par une equerre sur le panneau avant","tenue par une equerre sur la cloison pare-feu")
# tuyaux : ils arrivent droit sur le panneau avant
r("coude([(xd, Y(-79.4, d0), -79.4), (xd, Y(-77.6, d0), -77.4), (xd, -10.95, -74.93)], 1.2, 24), .30, 12, GRIS)","coude([(xd, Y(-79.4, d0), -79.4), (xd, Y(-77.6, d0), -77.5), (xd, -10.62, -75.9), (xd, -10.62, -74.96)], [1.2, .7], 24), .30, 12, GRIS)")
r("coude([(xg, Y(-77.7, d1), -77.7), (xg, Y(-77.2, d1), -77.15), (xg, -10.88, -74.93)], .8, 24), .41, 14, GRIS)","coude([(xg, Y(-77.7, d1), -77.7), (xg, Y(-77.3, d1), -77.25), (xg, -10.66, -75.75), (xg, -10.66, -74.96)], [.8, .5], 24), .41, 14, GRIS)")
r("m = coude([(xg, Y(-77.4, d1), -77.4), (xg, Y(-77.2, d1), -77.15), (xg, -10.56, -75.47)], .8, 24)","m = coude([(xg, Y(-77.6, d1), -77.6), (xg, Y(-77.3, d1), -77.25), (xg, -10.45, -75.95)], .8, 24)")
r("(.09, r + .13), (.09, r - .02)], 12, CAOUT, ferme=True).T(repere((x, y, A_PAN - .02), (0, .30, -1)))","(.09, r + .13), (.09, r - .02)], 12, CAOUT, ferme=True).T(repere((x, y, A_PAN - .02), (0, 0, -1)))")
open(p,"w",encoding="utf-8",newline="\n").write(s); print("ok")

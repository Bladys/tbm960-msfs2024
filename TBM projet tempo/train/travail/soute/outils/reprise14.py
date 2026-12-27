# les cotes du caisson, de la decoupe et du passe-cloison viennent de cotes_train ; aucune forme ne doit changer
p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py"; s=open(p,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    if s.count(a)!=n: raise SystemExit("introuvable ou multiple (%d) : %s"%(s.count(a),a[:130]))
    s=s.replace(a,b)
r('''# profil du plafond (a, y), de l'avant vers l'arriere : plis transversaux a -76,8 et -79,8 [V], pan coupe arriere de K.CAISSON
PLAFOND = [(-75.02, -10.26), (-76.70, -9.115), (-76.93, -9.03), (-79.68, -8.91), (-79.95, -8.90), (-90.28, -8.90), (-90.52, -8.99), (-92.00, -10.31), (-92.13, -10.52), (-92.125, -10.80)]
_t = norme((0, -15.2, .15))                         # descente de la paroi arriere
''','''(_, YP), (A_CO, _), (A_F, Y_F), (A_BF, Y_BF) = K.CAISSON      # hauteur du plafond ; arete haute du pan coupe ; haut puis bas de la paroi arriere : tout l'arriere du puits se cale dessus
PENTE = (A_BF - A_F) / (Y_F - Y_BF)
# profil du plafond (a, y), de l'avant vers l'arriere : plis transversaux a -76,8 et -79,8 [V], pan coupe arriere de K.CAISSON
PLAFOND = [(-75.02, YP - 1.36), (-76.70, YP - .215), (-76.93, YP - .13), (-79.68, YP - .01), (-79.95, YP), (A_CO + .12, YP), (A_CO - .12, YP - .09), (A_F + .10, Y_F + .09), (A_F - .03, Y_F - .12), (A_F - .025, Y_F - .40)]
''')
r("MPL = repere((0, -8.9, 0), (0, -1, 0), (0, 0, -1))","MPL = repere((0, YP, 0), (0, -1, 0), (0, 0, -1))")
r("MAR = repere((0, -10.4, -92.1), (0, .15 / 15.2, 1), (1, 0, 0))","MAR = repere((0, Y_F, A_F), (0, PENTE, 1), (1, 0, 0))")
r("def var(y): return (y + 10.4) / MAR[1, 1]            # ordonnee locale de la paroi arriere\n","def var(y): return (y - Y_F) / MAR[1, 1]             # ordonnee locale de la paroi arriere\ndef fond(y): return A_F + (Y_F - y) * PENTE          # bras de la paroi arriere a la hauteur y\n")
r("-84.0, -86.2, -88.2, -90.2, -92.15])","-84.0, -86.2, -88.2, A_F + 1.9, A_F - .05])")
r("(79.8, -8.85), (90.44, -8.85), (92.15, -10.36)]","(79.8, YP + .05), (.04 - A_CO, YP + .05), (.05 - A_F, Y_F + .04)]")
r("(-87.28, -91.98, .045, 7, 9)","(-87.28, A_F + .12, .045, 7, 9)")
r("y_plaf(-u) - .30 if -u > -90.3 else","y_plaf(-u) - .30 if -u > A_CO + .1 else")
r("(-87.7, .7), (-88.7, 1), (-89.6, .7), (-90.28, 0), (-90.52, 0), (-91.2, .6), (-92.00, 0), (-92.13, 0), (-92.125, 0)]","(A_CO + 2.7, .7), (A_CO + 1.7, 1), (A_CO + .8, .7), (A_CO + .12, 0), (A_CO - .12, 0), (A_CO - .8, .6), (A_F + .10, 0), (A_F - .03, 0), (A_F - .025, 0)]")
r("PASSE = [(-4.42, -23.0, 1.0), (-5.05, -23.0, 1.0)]  # contour du passe-cloison","X_TR, Y_TR = K.RESSORT[\"trou\"][0] - .02, K.RESSORT[\"trou\"][1]\nPASSE = [(X_TR, Y_TR, 1.0), (X_TR - .63, Y_TR, 1.0)]  # contour du passe-cloison")
r("; fond = [(x, var(sol(x, -91.98))) for x in X[::-1]]","; bas = [(x, var(sol(x, A_F + .12))) for x in X[::-1]]")
r("p = extrusion([(X[0], var(-10.40)), (X[-1], var(-10.40))][::-1] + [(x, v) for x, v in fond[::-1]], -EP","p = extrusion([(X[0], 0.0), (X[-1], 0.0)][::-1] + [(x, v) for x, v in bas[::-1]], -EP")
r("np.vectorize(var)(B + (-10.42 - B) * T_)","np.vectorize(var)(B + (Y_F - .02 - B) * T_)")
i=s.index("    L = [(-6.62, var(-20.15))"); j=s.index("\n",i); t=s[i:j]; assert t.count("-91.95")==5; s=s[:i]+t.replace("-91.95","A_F + .15")+s[j:]
r("[[(c * (XI - .055 - p), y, -92.1 + (y + 10.4) / -15.2 * .15 + .055 + r) for p, r in q] for y in (-10.62, -17.5, sol(7.0, -91.6, .16))]","[[(c * (XI - .055 - p), y, fond(y) + .055 + r) for p, r in q] for y in (Y_F - .22, -17.5, sol(7.0, A_F + .5, .16))]")
r("EP / (1 if a < -77 and a > -90 else 1)","EP")
i=s.index("OUV_G = [("); j=s.index("def _sol_av(L)")
s=s[:i]+'''Y_HAUT = -14.30                                       # la vraie ouverture s'arrete la en haut [V] ; la decoupe commune de la cloison monte plus haut


def _ouverture():
    """Bord de l'ouverture, a gauche (du haut vers le bas) puis a droite (du bas vers le haut) : K.DECOUPE_CLOISON et 0,02 de jeu. En bas il s'elargit pour les cornieres de charniere ;
    le cran de droite est releve de 0,28 et recule de 0,12 : le corps du verin rentre y passe."""
    g, d = ([(x, y) for x, y in K.DECOUPE_CLOISON if c * x > 0] for c in (1, -1)); xb = g[-1][0] + .02; cran = max(range(len(d) - 1), key=lambda i: d[i + 1][1] - d[i][1] if d[i][0] < d[-1][0] - .5 and d[i][0] > d[0][0] + .1 else -1)
    G = [(x + .02, min(y + .02, Y_HAUT)) for x, y in g[:-1]] + [(xb, -23.55), (xb + .20, -23.55), (xb + .20, None)]; D = [(-xb - .20, None), (-xb - .20, -23.55), (-xb, -23.55)]
    for i, (x, y) in enumerate(d[1:], 1): D.append((x - (.14 if i in (cran, cran + 1) else .02), min(y + (.28 if i in (cran + 1, cran + 2) and i < len(d) - 1 else .02), Y_HAUT)))
    return G, D


OUV_G, OUV_D = _ouverture()


'''+s[j:]
r("np.arange(a0, -91.75, -.42)","np.arange(a0, A_F + .35, -.42)")
r("[(x, -9.00, -90.47) for x in (-7.36, 0, 7.36)]","[(x, YP - .10, A_CO - .07) for x in (-7.36, 0, 7.36)]")
r("[((-4.42 if math.cos(t) > 1e-9 else -5.05) + r * math.cos(t), var(-23.0) + r * math.sin(t))","[((X_TR if math.cos(t) > 1e-9 else X_TR - .63) + r * math.cos(t), var(Y_TR) + r * math.sin(t))")
r("lim = -92.1 + (p.v[:, 1] + 10.4) / -15.2 * .15 - .05","lim = fond(p.v[:, 1]) - .05")
i=s.index("def tuyau_droit():"); j=s.index("def tuyau_gauche():"); t=s[i:j]
for a,b,n in (("x, a, xd, d = -6.98, -91.56, -6.50, .50","x, a, xd, d = -6.98, A_F + .54, -6.50, .50",1),("aa=-91.52","aa=A_F + .58",1),("(xd, yh, -91.32)","(xd, yh, A_F + .78)",1),("aa=-91.50)","aa=A_F + .60)",1),("(-6.95, -22.9, -91.52)","(-6.95, -22.9, A_F + .58)",1),("(-6.98, -23.35, -91.54)","(-6.98, -23.35, A_F + .56)",1),("-91.665","A_F + .435",2),("-91.56","A_F + .54",2)):
    assert t.count(a)==n,(a,t.count(a)); t=t.replace(a,b)
s=s[:i]+t+s[j:]
r("a0 = -45.00; q = [(0, .43)","a0, am = K.A_AVANT + .05, K.A_AVANT + .25; q = [(0, .43)"); s=s.replace("y_peau(x, -44.8)","y_peau(x, am)")
r("np.linspace(A0V, -93.4, len(L))","np.linspace(A0V, a9 - 1.6, len(L))"); r("[(XV, -95.2), (XV, A1V)","[(XV, a9 - 3.4), (XV, A1V)")
r("np.interp(-C[t, 1], [91.0, 91.6], [0, 1])","np.interp(-C[t, 1], [-K.A_PUITS_AR - .8, -K.A_PUITS_AR - .2], [0, 1])")
r("for a in (-79.4, -83.3, -86.9, -90.0): pose(","for a in (-79.4, -83.3, -86.9, K.A_PUITS_AR + 1.8): pose(")
r("np.arange(76.0, 89.9, 1.75)","np.arange(76.0, -.5 - A_CO, 1.75)"); r("(80.4, 82.2, 84.0, 85.6, 88.4, 90.0)","(80.4, 82.2, 84.0, 85.6, 88.4, -2.1 - A_F)")
r("(-87.46, .02), (-90.10, .01))","(-87.46, .02), (A_CO + .30, .01))"); r("tra(x, var(-10.70), .065)","tra(x, var(Y_F - .30), .065)")
open(p,"w",encoding="utf-8",newline="\n").write(s); print("ok")

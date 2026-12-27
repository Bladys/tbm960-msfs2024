from rempl import rempl
rempl("60_champs.py", [
 ("def f_haut(P):\n    r = REL(P);", "def f_haut(P, nu=False):\n    \"\"\"garniture claire ; nu : sans ses fentes\"\"\"\n    r = REL(P);"),
 ("g, h = f_poignee(P, r, ch); f = i2(i2(u2(f, g, .16), -h, .02), -fente_air(P, q), .02); f = i2(np.maximum(f, dos), .0175 - vers_clair(P, r), .05)\n    for g in TROUS_HAUT: f = i2(f, -g(P), .02)",
  "g, h = f_poignee(P, r, ch); f = u2(f, g, .16); f = f if nu else i2(i2(f, -h, .02), -fente_air(P, q), .02); f = i2(np.maximum(f, dos), .0175 - vers_clair(P, r), .05)\n    for g in (() if nu else TROUS_HAUT): f = i2(f, -g(P), .02)"),
 ("def f_bas(P):\n", "def f_bas(P, nu=False):\n"), ("    for g in TROUS_BAS: f = i2(f, -g(P), .02)\n    return f", "    for g in (() if nu else TROUS_BAS): f = i2(f, -g(P), .02)\n    return f"),
 ("def f_acc(P):\n", "def f_acc(P, nu=False):\n"), ("    for g in TROUS_ACC: f = i2(f, -g(P), .02)\n    return f", "    for g in (() if nu else TROUS_ACC): f = i2(f, -g(P), .02)\n    return f"),
 ("TROUS_ACC.append(fente_(M_NEZ, 1.60, 1.60, .46));", "TROUS_ACC.append(fente_(M_NEZ, 1.60, 1.60, .46)); TROUS_ACC.append(fente_(M_NEZ, 2.24, 2.24, 0.0));")])
t = open("blocs/60_champs.py", encoding="utf8").read()
i = t.index("def cache_haut(P):"); j = t.index("def coule_(f, lo, hi")
t = t[:i] + '''def creux_de(P, L):
    """distance aux parois des evidements de la liste L"""
    m = np.full(len(P), 9.0)
    for g in L: m = np.minimum(m, np.abs(g(P)))
    return m


def cache_haut(P):
    """points des faces cachees de la garniture claire : dos contre le caisson, dessous de la peau d'embrasure et collerette, tranche contre la partie foncee, fond des fentes, qui est double"""
    r = REL(P); d, w = r[2], r[4]; ch, fa, dos = tronc(r, True); q = paroi(r); g = np.minimum(np.minimum(2.39 - 4 * np.maximum(0, .35 - r[9]) - .573 * w + .819 * d, 1.22 - w), -q - .20); l = .0175 - vers_clair(P, r)
    m = np.minimum(np.minimum(np.abs(f_poignee(P, r, ch)[1]), np.abs(fente_air(P, q))), creux_de(P, TROUS_HAUT)); return (((np.abs(dos) < .05) | (np.abs(g) < .05) | (np.abs(l) < .05)) & (np.minimum(np.minimum(np.abs(ch), np.abs(fa)), np.abs(q)) > .05)) | ((m < .05) & (f_haut(P, True) < -.07))


def soin_haut(P):
    """points a garder : bord des fentes des penes, de la poignee de maintien et de l'air, bord contre la partie foncee"""
    r = REL(P); ch, fa, dos = tronc(r, True); q = paroi(r); m = np.minimum(np.minimum(np.abs(f_poignee(P, r, ch)[1]), np.abs(fente_air(P, q))), creux_de(P, TROUS_HAUT)); l = .0175 - vers_clair(P, r)
    return ((m < .05) & (f_haut(P, True) >= -.07)) | ((np.abs(l) < .06) & (np.minimum(np.abs(ch), np.abs(fa)) < .08))


def cache_bas(P):
    r = REL(P); ch, fa, dos = tronc(r, False); x, y, a = P.T; b = np.zeros(len(P), bool)
    for o, R_ in ((MV.BOUTON, .62), (MV.INT, .935)): b |= (np.hypot(y - o[1], a - o[2]) < R_ + .04) & (x > x_fond(a) + .05)
    return b | (f_acc(P) < -.03) | (((np.abs(dos) < .05) | (np.abs(.0175 + vers_clair(P, r)) < .05)) & (np.minimum(np.abs(ch), np.abs(fa)) > .05)) | ((creux_de(P, TROUS_BAS) < .05) & (f_bas(P, True) < -.07))


def soin_bas(P):
    r = REL(P); ch, fa, dos = tronc(r, False); return ((creux_de(P, TROUS_BAS) < .05) & (f_bas(P, True) >= -.07)) | ((np.abs(.0175 + vers_clair(P, r)) < .06) & (np.minimum(np.abs(ch), np.abs(fa)) < .08))


def cache_acc(P): return (f_bas(P) < -.03) | (np.abs(P[:, 0] - x_fond(P[:, 2]) - .14) < .04) | ((creux_de(P, TROUS_ACC) < .05) & (f_acc(P, True) < -.07))


def soin_acc(P): return (creux_de(P, TROUS_ACC) < .05) & (f_acc(P, True) >= -.07)


''' + t[j:]
compile(t, "60", "exec"); open("blocs/60_champs.py", "w", encoding="utf8", newline="\n").write(t)
# ---- arcs d'un seul tenant
rempl("70_details.py", [('''        for i in range(len(A["parts"])):
            m, l, y0, y1 = DE.cadre_arc(A, i); t = m * RAD; Y_ = np.array([math.cos(t), math.sin(t)]); X_ = np.array([math.sin(t), -math.cos(t)]); o = np.array(A["c"]) + Y_ * (y0 + y1) / 2          # plan (a, y)
            DECORS.append(dict(nom="%s_%d" % (A["nom"], i + 1), sur="PP_GARNITURE_BAS", o=(float(x_fond(o[0])) - .25, float(o[1]), float(o[0])), n=(-1.0, 0, 0), x=(0, float(X_[1]), float(X_[0])), l=2 * l, h=y1 - y0, forme="rect", libelle=lib, ref="[O] planche 088 [M]"))''',
'''        t = A["haut"] * RAD; x0, x1, y0, y1 = A["boite"]; Y_ = np.array([math.cos(t), math.sin(t)]); X_ = np.array([math.sin(t), -math.cos(t)]); o = np.array(A["c"]) + X_ * (x0 + x1) / 2 + Y_ * (y0 + y1) / 2          # plan (a, y)
        DECORS.append(dict(nom=A["nom"], sur="PP_GARNITURE_BAS", o=(float(x_fond(o[0])) - .25, float(o[1]), float(o[0])), n=(-1.0, 0, 0), x=(0, float(X_[1]), float(X_[0])), l=x1 - x0, h=y1 - y0, forme="rect", libelle=lib, ref="[O] planche 088 [M]"))''')])
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/dessins_fus_porte_pilote.py"; t = open(f, encoding="utf8").read()
def r(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:100]); t = t.replace(a, b)
r("c centre, r rayons, parts morceaux, limite rouge et blanc, fleche : angle de sa base.", "c centre, r rayons, t bouts, limite rouge et blanc, fleche : angle de sa base, pointe : ses rayons et sa longueur ; haut : direction du haut de l'image, boite : ses bords (x0, x1, y0, y1) comptes depuis le centre.")
r("parts=((107.5, 127.4), (90.0, 107.5), (72.5, 90.0), (54.0, 72.5), (36.0, 54.0), (17.5, 36.0)), limite=72.5,", "t=(17.5, 107.5), haut=75.5, boite=(-1.60, 1.89, .82, 2.205), limite=72.5,")
r("parts=((110.5, 172.5), (50.0, 110.5), (-7.5, 50.0)), limite=110.5,", "t=(-7.5, 172.5), haut=82.5, boite=(-1.675, 1.675, -.015, 1.675), limite=110.5,")
r("a_blanc=(105.9, 75.5), a_rouge=(70.6, 23.8), haut=.295)", "a_blanc=(105.9, 75.5), a_rouge=(70.6, 23.8), lettre=.295)"); r("a_rouge=(103.2, 1.4), haut=.30)", "a_rouge=(103.2, 1.4), lettre=.30)")
i = t.index("def cadre_arc(A, i"); j = t.index("def dessine(dossier)"); t = t[:i] + t[j:]
i = t.index("    # ---- arcs PULL & TURN"); j = t.index("    # ---- PUSH, grave")
t = t[:i] + '''    # ---- arcs PULL & TURN et HOLD TO UNLOCK
    for A in (ARC_PULL, ARC_HOLD):
        r0, r1 = A["r"]; rm = (r0 + r1) / 2; f = police("arialbd.ttf", A["lettre"]); x0, x1, y0, y1 = A["boite"]; t = Toile(x1 - x0, y1 - y0); c = (-(x0 + x1) / 2, -(y0 + y1) / 2); m = A["haut"]; pt = lambda r, a: (c[0] + r * math.sin((m - a) * RAD), c[1] + r * math.cos((m - a) * RAD))
        sec = lambda ra, rb, ta, tb: [pt(rb, ta + (tb - ta) * k / 90) for k in range(91)] + [pt(ra, tb + (ta - tb) * k / 90) for k in range(91)]
        fin, deb = A["t"]; e = .020; de = e / rm / RAD; t.poly(sec(r0, r1, fin, A["limite"]), rouge); t.poly(sec(r0 + e, r1 - e, fin + de, A["limite"]), blanc); t.poly(sec(r0, r1, A["limite"], deb), rouge)
        if A["fleche"]:          # pointe droite, plus large que la bande des deux cotes
            u = pt(1.0, A["fleche"]); v = (u[0] - c[0], u[1] - c[1]); w = (-v[1], v[0]); a0, a1, am, lp = A["pointe"]; t.poly([(c[0] + v[0] * x + w[0] * y, c[1] + v[1] * x + w[1] * y) for x, y in ((a0, -.004), (a1, -.004), (am, lp))], rouge)
        else: t.poly(sec(1.03, r0 + .01, 71.6, 108.4), rouge)          # base du triangle rouge, dont le reste est sur la cuvette du bouton
        t.en_arc(A["blanc"], f, blanc, c, rm, *A["a_blanc"], m); t.en_arc(A["rouge"], f, rouge, c, rm, *A["a_rouge"], m); t.garde(A["nom"])

''' + t[j:]
r("from PIL import Image, ImageDraw, ImageFont, ImageChops", "from PIL import Image, ImageDraw, ImageFont"); r("\nLes deux arcs rouges et blancs sont coupes en morceaux, pour epouser la paroi sans se deformer.\"\"\"", "\"\"\"")
compile(t, f, "exec"); open(f, "w", encoding="utf8", newline="\n").write(t)
z = open("zdec.py", encoding="utf8").read(); i = z.index("    for i in range(len(A[\"parts\"])):"); j = z.index("l, h = DE.TAILLES"); z = z[:i] + '''    x0, x1, y0, y1 = A["boite"]; m = A["haut"]; im = Image.open(D + A["nom"] + ".png").convert("RGBA"); im = im.resize((round((x1 - x0) * k), round((y1 - y0) * k)), 3).rotate(m - 90, expand=True, resample=3); t = m * math.pi / 180; p, q = (x0 + x1) / 2, (y0 + y1) / 2; c = (A["c"][0] + math.sin(t) * p + math.cos(t) * q, A["c"][1] - math.cos(t) * p + math.sin(t) * q); o.alpha_composite(im, (round(X(c[0]) - im.width / 2), round(Y(c[1]) - im.height / 2)))
''' + z[j:]; open("zdec.py", "w", encoding="utf8", newline="\n").write(z); print("ok")

"""maj24, deuxieme partie : champs (bloc 60)"""
B = "blocs/60_champs.py"; t = open(B, encoding="utf-8").read()
def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
i0 = t.index("def paroi(r):"); i1 = t.index("_AIR = [None]")
t = t[:i0] + '''def paroi(r):
    """distance signee a la paroi de l'embrasure, positive du cote de la glace"""
    p = -r[4]; i = np.nonzero((np.abs(r[4]) < 3.2) & (r[2] < -.4) & (r[2] > -5.0))[0]
    if len(i): p[i] = paroi5(r[:2, i].T, r[2, i], r[12, i])
    return p


''' + t[i1:]
# poignee de maintien : bourrelet qui longe la paroi, rampe en haut, marche en bas, ouverture en amande
i0 = t.index("_LEV = C._polygone("); i1 = t.index("FENTE_AIR = np.array(")
t = t[:i0] + '''Q_HP = (-.30, .34, .40)                                                               # poignee de maintien : debut de sa rampe du haut (q), pente de la rampe, relief sur la paroi [M] hahf_pilote : facette claire en triangle, t980_pilote_z
D_HP = 1.86                                                                          # son bord libre, sous la peau : croise entre t980_pilote_z, hahf_pilote et n960dh_pilote (w -.1, d -1,8 a -1,95)
Q_FP = (-.12, 2.98)                                                                  # ouverture sous ce bord : ses deux bouts [M] trois photos


def d_fpo(q):
    """bord de l'ouverture du cote de la peau : une amande"""
    t = np.clip((q - Q_FP[0]) / (Q_FP[1] - Q_FP[0]), 0, 1); return -1.80 + .34 * np.interp(t, [0, .10, .25, .45, .70, .90, 1.0], [0, .62, .95, 1.0, .90, .66, .40])


''' + t[i1:]
i0 = t.index("def f_poignee(P, r, ch):"); i1 = t.index("def f_haut(P, nu=0):")
t = t[:i0] + '''def qv(P): a, y = P[:, 2] + 129.2, P[:, 1] - 22.2; return a * .809 - y * .588, a * .588 + y * .809          # repere de la poignee de maintien : q le long du montant oblique, v en travers


def f_poignee(P, r, p):
    """poignee de maintien : le montant s'epaissit devant la paroi, en suivant sa pente, et son bord libre laisse une ouverture en amande ou passer les doigts [O] figure du manuel [M] t980_pilote_z, hahf_pilote, n960dh_pilote ; p : distance a la paroi. Rend le bourrelet et l'ouverture"""
    d = r[2]; q, v = qv(P); k = Q_HP[2] * np.clip((d + 3.30) / 1.05, 0, 1); k = np.minimum(k, np.maximum(Q_HP[1] * (q - Q_HP[0] - .30 * np.clip(v + .8, -.5, 1.6)), 0)); bas = (q - 4.55) * .79 - (v + .85) * .614
    g = i2(i2(p - k, d + D_HP, .07), np.maximum(bas, np.maximum(Q_HP[0] - q, .02 - k)), .03); o = np.maximum(np.maximum(d - d_fpo(q), -D_HP - .10 - d), np.maximum(np.maximum(Q_FP[0] - q, q - Q_FP[1]), v - .6)); return g, o


''' + t[i1:]
rem("r = REL(P); d, w, pw, D, wi = r[2], r[4], r[9], r[10], r[12]; ch, fa, dos = tronc(r, True)", "r = REL(P); d, w, pw, D = r[2], r[4], r[9], r[10]; ch, fa, dos = tronc(r, True)")
rem("np.clip((-2.72 - D) * .8, .05, .36) * (1 - ap) + .11 * ap)", "np.clip((-2.72 - D) * .8, .05, .22) * (1 - ap) + .11 * ap)")
rem("f = i2(f, np.minimum(d + 1.44, 1.22 - w), .02); g, h = f_poignee(P, r, ch); f = u2(f, g, .16); f = f if nu else i2(i2(f, -h, .02), -fente_air(P, q), .02)", "g, h = f_poignee(P, r, q); f = u2(f, g, .04); f = i2(f, np.minimum(d - r[12], 1.22 - w), .02); f = f if nu else i2(i2(f, -h, .02), -fente_air(P, q), .02)")
rem("(nu, lambda P: f_poignee(P, REL(P), np.full(len(P), -9.0))[1], 0)", "(nu, lambda P: (lambda r: f_poignee(P, r, paroi(r))[1])(REL(P)), 0), (lambda P: paroi(REL(P)), lambda P: (lambda r: r[2] - r[12])(REL(P)), 0)")
# entaille du bas du renfoncement, pour la palette du marchepied
rem("CH_BAS = .07 ", '''def f_palette(P):
    """entaille sous le renfoncement : la palette du marchepied replie y passe"""
    x, y, a = P.T; return np.maximum(np.maximum(np.abs(a + 121.2) - 2.12, y + 9.84), 21.12 - x)


CH_BAS = .07 ''')
rem("    if nu == 6: return f\n    for g in LOGE_BAS: f = np.maximum(f, -g(P))\n    for g in (() if nu else TROUS_BAS): f = i2(f, -g(P), .02)\n", "    if nu == 6: return f\n    for g in LOGE_BAS + [f_palette]: f = np.maximum(f, -g(P))\n    for g in (() if nu else TROUS_BAS): f = i2(f, -g(P), .02)\n")
rem("[(lambda P: f(P, 6), LOGE_BAS[0], 0)]", "[(lambda P: f(P, 6), LOGE_BAS[0], 0), (lambda P: f(P, 6), f_palette, 0)]")
# anneau d'air : pose plus bas, dans un lamage plat
rem("M[:3, 3] += M[:3, 2] * float(np.percentile(h, 88)); _REP[\"anneau\"] = M", "M[:3, 3] += M[:3, 2] * (float(np.percentile(h, 88)) - ENF_AN); _REP[\"anneau\"] = M")
rem("TROUS_BAS.append(fente_(M, 2 * AN_T + .10, 2 * AN_T + .10, .20))", "TROUS_BAS.append(fente_(M, 2 * AN_T + .10, 2 * AN_T + .10, .20)); TROUS_BAS.append(fente_(M, 2 * AN_R + .06, 2 * AN_R + .06, 0.0))")
rem("AN_R, AN_T = 1.375, .92 ", "ENF_AN = .16                                                                         # l'anneau est enfonce dans la garniture : porte fermee, il vient au contact de l'anneau de l'encadrement\nAN_R, AN_T = 1.375, .92 ")
open(B, "w", encoding="utf-8", newline="\n").write(t); print("60 ecrit", len(t))

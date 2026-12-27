from rempl import rempl
rempl("50_relief.py", [
 ("R_COIN = 1.0\n", "R_COIN = 1.2\n"),
 ("(33.6, -1.38, None, .87), (35.0, -1.50, None, .91), (36.4, -1.45, None, 1.10), (37.1, -1.12, None, 1.14)", "(33.4, -1.38, .04, .87), (35.0, -1.55, -.03, .91), (36.4, -1.50, .11, 1.10), (37.1, -1.14, None, 1.14)"),
 ("(40.6, -.51, None, 1.18), (42.0, -.50, None, 1.18), (43.4, -.42, None, 1.19), (44.8, -.28, None, 1.19), (47.6, -.25, None, 1.17), (49.0, -.23, None, 1.14), (50.4, -.22, None, 1.10)", "(40.6, -.55, .51, 1.18), (42.0, -.55, .50, 1.18), (43.4, -.48, .53, 1.19), (44.8, -.34, .58, 1.19), (47.6, -.30, .59, 1.17), (49.0, -.27, .59, 1.14), (50.4, -.24, .58, 1.10)")])
rempl("60_champs.py", [
 ("# fente entre le bord de la poignee et l'embrasure : (q, v), entre 1,66 et 1,82 in sous la peau [M] t980_pilote_z", "# fente entre le bord de la poignee et l'embrasure : (q, v) ; taillee entre 1,62 et 1,95 in sous la peau, puis doublee et bordee par bords_embrasure() [M] t980_pilote_z"),
 ("np.abs(d + 1.745) - .08)", "np.abs(d + 1.785) - .165)")])
t = open("blocs/70_details.py", encoding="utf8").read()
def r(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:100]); t = t.replace(a, b)
i = t.index("    s = np.unique(np.round(np.r_[np.arange(0, 3.1, .62)"); j = t.index("    p = moulure_v(C_, PR, \"garniture_claire\", True, W=W_); A = FENTE_AIR;")
t = t[:i] + '''    s = np.unique(np.round(np.r_[np.arange(0, 3.1, .62), np.linspace(3.1, 20.8, 6), np.linspace(25.9, 34.0, 4), np.arange(34.0, 38.6, .8), np.arange(38.6, 46.0, 1.2), np.linspace(46.4, 62.5, 6), np.arange(62.5, TV0 - .2, .62)], 3)); s = s[np.r_[True, np.diff(s) > .2]]; W0 = T._dehors(CV0); C_, W_ = (np.stack([np.interp(s, LV0, np.r_[A[:, k], A[:1, k]]) for k in (0, 1)], 1) for A in (CV0, W0)); W_ /= np.linalg.norm(W_, axis=1, keepdims=True); wi, pv, _ = paroi_v(s); n = len(s); G = []
    for d, c in ((-1.68, -.03), (-1.64, .009), (-1.47, .011), (-1.395, .0), (-1.36, -.05), (-1.36, -.14), (-1.62, -.14)):          # un tour par point de la section : le long des normales de la glace, puis en eventail dans le conge du coin arriere bas
        h = -2.6 - d; q = C_ + (wi + pv * h - c * np.sqrt(1 + pv * pv))[:, None] * W_; (c0, n0, m0, v0, _), (c1, n1, m1, v1, _) = COIN; o = np.linalg.solve(np.array([n0, n1]), [c0 @ n0 + m0 + v0 * h - R_COIN * math.hypot(1, v0), c1 @ n1 + m1 + v1 * h - R_COIN * math.hypot(1, v1)]); f0, f1 = (math.atan2(v[1], v[0]) for v in (n0, n1)); df = (f1 - f0 + math.pi) % (2 * math.pi) - math.pi; e = f0 + df * np.linspace(0, 1, 8); u = np.stack([np.cos(e), np.sin(e)], 1); a, b = np.zeros(8), np.full(8, 4.0)
        for _ in range(26): t = (a + b) / 2; k = coin_v(o + t[:, None] * u, np.full(8, h)) > c; a, b = np.where(k, t, a), np.where(k, b, t)
        i = int((s > 23).argmax()); G.append(K.point(np.r_[q[:i], o + a[:, None] * u, q[i:]], d))
''' + t[j:]
r('    p = moulure_v(C_, PR, "garniture_claire", True, W=W_); A = FENTE_AIR;', '    p = coque(np.stack(G, 1), "garniture_claire", True); A = FENTE_AIR;')
i = t.index("    p = p + coque(np.array([[pt_qvd(q, v, d) for v, d in ((-.775, -1.670)"); j = t.index("    return dict(p=X.lisse(p, 55), nom=\"PP_BORDS_EMBRASURE\"")
t = t[:i] + '''
    def bord_v(q, d):
        """bord de la garniture en travers du montant oblique, a l'abscisse q et a la profondeur d"""
        v = np.arange(-1.3, .31, .03); g = f_haut(np.array([pt_qvd(q, x, d) for x in v])); i = max(int((g <= 0).argmax()), 1); return float(v[i - 1] + .03 * g[i - 1] / (g[i - 1] - g[i]))
    D_, L_ = [], []                                                                      # fente de la poignee de maintien : doublure noire en U, puis bord net de la levre [M] t980_pilote_z : trait noir et filet clair
    for q in np.linspace(-.17, 3.22, 5): a, b = bord_v(q, -1.58), bord_v(q, -2.02); D_.append([pt_qvd(q, v, d) for v, d in ((a + .02, -1.635), (-.065, -1.635), (-.065, -1.915), (b + .03, -1.915), (b + .03, -1.895), (-.085, -1.895), (-.085, -1.655), (a + .02, -1.655))]); L_.append([pt_qvd(q, b + v, d) for v, d in ((.14, -1.885), (.004, -1.885), (-.014, -1.905), (-.014, -1.97), (.03, -2.05), (.14, -2.05))])
    p = p + coque(np.array(D_), "noir_mat") + coque(np.array(L_), "garniture_claire")
''' + t[j:]
compile(t, "70", "exec"); open("blocs/70_details.py", "w", encoding="utf8", newline="\n").write(t)
rempl("40_poignee.py", [
 ("q = revolution([(zb - .10, .60), (zb - .10, 1.035), (zb + .010, 1.03), (zb + .05, .975), (zb + .12, .90), (zb + .175, .83), (zb + .19, .765), (zb + .175, .71), (zb + .13, .655), (zb + .075, .605)], 28,", "q = revolution([(zb - .10, .60), (zb - .10, 1.075), (zb + .012, 1.075), (zb + .150, .8525), (zb + .168, .70), (zb + .150, .665), (zb + .11, .635), (zb + .07, .605)], 28,")])
rempl("70_details.py", [("MV.BOUTON[1] + .985 - h / 2", "MV.BOUTON[1] + 1.015 - h / 2")])
# ---- dessins
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/dessins_fus_porte_pilote.py"; t = open(f, encoding="utf8").read()
r("pp_hold_pointe=(.50, .27))", "pp_hold_pointe=(.622, .325))")
i = t.index("# arcs de l'interieur"); j = t.index("def cadre_arc"); t = t[:i] + '''# arcs de l'interieur, dans le plan (a, y), angles en degres : 0 vers le nez, 90 vers le haut ; c centre, r rayons, parts morceaux, limite rouge et blanc, fleche : angle de sa base. Formes de la planche 088 (placard 23), echelle et places relevees sur n330kt_ml_pil et t980_pilote_z
ARC_PULL = dict(nom="pp_pull_turn", c=(-127.82, 7.03), r=(1.60, 2.19), parts=((107.5, 127.4), (90.0, 107.5), (72.5, 90.0), (54.0, 72.5), (36.0, 54.0), (17.5, 36.0)), limite=72.5, fleche=107.5, pointe=(1.53, 2.295, 1.895, .68), blanc="PULL", rouge="& TURN", a_blanc=(105.9, 75.5), a_rouge=(70.6, 23.8), haut=.295)
ARC_HOLD = dict(nom="pp_hold_to_unlock", c=(-124.80, 6.10), r=(1.10, 1.66), parts=((110.5, 172.5), (50.0, 110.5), (-7.5, 50.0)), limite=110.5, fleche=None, blanc="HOLD", rouge="TO UNLOCK", a_blanc=(165.3, 113.0), a_rouge=(103.2, 1.4), haut=.30)


''' + t[j:]
i = t.index("    a0, a1 = A[\"parts\"][i]; h ="); j = t.index("def dessine(dossier)")
t = t[:i] + '''    a0, a1 = A["parts"][i]; h = (a1 - a0) / 2 * RAD; r0, r1 = A["pointe"][:2] if A["fleche"] and a0 >= A["fleche"] else A["r"]; return (a0 + a1) / 2, r1 * math.sin(h) + m, r0 * math.cos(h) - m, r1 + m


''' + t[j:]
r("def cadre_arc(A, i, m=.03)", "def cadre_arc(A, i, m=.015)")
i = t.index("            if A[\"fleche\"]:"); j = t.index("            t.en_arc(A[\"blanc\"]")
t = t[:i] + '''            if A["fleche"]:          # pointe droite, plus large que la bande des deux cotes
                b = A["fleche"] * 1.0; u = pt(1.0, b); v = (u[0] - c[0], u[1] - c[1]); w = (-v[1], v[0]); x0, x1, xm, lp = A["pointe"]; t.poly([(c[0] + v[0] * x + w[0] * y, c[1] + v[1] * x + w[1] * y) for x, y in ((x0, -.004), (x1, -.004), (xm, lp))], rouge)
            else: t.poly(sec(1.03, r0 + .01, 71.6, 108.4), rouge)          # base du triangle rouge, dont le reste est sur la cuvette du bouton
''' + t[j:]
r("t.poly([(-l / 2 + .012, h / 2 - .012), (l / 2 - .012, h / 2 - .012), (0, -h / 2 + .012)], rouge)", "t.poly([(-l / 2, h / 2), (l / 2, h / 2), (0, -h / 2 + .014)], rouge)")
compile(t, f, "exec"); open(f, "w", encoding="utf8", newline="\n").write(t); print("ok")

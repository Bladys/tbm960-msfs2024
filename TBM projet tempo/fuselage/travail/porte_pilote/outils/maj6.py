import re
from rempl import rempl
t = open("blocs/50_relief.py", encoding="utf8").read()
i = t.index("# bord interieur de la garniture autour de la glace"); j = t.index("def flou(g, k):")
t = t[:i] + '''# paroi de l'embrasure de la glace : (abscisse sur le contour de la glace, ecart w de la levre a 1,38 in sous la peau, ecart w de la crete a 3,30 in) ; elle habille l'encadrement interieur de la glace et le recouvre partout de quelques centiemes [M] aretes croisees entre t980_pilote_z et n330kt_ml_pil
LEVRE = [(0.0, -.74, .49), (.7, -.60, .85), (1.4, -.50, 1.12), (2.1, -.38, 1.12), (2.8, -.31, 1.12), (18.2, -.30, 1.12), (19.6, -.34, 1.12), (21.0, -.35, 1.12), (22.4, -.52, 1.12), (23.1, -.92, 1.10), (23.8, -1.30, 1.06), (25.2, -1.38, .90), (26.6, -1.38, .87), (33.6, -1.38, .87), (35.0, -1.50, .91), (36.4, -1.45, 1.10), (37.1, -1.12, 1.14), (37.8, -.82, 1.18), (39.2, -.67, 1.18), (40.6, -.51, 1.18), (42.0, -.50, 1.18), (43.4, -.42, 1.19), (44.8, -.28, 1.19), (47.6, -.25, 1.17), (49.0, -.23, 1.14), (50.4, -.22, 1.10), (51.8, -.22, 1.04),
         (53.2, -.21, .96), (54.6, -.21, .87), (56.0, -.21, .77), (57.4, -.22, .70), (58.8, -.22, .63), (60.2, -.22, .57), (61.6, -.23, .53), (63.0, -.26, .49), (63.7, -.30, .46), (64.4, -.42, .44), (65.1, -.70, .42), (65.8, -.95, .40), (66.5, -1.05, .40), (67.2, -1.02, .40), (67.8, -.90, .43)]
CV0 = T.serre(V0, .15, .15); LV0 = T.longueur(CV0); TV0 = float(LV0[-1])


def paroi_v(s):
    """paroi de l'embrasure a l'abscisse s du contour de la glace : ecart w a 2,6 in sous la peau, evasement par pouce de profondeur"""
    t = np.array(LEVRE); l, c = (np.interp(s, t[:, 0], t[:, k], period=TV0) for k in (1, 2)); p = (c - l) / 1.92; return l + 1.22 * p, p


''' + t[j:]
def r(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:90]); t = t.replace(a, b)
r('"D", "db", "wi", "li", "te"); NC = 15', '"D", "db", "wi", "li"); NC = 14')
r('PENTE_F, PUITS, PUITS_AV, HABIT_PUITS, TRANS, D_BRIDE)] + [K.point(C0).ravel(), V0.ravel(), [PROF, 17]])', 'PENTE_F, LEVRE, TRANS, D_BRIDE)] + [K.point(C0).ravel(), V0.ravel(), [PROF, 18]])')
r('''        g = np.gradient(w.reshape(f)); an = np.degrees(np.arctan2(g[0], g[1])).ravel(); L = [e, w]''', '''        L = [e, w]''')
r('''pt = np.array(PUITS, float); y = Xp[..., 1].ravel()
        av = np.interp(an, [-92.0, -72.0, 62.0, 84.0], [0.0, 1.0, 1.0, 0.0]); pa = np.array(PUITS_AV); wi, pw = (flou(((1 - av) * np.interp(an, pt[:, 0], pt[:, k]) + av * np.interp(y, pa[:, 0], pa[:, k])).reshape(f), 2).ravel() for k in (1, 2)); L += [pw]''',
  '''j = np.concatenate([((g[:, None] - CV0) ** 2).sum(2).argmin(1) for g in np.array_split(G, 40)]); wi, pw = (flou(v.reshape(f), 2).ravel() for v in paroi_v(LV0[j])); L += [pw]''')
r('np.interp(s, [60.3, 62.3, 71.0, 74.5], [0.0, 1.0, 1.0, 0.0]), flou(np.interp(an, *np.array(HABIT_PUITS).T).reshape(f), 2).ravel()], 1)', 'np.interp(s, [60.3, 62.3, 71.0, 74.5], [0.0, 1.0, 1.0, 0.0])], 1)')
compile(t, "50", "exec"); open("blocs/50_relief.py", "w", encoding="utf8", newline="\n").write(t)
rempl("60_champs.py", [("1.22 - w), -q - r[14]), .03)                    # bord franc sur la collerette de l'embrasure ; en bas, devant et sur le montant oblique, une peau de .2 in habille l'embrasure", "1.22 - w), -q - .20), .03)                    # bord franc sur la collerette de l'encadrement ; au-dela, une peau de .2 in l'habille jusqu'a la glace")])
rempl("70_details.py", [("hd = -1.50 - .13 * lisse_(a, -121.6, -119.9)", "h_ = lisse_(a, -121.8, -119.9); hd = -1.50 - .22 * h_"), ("np.array([hd, -2.90])", "np.array([hd, -2.90 - .05 * h_])")])
print("ok")

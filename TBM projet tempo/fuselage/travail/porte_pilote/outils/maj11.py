from rempl import rempl
t = open("blocs/50_relief.py", encoding="utf8").read()
i = t.index("# paroi de l'embrasure de la glace"); j = t.index("CV0 = T.serre(V0")
t = t[:i] + '''# paroi de l'embrasure de la glace : (abscisse sur le contour de la glace, ecart w de la levre a 1,38 in sous la peau, de la paroi a 2,60 in, de la crete a 3,30 in) ; elle habille l'encadrement interieur de la glace et le recouvre partout.
# En bas, l'appui est presque plat, puis un chanfrein ou se plie le placard des limites [M] trois lignes croisees entre t980_pilote_z, n330kt_ml_pil et hls_vyb, a 2 px pres
LEVRE = [(0.0, -.74, None, .49), (.7, -.60, None, .45), (1.4, -.50, None, .42), (2.1, -.38, .05, .39), (2.8, -.31, .04, .37), (6.0, -.30, .04, .38), (10.5, -.30, .03, .37), (18.2, -.30, .00, .35), (19.6, -.34, .00, .35), (21.0, -.35, .00, .36), (22.4, -.52, None, .42), (23.1, -.92, None, .60), (23.8, -1.30, None, .78), (25.2, -1.38, None, .86), (26.6, -1.38, None, .87), (33.6, -1.38, None, .87), (35.0, -1.50, None, .91), (36.4, -1.45, None, 1.10), (37.1, -1.12, None, 1.14), (37.8, -.82, None, 1.18),
         (39.2, -.67, None, 1.18), (40.6, -.51, None, 1.18), (42.0, -.50, None, 1.18), (43.4, -.42, None, 1.19), (44.8, -.28, None, 1.19), (47.6, -.25, None, 1.17), (49.0, -.23, None, 1.14), (50.4, -.22, None, 1.10), (51.8, -.22, None, 1.04), (53.2, -.21, None, .96), (54.6, -.21, None, .87), (56.0, -.21, None, .77), (57.4, -.22, None, .70), (58.8, -.22, None, .63), (60.2, -.22, None, .57), (61.6, -.23, None, .53), (63.0, -.26, None, .49), (63.7, -.30, None, .46), (64.4, -.42, None, .44), (65.1, -.70, None, .42), (65.8, -.95, None, .40), (66.5, -1.05, None, .40), (67.2, -1.02, None, .40), (67.8, -.90, None, .43)]
LEVRE = [(s, l, l + (c - l) * 1.22 / 1.92 if m is None else m, c) for s, l, m, c in LEVRE]
''' + t[j:]
i = t.index("def paroi_v(s):"); j = t.index("def flou(g, k):")
t = t[:i] + '''def paroi_v(s):
    """paroi de l'embrasure a l'abscisse s du contour de la glace : ecart w a 2,6 in sous la peau, evasement par pouce de profondeur vers la peau, puis vers la cabine"""
    t = np.array(LEVRE); l, m, c = (np.interp(s, t[:, 0], t[:, k], period=TV0) for k in (1, 2, 3)); return m, (m - l) / 1.22, (c - m) / .70


''' + t[j:]
def r(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:90]); t = t.replace(a, b)
r('"D", "db", "wi", "li"); NC = 14', '"D", "db", "wi", "li", "pv"); NC = 15'); r("[PROF, 18]])", "[PROF, 19]])")
r("wi, pw = (flou(v.reshape(f), 2).ravel() for v in paroi_v(LV0[j])); L += [pw]", "wi, pv, pw = (flou(v.reshape(f), 2).ravel() for v in paroi_v(LV0[j])); L += [pw]")
r("np.interp(s, [60.3, 62.3, 71.0, 74.5], [0.0, 1.0, 1.0, 0.0])], 1)", "np.interp(s, [60.3, 62.3, 71.0, 74.5], [0.0, 1.0, 1.0, 0.0]), pv], 1)")
r("(-126.0, 10.7, -3.1), (-121.7, 9.8, -3.5), ", "(-129.0, 11.45, -3.03), (-127.0, 11.08, -3.13), (-125.0, 10.71, -3.17), (-123.0, 10.34, -3.18), (-121.0, 9.98, -3.20), ")
compile(t, "50", "exec"); open("blocs/50_relief.py", "w", encoding="utf8", newline="\n").write(t)
rempl("60_champs.py", [
 ("    return (r[12] + r[9] * (-2.6 - r[2]) - r[4]) / np.sqrt(1 + r[9] ** 2)\n", "    h = -2.6 - r[2]; return np.maximum((r[12] + r[14] * h - r[4]) / np.sqrt(1 + r[14] ** 2), (r[12] + r[9] * h - r[4]) / np.sqrt(1 + r[9] ** 2))\n"),
 ("    f = i2(f, q, np.clip((-2.72 - D) * .8, .05, .36)); ", "    a = P[:, 2]; ap = lisse_(a, -142.0, -140.6) * (1 - lisse_(a, -120.4, -119.2)) * (1 - lisse_(np.abs(P[:, 1] - 9.98 - .184 * (-121.0 - a)), .8, 1.3)); f = i2(f, q, np.clip((-2.72 - D) * .8, .05, .36) * (1 - ap) + .11 * ap)          # crete de l'appui plus vive que le reste du tour\n    ")])
t = open("blocs/70_details.py", encoding="utf8").read(); assert t.count("wi, pw = paroi_v(s)") == 1; t = t.replace("wi, pw = paroi_v(s)", "wi, pw, _ = paroi_v(s)")
i = t.index("def placard_limites():"); j = t.index("def details_cadre():")
t = t[:i] + '''PLAC = (-129.70, -120.40, 9.26)                                                      # placard 1 : bouts (a) et longueur [M] trois cameras


def placard_limites():
    """plaque des limites d'emploi : feuille mince a coins ronds, collee sur l'appui sous la glace et pliee sur l'arete du chanfrein, jusqu'a la crete [O] manuel, placard 1 : sous la glace avant gauche [M] t980_pilote_z, n330kt_ml_pil, hls_vyb [P] poignee_porte_pilote, n964bl_46_pilote"""
    A0, A1, _ = PLAC; i = np.nonzero((LV0 > 3.0) & (LV0 < 21.0))[0]; W0 = T._dehors(CV0); a = CV0[i % len(CV0), 1]; o_ = np.argsort(a); ref = lambda x, k: np.interp(x, a[o_], np.asarray(k)[i % len(CV0)][o_]); H0, H1, H2 = DE.PLI; R_ = .20; g = (CV0[i[-1], 0] - CV0[i[0], 0]) / (CV0[i[-1], 1] - CV0[i[0], 1]); lg = (A1 - A0) * math.sqrt(1 + g * g)
    ts = np.r_[0, .05, R_ * .55, R_, np.linspace(R_, lg - R_, 9)[1:-1], lg - R_, lg - R_ * .55, lg - .05, lg]; k = np.minimum(ts, lg - ts); re = np.where(k < R_, R_ - np.sqrt(np.maximum(R_ ** 2 - (R_ - np.minimum(k, R_)) ** 2, 0)), 0.0); S_, B_ = [], []
    for t, c in zip(ts, re):
        a_ = A0 + (A1 - A0) * t / lg; q = np.array([ref(a_, CV0[:, 0]), a_]); w = _n([ref(a_, W0[:, 0]), ref(a_, W0[:, 1])]); s = float(LV0[((CV0 - q) ** 2).sum(1).argmin()]); wi, pv, pw = (float(x) for x in paroi_v(s)); n0, n1 = np.array([-1, -pv]) / math.hypot(1, pv), np.array([-1, -pw]) / math.hypot(1, pw); nm = _n(n0 + n1); nm = nm / (nm @ n0)
        e0, e1 = np.array([-pv, 1]) / math.hypot(1, pv), np.array([pw, -1]) / math.hypot(1, pw); O_ = np.array([wi, -2.6]); L_ = [(O_ + e0 * (H0 - c), n0), (O_, nm), (O_ + e1 * (H1 - c), n1)]; f = lambda p: K.point(np.array([q + p[0] * w]), np.array([p[1]]))[0]
        S_.append([f(p + .004 * n) for p, n in L_] + [f(p + .024 * n) for p, n in L_[::-1]]); B_.append([f(p + .024 * n) for p, n in L_])
    p = coque(np.array(S_), "plaque_alu"); B_ = np.array(B_); x = _n(B_[-4, 1] - B_[3, 1])
    for nom, k0, k1 in (("pp_limites_h", 0, 1), ("pp_limites_b", 1, 2)):
        l, h = DE.TAILLES[nom]; m = (B_[3, k0] + B_[-4, k0] + B_[3, k1] + B_[-4, k1]) / 4; y = B_[6:9, k0].mean(0) - B_[6:9, k1].mean(0); n = _n(np.cross(x, y)); n = n if n[0] < 0 else -n
        DECORS.append(dict(nom=nom, sur="PP_PLACARD", o=tuple(m + .4 * n), n=tuple(n), x=tuple(_n(x - (x @ n) * n)), l=l, h=h, forme="rect", libelle="Placard des limites d'emploi : vitesses, masses, centrage, facteurs de charge", ref="[O] manuel, section 2.9, placard 1"))
    return dict(p=p, nom="PP_PLACARD", os_=PP, atlas="C", densite=1.0, eclate=(-10, 3, 0), ref="[O] manuel, placard 1 [M] t980_pilote_z, n330kt_ml_pil, hls_vyb [P] poignee_porte_pilote", libelle="Plaque des limites d'emploi, sur l'appui sous la glace du pilote")


''' + t[j:]
compile(t, "70", "exec"); open("blocs/70_details.py", "w", encoding="utf8", newline="\n").write(t)
# ---- dessin
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/dessins_fus_porte_pilote.py"; t = open(S, encoding="utf8").read()
def r(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:90]); t = t.replace(a, b)
r("TAILLES = dict(pp_push=(.86, .34), pp_turn_to_open=(.90, 1.84), pp_limites=(9.20, 1.54), pp_hold_pointe=(.50, .27))", "PLI = (1.13, .60, 0)                                                                 # placard 1, plie sur l'arete de l'appui : largeur de chaque cote du pli\nTAILLES = dict(pp_push=(.86, .34), pp_turn_to_open=(.90, 1.84), pp_limites_h=(9.26, PLI[0] - .015), pp_limites_b=(9.26, PLI[1] - .015), pp_hold_pointe=(.50, .27))")
r('l, h = TAILLES["pp_limites"]; t = Toile(l, h)', 'l, h = TAILLES["pp_limites_h"][0], PLI[0] + PLI[1] - .03; t = Toile(l, h)')
r("y = Y_ - .47; d = .1125", "y = Y_ - .47; d = .1255")
r("(x, -Y_ + .13)], .009)", "(x, -Y_ + .13)], .009); c_ = h / 2 - .77          # cotes du dessin au milieu : donnees pour une hauteur de 1,54 in")
t = t.replace("C = [(-.90, -.56), (-.90, -.13), (.62, .16), (.78, .16), (.84, -.56)]", "C = [(-.90, -.56 - c_), (-.90, -.13 + c_ / 2), (.62, .16 + c_), (.78, .16 + c_), (.84, -.56 - c_)]")
t = t.replace('ecrit(-.05, .115, "MTOW", cale="m"); ecrit(-.03, -.485, "MLW 3225 kg / 7110 lb", cale="m"); ecrit(-1.14, .085, "3354 kg / 7394 lb"); ecrit(-.92, -.022, "23.8 %"); ecrit(1.16, .325, "3454 kg / 7615 lb", cale="r"); ecrit(.56, .225, "34.4 %", cale="r"); ecrit(1.17, .165, "34.7 %", cale="r"); ecrit(-.90, -.64, "23.8 %"); ecrit(.84, -.64, "35.3 %", cale="r")',
 'ecrit(-.05, .115 + c_ * .8, "MTOW", cale="m"); ecrit(-.03, -.485 - c_, "MLW 3225 kg / 7110 lb", cale="m"); ecrit(-1.14, .085 + c_ / 2, "3354 kg / 7394 lb"); ecrit(-.92, -.022 + c_ / 2, "23.8 %"); ecrit(1.16, .325 + c_, "3454 kg / 7615 lb", cale="r"); ecrit(.56, .225 + c_, "34.4 %", cale="r"); ecrit(1.17, .165 + c_, "34.7 %", cale="r"); ecrit(-.90, -.64 - c_, "23.8 %"); ecrit(.84, -.64 - c_, "35.3 %", cale="r")')
r('t.garde("pp_limites")', '\n    for n, y0 in (("pp_limites_h", 0.0), ("pp_limites_b", TAILLES["pp_limites_h"][1])):          # une image de chaque cote du pli\n        l, h = TAILLES[n]; u = Toile(l, h); u.im.paste(t.im, (0, -round(y0 * q))); u.garde(n)')
compile(t, "dessins", "exec"); open(S, "w", encoding="utf8", newline="\n").write(t); print("ok")

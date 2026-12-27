"""maj24, premiere partie : releve de la crete et nouvelle paroi d'embrasure (blocs 50 et 60)"""
import re, io
B = "blocs/50_relief.py"; t = open(B, encoding="utf-8").read()
def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
# ---- crete : profondeur de la face et avancee du chant, calees a la fois sur t980, ho et dh
rem("(56.6, -2.0, -3.42), (59.3, -1.5, -3.5),", "(56.6, -2.0, -3.42), (59.0, -1.6, -3.34),")
i0 = t.index("          (60.8, -.9, -3.55)"); i1 = t.index("(106.2, -1.54, -5.01)"); t = t[:i0] + "          (60.3, -1.1, -3.10), (61.2, -.1, -3.06), (62.2, 1.1, -3.28), (63.2, 1.35, -3.41), (64.5, 1.45, -3.43), (66.0, 1.5, -3.40), (67.6, 1.5, -3.42), (69.0, 1.40, -3.50), (70.2, 1.0, -3.56), (71.2, .65, -3.56), (72.6, .30, -3.46), (75.0, -.10, -3.44), (77.5, -.20, -3.43), (80.0, -.26, -3.36), (85.0, -.40, -3.27), (90.0, -.56, -3.24), (93.0, -.68, -3.02), (94.5, -.90, -2.97), (96.5, -1.20, -3.02), (98.8, -1.36, -3.20), (100.0, -1.28, -3.45), (101.4, -1.24, -3.72), (102.4, -1.18, -4.00), (103.2, -1.14, -4.25), (104.4, -1.10, -4.50),\n          " + t[i1:]
rem("# Face vue de la garniture. Le chant suit a peu pres la direction ou part la porte quand elle s'ouvre : horizontal en haut et en bas, penche vers l'avant en haut de l'arriere [M] cretes relevees sur t980_pilote_z et n330kt_ml_pil", "# Face vue de la garniture. Le chant suit a peu pres la direction ou part la porte quand elle s'ouvre : horizontal en haut et en bas, penche vers l'avant en haut de l'arriere [M] cretes calees a la fois sur t980_pilote_z, hahf_pilote et n960dh_pilote (haut, pan oblique, coin avant), et sur n330kt_ml_pil (avant et bas)")
rem("(-138.0, 26.4, -3.45), (-129.0, 21.9, -3.45), (-121.2, 16.33, -3.27), (-119.4, 14.6, -3.32)", "(-138.0, 26.4, -3.30), (-129.0, 21.9, -3.33), (-121.2, 16.33, -3.10), (-119.4, 14.6, -3.12)")
i0 = t.index("(60.3, .11), (61.0, -.13)"); i1 = t.index("(102.4, -.115), (103.8, -.055)"); t = t[:i0] + "(60.2, .0), (60.8, -.22), (61.4, -.54), (61.9, -.86), (62.5, -1.04), (63.2, -1.11), (64.2, -1.10), (66.0, -1.15), (68.2, -1.21), (69.4, -1.20), (70.0, -1.13), (70.7, -.98), (71.7, -.73), (72.4, -.63), (73.0, -.53), (74.9, -.32), (76.0, -.25), (78.0, -.20), (80.0, -.17), (85.0, -.11), (91.0, -.06), (94.5, .03), (96.0, .06), (98.8, .08), (100.0, .0), " + t[i1:].replace("(102.4, -.115)", "(102.4, -.09)", 1)
# ---- paroi de l'embrasure : cinq pans et cinq conges
i0 = t.index("# paroi de l'embrasure de la glace : (abscisse"); i1 = t.index("def flou(g, k):")
t = t[:i0] + '''# paroi de l'embrasure de la glace : un pan le long de chaque cote de la glace, raccordes par cinq conges ; elle habille l'encadrement interieur de la glace et le recouvre partout.
# Un pan : retrait de la levre (vers la glace), puis (abscisse sur le contour de la glace, ecart w a 2,60 in sous la peau, ecart w a 3,30 in). En bas, l'appui est presque plat, puis un chanfrein ou se plie le placard des limites
# [M] arete de la paroi et de la face relevee sur t980_pilote_z et hahf_pilote, qui s'accordent a .2 in pres ; appui et chanfrein croises entre t980_pilote_z, n330kt_ml_pil et hls_vyb
CV0 = T.serre(V0, .15, .15); LV0 = T.longueur(CV0); TV0 = float(LV0[-1])
PANS = [(-.305, [(2.8, .04, .37), (6.0, .04, .38), (10.5, .03, .37), (18.2, .00, .35), (21.0, .00, .35)]), (-1.53, [(26.6, .045, .87), (32.0, .045, .87)]), (-.375, [(38.0, .51, 1.50), (40.4, .51, 1.60)]),
        (-.415, [(46.0, .585, 2.12), (47.0, .59, 2.05), (48.0, .59, 1.93), (49.0, .59, 1.79), (50.4, .58, 1.58), (51.8, .57, 1.38), (53.2, .533, 1.20), (54.6, .476, 1.02), (56.0, .412, .84), (57.4, .364, .74), (58.8, .32, .65), (60.2, .282, .58), (61.6, .253, .53), (62.8, .22, .48)]), (-1.10, [(66.6, -.12, .41), (67.2, -.12, .41)])]
RAYONS = [(1.475, 1.74, 2.15), (1.975, .60, .60), (3.175, 2.0, 2.8), (4.575, 5.3, 1.3), (1.575, 1.8, 2.1)]          # conges aux sommets : a la levre, a 2,60 in, a 3,30 in
LEVRE = [(0.0, -.97), (1.0, -.93), (2.0, -.84), (3.0, -.75), (21.0, -.75), (22.0, -.86), (22.8, -1.15), (23.5, -1.22), (36.0, -1.22), (37.2, -1.20), (38.0, -1.13), (39.0, -.90), (40.0, -.77), (41.0, -.75), (62.6, -.75), (63.3, -.88), (64.0, -1.15), (64.7, -1.24), (65.5, -1.25), (66.8, -1.20), (67.6, -1.06), (TV0, -.97)]          # profondeur du bord libre de la garniture, devant la levre de l'encadrement
FAC = .16                                                                            # petite facette droite au bord libre
S5 = K.flanc(np.array(F._PAN["vitre_pilote"][2], float))[[4, 3, 2, 1, 0]]; T5 = np.array([_n(S5[(i + 1) % 5] - S5[i]) for i in range(5)]); N5 = np.stack([T5[:, 1], -T5[:, 0]], 1); N5 *= np.sign(((S5 - S5.mean(0)) * N5).sum(1))[:, None]          # sommets de la glace dans le sens du contour, directions et normales sortantes des cotes
SA5 = np.arctan2(N5[:, 1], N5[:, 0]); DA5 = np.array([(SA5[j] - SA5[j - 1] + PI_) % (2 * PI_) - PI_ for j in range(5)]); MI5 = [np.linalg.inv(np.array([N5[j - 1], N5[j]])) for j in range(5)]


def _cv0(s): return np.stack([np.interp(s, LV0, np.r_[CV0[:, k], CV0[:1, k]]) for k in (0, 1)], -1)


TP = [np.array(sorted([(float((_cv0(s) - S5[i]) @ T5[i]), m, c) for s, m, c in L])) for i, (_, L) in enumerate(PANS)]; LP = np.array([p[0] for p in PANS]); RP = np.array(RAYONS)


def paroi_v(s):
    """paroi de l'embrasure a l'abscisse s du contour de la glace : ecart w a 2,6 in sous la peau, evasement par pouce de profondeur vers la peau, puis vers la cabine"""
    t = np.array([(s_, l, m, c) for l, L in PANS for s_, m, c in L]); l, m, c = (np.interp(s, t[:, 0], t[:, k], period=TV0) for k in (1, 2, 3)); return m, (m - l) / (pch(s, LEVRE) - FAC + 2.6), (c - m) / .70


def tranche5(q, E, EC, R):
    """distance dans le plan (u, a) a un polygone a coins ronds dont chaque cote est decale de E (n, 5), EC (2, n, 5) aux deux bouts, rayons R (n, 5) ; positive du cote de la glace ; et poids des cotes (n, 5)"""
    n = len(q); X_ = np.stack([(q - S5[i]) @ N5[i] for i in range(5)], 1); h = E - X_; i = h.argmin(1); k = np.arange(n); p = h[k, i]; W_ = np.zeros((n, 5)); W_[k, i] = 1
    for j in range(5):
        a, b = EC[1][:, j - 1] - R[:, j], EC[0][:, j] - R[:, j]; u = q - S5[j] - np.stack([a, b], 1) @ MI5[j].T; z = np.nonzero((u @ T5[j - 1] > 0) & (u @ T5[j] < 0))[0]
        if len(z): g = np.clip(((np.arctan2(u[z, 1], u[z, 0]) - SA5[j - 1] + PI_) % (2 * PI_) - PI_) / DA5[j], 0, 1); p[z] = R[z, j] - np.linalg.norm(u[z], axis=1); W_[z] = 0; W_[z, j - 1] = 1 - g; W_[z, j] = g
    return p, W_


def cotes5(d, dl, k):
    """decalages et rayons a la profondeur d : k = 0 facette du bord libre, 1 pan vers la peau, 2 pan vers la cabine ; rend f(t (n, 5)) -> (E, pentes), les bouts, les rayons"""
    h = -2.6 - d; d0 = dl - FAC; g = np.clip((d0 - d) / (d0 + 2.6), 0, 1.6)[:, None]

    def e(i, t):
        m, c = np.interp(t, TP[i][:, 0], TP[i][:, 1]), np.interp(t, TP[i][:, 0], TP[i][:, 2])
        return (np.full(len(d), LP[i]), 0 * d) if k == 0 else (m + (m - LP[i]) / (d0 + 2.6) * h, (m - LP[i]) / (d0 + 2.6)) if k == 1 else (m + (c - m) / .70 * h, (c - m) / .70)
    R = np.broadcast_to(RP[:, 0], (len(d), 5)) if k == 0 else RP[:, 0] + (RP[:, 1] - RP[:, 0]) * g if k == 1 else np.maximum(RP[:, 1] + (RP[:, 2] - RP[:, 1]) * np.clip(h / .70, -.6, 1.5)[:, None], .25); return e, R


R_CRETE = .80                                                                        # arrondi entre les deux pans


def paroi5(q, d, dl):
    """distance signee a la paroi, positive du cote de la glace : points (u, a) et profondeurs d"""
    n = len(d); t = np.stack([(q - S5[i]) @ T5[i] for i in range(5)], 1); P_, S_ = [], []
    for k in range(3):
        e, R = cotes5(d, dl, k); A = [e(i, t[:, i]) for i in range(5)]; E, G = np.stack([a[0] for a in A], 1), np.stack([a[1] for a in A], 1); EC = [np.stack([e(i, np.full(n, v))[0] for i, v in enumerate(w)], 1) for w in (np.full(5, -99.0), np.full(5, 99.0))]; p, W_ = tranche5(q, E, EC, R); s = (W_ * G).sum(1); P_.append(p / np.sqrt(1 + s * s)); S_.append(s)
    a, b = P_[1] + R_CRETE, P_[2] + R_CRETE; co = (1 + S_[1] * S_[2]) / np.sqrt((1 + S_[1] ** 2) * (1 + S_[2] ** 2)); si = np.maximum(1 - co * co, 1e-6); ar = np.where((a > b * co) & (b > a * co) & (si > 1e-3), np.sqrt(np.maximum(a * a + b * b - 2 * a * b * co, 0) / si) - R_CRETE, np.maximum(P_[1], P_[2])); return np.maximum(P_[0], ar)


''' + t[i1:]
rem('CH = ("u", "a", "d", "e", "w", "ec", "ef", "pc", "pf", "pw", "D", "db", "wi", "li", "pv"); NC = 15', 'CH = ("u", "a", "d", "e", "w", "ec", "ef", "pc", "pf", "pw", "D", "db", "dl", "li"); NC = 14')
rem("PENTE_C, PENTE_F, LEVRE, PLI_AR, TRANS, D_BRIDE)]", "PENTE_C, PENTE_F, LEVRE, PLI_AR, TRANS, D_BRIDE, [v for p in PANS for v in p[1]])]")
rem("wi, pv, pw = (flou(v.reshape(f), 2).ravel() for v in paroi_v(LV0[j])); L += [pw]", "dl, pw = (flou(v.reshape(f), 2).ravel() for v in (pch(LV0[j], LEVRE), paroi_v(LV0[j])[2])); L += [pw]")
rem("d_bride(s) - .02, wi, np.interp(s, [60.3, 62.3, 71.0, 74.5], [0.0, 1.0, 1.0, 0.0]), pv], 1)", "d_bride(s) - .02, dl, np.interp(s, [60.3, 62.3, 71.0, 74.5], [0.0, 1.0, 1.0, 0.0])], 1)")
open(B, "w", encoding="utf-8", newline="\n").write(t); print("50 ecrit", len(t))

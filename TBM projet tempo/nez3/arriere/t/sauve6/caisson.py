CONTOUR_CAISSON = ((11.6, -9.7), (22.75, -9.7), (22.65, 1.62), (17.0, 2.0), (11.6, 1.75))
S_RELIEF = (59.15, 59.35, 60.0, 60.55, 61.1, 61.55, 61.95, 62.4, 63.2, 64.2, 65.2, 66.0, 66.7, 67.3)                     # [V] bombe du flanc : pente des rangs du gaufrage sur les vues 877, 854, 874 et 846, integree
B_RELIEF = (0, .035, .185, .30, .39, .44, .465, .455, .39, .30, .20, .115, .05, 0)


def _talus_caisson(s):
    """[V] Hauteurs des deux talus du bombe (vues 877, 854, 906) : bas, debut et fin du plat, haut. La tache claire du haut est ce talus, tourne vers le ciel."""
    return -4.80, np.interp(s, (59.15, 60.5, 61.5, 62.1, 62.8, 64.0, 65.0, 66.3, 67.3), (-4.60, -4.42, -4.25, -4.17, -4.20, -4.33, -4.45, -4.66, -4.70)), np.interp(s, (59.15, 59.5, 60.5, 61.45, 62.2, 63.0, 63.6, 64.2, 65.0, 65.5, 66.5, 67.3), (.38, .22, .08, -.04, -.13, -.03, .05, .18, .42, .51, .57, .58)), .67


def _relief_caisson(y, s):
    """Flanc bombe : plat devant, pli franc a s = 59,15, montee jusqu'a .465 in a s = 61,95, puis retour lent a zero vers s = 67."""
    b0, b1, h0, h1 = _talus_caisson(s); return np.interp(s, S_RELIEF, B_RELIEF) * np.clip((h1 - y) / (h1 - h0), 0, 1) * np.clip((y - b0) / (b1 - b0), 0, 1)


def _enveloppe_caisson():
    """Feuille d'inox gaufree qui habille le caisson, repliee par-dessus les aretes (rayon .2) : pas de baguette ni d'agrafe.
    UV en pouces : u suivant l'axe de l'avion, v le long du contour (v = y sur le flanc) ; les rangs passent sans coupure du flanc au dessus et a la face avant."""
    c = adouci(CONTOUR_CAISSON, [.8, .8, .20, 6.0, .8], 22.5); n = len(c); i0 = next(i for i in range(n) if c[i][0] > 22.5 and c[(i + 1) % n][0] > 22.5 and c[(i + 1) % n][1] - c[i][1] > 4); c = c[i0:] + c[:i0]; a, b = np.array(c[0]), np.array(c[1])
    # contour : flanc de bas en haut (hauteurs qui suivent les plis du bombe), pli du dessus, dessus, face cachee, dessous
    fixes = [a[1], -8.0, -6.7, -5.7]; haut = [.86, 1.02, 1.16, 1.28]; nf = len(fixes) + 1 + 7 + 1 + len(haut); R = []
    for i in range(1, n):
        p, q = np.array(c[i]), np.array(c[(i + 1) % n]); L = float(np.linalg.norm(q - p)); vu = q[1] > 1 and q[0] > 13; k = max(1, math.ceil(L / (.95 if vu else 4.0))); T = [t / k for t in range(k)]
        if i == 5 or (vu and L > 2 and p[0] > 21.5): T = [0, .10, .22] + [t for t in T if t > .3]                               # points serres pres du pli
        R += [p + (q - p) * t for t in T]
    R = np.array(R); arc = b[1] + np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]; fin = arc[-1] + float(np.linalg.norm(a - R[-1])); m = nf + len(R)
    ST = [(55.5, .20), (55.53, .11), (55.61, .03), (55.72, 0)] + [(s, 0) for s in (56.1, 56.5, 56.9, 57.3, 57.7, 58.1, 58.5, 58.85, 59.15, 59.35, 59.7, 60.1, 60.55, 61.0, 61.5, 61.95, 62.4, 62.8, 63.2, 63.7, 64.2, 64.7, 65.2, 65.6, 66.0, 66.35, 66.7, 67.3, 67.9, 68.5, 69.2, 70.0, 70.7)]
    V_, W_ = [], []
    for s, e in ST:
        b0, b1, h0, h1 = _talus_caisson(s); ys = np.array(fixes + [b0] + [b1 + (h0 - b1) * t / 6 for t in range(7)] + [h1] + haut); C = np.vstack([np.c_[a[0] + (b[0] - a[0]) * (ys - a[1]) / (b[1] - a[1]), ys], R]); v = np.r_[ys, arc]
        d = np.roll(C, -1, 0) - np.roll(C, 1, 0); N = np.c_[d[:, 1], -d[:, 0]] / np.linalg.norm(d, axis=1)[:, None]; k = min(1.0, max(0.0, (s - 55.5) / .6)); pres = np.clip(1 - np.abs(v - 1.30) / .55, 0, 1) * (.45 + .55 * k)      # froissement de la feuille : fort pres du pli du dessus, faible ailleurs
        g = pres * (.030 * _froisse(s / .52, v / .24, 2) + .022 * _froisse(s / .31 + 7, v / .17, 4)) + k * .016 * _froisse(s / 1.9, v / 1.7) * (1 - pres); q = C - N * e + N * g[:, None]; q[:nf, 0] += _relief_caisson(ys, s)
        V_ += [ps(x, y, s) for x, y in q]; W_ += [(s, t) for t in v]
    V_ = np.array(V_); W_ = np.array(W_); kv = 2.08 / (12 * .168)                                                            # une repetition de l'image fait 12 rangs ; pas des rangs mesure .168 in [V]
    F, UV = [], []
    for i in range(len(ST) - 1):
        for j in range(m):
            f = (i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j); w = W_[list(f)].copy()
            if j == m - 1: w[1:3, 1] = fin
            F.append(f); UV.append([(float(x), float(y) * kv) for x, y in w])
    p = Piece().ajoute(V_, F, UV, "gaufre"); q = V_[:m]; p = p + Piece().ajoute(q, [tuple(range(m))[::-1]], [[(float(x) - 22.72 + 55.45, float(y) * kv) for x, y, _ in q[::-1]]], "gaufre")
    if np.cross(V_[1] - V_[0], V_[m + 1] - V_[1])[0] < 0:                                                                     # normales vers l'exterieur
        p.f = [t[::-1] for t in p.f]; p.uv = [t[::-1] for t in p.uv]
    # bord releve de la feuille devant les deux gaines rouges : pli incline, puis bande droite coupee net a s = 66.55 [V]
    H, K_ = [], [(22.665, 1.18, 1.18), (22.62, 1.40, 1.42), (22.50, 1.60, 1.66), (22.475, 0, 2.08), (22.44, 0, 2.11), (22.44, 1.55, 2.6)]
    for s in (66.53, 66.60, 66.72, 66.95, 67.25, 67.6, 67.95, 68.35, 68.75, 69.2, 69.7, 70.2, 70.7):
        k = min(1.0, (s - 66.53) / .19) ** .6; h = 1.70 + .40 * k + .018 * float(_froisse(s / .8, .5, 6)); e = .022 * _froisse(s / .45, np.arange(6) * .8, 7)
        H += [(ps(x + t * .8, y or h, s), (s, w)) for (x, y, w), t in zip(K_, e)]
    n = len(K_); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(12) for j in range(n)] + [tuple(range(n))[::-1]]; P_ = np.array([t[0] for t in H])
    return p + Piece().ajoute(P_, F, [[(H[t][1][0], H[t][1][1] * kv) for t in f] for f in F], "gaufre")


def caisson():
    """Caisson habille d'une feuille d'inox gaufree, bas arriere gauche de la baie : l'enveloppe, puis ses ferrures."""
    p = Piece()
    # mise a l'air du flanc [V] : bride de 1.72 legerement bombee, deux bourrelets, tube de 1.10 a levre fine, saillie .85 ; deux gouttes de brasure
    M = repere(V(22.68, -.35, 58.52), (1, 0, 0), (0, 0, -1)); p = p + revolution([(-.10, .855), (.020, .860), (.040, .850), (.062, .78), (.085, .66), (.092, .625), (.112, .634), (.130, .625), (.137, .600), (.146, .600), (.156, .618), (.174, .624), (.190, .612), (.197, .575), (.205, .550), (.800, .550), (.835, .546), (.850, .532), (.840, .516), (.800, .512), (.06, .512)], 32, "inox", seuil=60).T(M) + tige(.02, .10, .52, 24, "interieur_noir", 0).T(M)
    p = p + somme([bombee(.035, "inox", 7).T(repere((M @ np.array([.60 * math.cos(t), .60 * math.sin(t), z, 1]))[:3], (1, 0, 0))) for t, z in ((3.02, .10), (3.22, .16))])
    # fond sombre ou plongent les deux gaines rouges, derriere le bord releve de la feuille
    M = repere(V(21.72, 1.715, 67.62), norme((.075, 1, 0)), (0, 0, -1)); p = p + bloc(adouci([(-.92, -.70), (.62, -.70), (.62, 1.05), (-.30, 1.05), (-.92, .55)], .3), -.06, .012, .008, "interieur_noir").T(M)
    # arrivees d'air sur la face avant
    for x, y, r_, e in ((19.95, -3.95, .80, .34), (18.25, -4.45, .50, .22)):
        p = p + revolution([(-.05, r_ + e), (.07, r_ + e), (.09, r_ + .06), (.62, r_ + .03), (.62, r_ - .08)], 26, "alu_brut").T(repere(V(x, y, 55.5), (0, 0, 1))) + aux(bombee(.10, "visserie"), [polaire(r_ + e * .62, 90 * i + 45) for i in range(4)], .07).T(repere(V(x, y, 55.5), (0, 0, 1))) + feuillard(V(x, y, 54.98), (0, 0, 1), r_ + .055, .30, "inox", (.3, -1, 0))
    p = p + tige(-.1, .55, .19, 10, "or_anodise").T(repere(V(17.45, -5.10, 55.5), (0, 0, 1))) + six_pans(.46, .16, fin="visserie").T(repere(V(17.45, -5.10, 55.48), (0, 0, 1)))
    # patte et fil de retenue : agrafe de tole repliee sur l'arete avant du dessus [V]
    M = repere(V(20.5, 1.86, 55.62), (.05, 1, 0), (0, 0, 1)); p = p + bloc(rect(1.0, .55, .10), -.06, .05, .015, "inox").T(M) + bombee(.13, "visserie").T(M @ tra(-.28, 0, .05)) + tore(0, .10, .035, 14, 6, "inox").T(M @ tra(.46, 0, .10) @ rot("X", 90))
    p = p + balaye(souple([V(20.5, 1.96, 55.12), V(21.0, 1.90, 54.8), V(21.2, 1.74, 54.13), V(21.25, 1.09, 53.06), V(21.25, .10, 52.09), V(21.25, -.70, 51.82), V(21.25, -2.10, 51.98), V(21.25, -3.95, 52.46), V(21.25, -5.71, 53.15), V(21.2, -6.61, 53.88), V(21.2, -6.64, 54.53), V(21.2, -5.95, 54.91), V(21.25, -4.83, 55.07), V(21.5, -4.2, 55.45)], .6), .045, 6, "inox")
    # cornieres vertes qui portent le caisson sur la cloison
    g = "primaire_vert"
    for x in (13.5, 20.6):
        p = p + boite((x - .5, x + .5), (-9.86, -9.72), (A_S - 70.9, A_S - 68.9), g, .03) + boite((x - .5, x + .5), (-11.0, -9.80), (A_S - 70.94, A_S - 70.82), g, .03) + aux(ecrou(.22), [(0, -.30), (0, .22)], 0).T(repere(V(x, -10.45, 70.82), (0, 0, 1), (1, 0, 0)))
    for y in (-7.4, -1.6):
        p = p + boite((22.72, 22.84), (y - .5, y + .5), (A_S - 70.9, A_S - 69.7), g, .03) + boite((22.76, 23.8), (y - .5, y + .5), (A_S - 70.94, A_S - 70.82), g, .03) + aux(ecrou(.22), [(0, 0)], 0).T(repere(V(23.4, y, 70.82), (0, 0, 1)))
    return _enveloppe_caisson(), p

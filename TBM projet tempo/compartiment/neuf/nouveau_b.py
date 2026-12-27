# ================================================================== caisson isole
def _froisse(u, v, g=0):
    """Bruit de valeur adouci, entre -1 et 1 : froissement d'une feuille."""
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); i, j = np.floor(u), np.floor(v); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    h = lambda p, q: np.mod(np.sin(p * 127.1 + q * 311.7 + g * 74.7) * 43758.5453, 1.0) * 2 - 1
    return (h(i, j) * (1 - a) + h(i + 1, j) * a) * (1 - b) + (h(i, j + 1) * (1 - a) + h(i + 1, j + 1) * a) * b


CONTOUR_CAISSON = ((11.6, -9.7), (22.75, -9.7), (22.65, 1.55), (17.0, 2.0), (11.6, 1.75))
S_CAISSON = (55.5, 70.7)


def _relief_caisson(y, s):
    """Panneau rapporte du flanc : il ressort d'un demi-pouce, avec un pli franc devant et un rebord incline en haut et en bas."""
    r = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); b = -.20 * np.clip((s - 59.4) / 2.4, 0, 1)
    return .55 * r((s - 59.30) / .26) * np.clip((1.05 - y) / .88, 0, 1) * np.clip((y - (-4.95 + b)) / .60, 0, 1)


def _enveloppe_caisson():
    """Feuille d'inox gaufree qui habille le caisson. UV en pouces, projetees face par face : les rangs du motif suivent l'axe de l'avion."""
    c = adouci(CONTOUR_CAISSON, [.8, .8, .35, 6.0, .8], 22.5); C = []
    for i in range(len(c)):
        a, b = np.array(c[i]), np.array(c[(i + 1) % len(c)]); L = float(np.linalg.norm(b - a))
        if a[0] > 22.5 and b[0] > 22.5 and L > 4:                                                                             # flanc : points serres sur les plis du panneau
            ys = [y for y in (-8.2, -7.4, -6.6, -5.8, -5.15, -4.95, -4.65, -4.35, -3.7, -3.0, -2.2, -1.4, -.6, .05, .17, .45, .75, 1.05) if min(a[1], b[1]) + .1 < y < max(a[1], b[1]) - .1]; T = [0.0] + sorted(abs((y - a[1]) / (b[1] - a[1])) for y in ys)
        else:
            n = max(1, math.ceil(L / .95)); T = [k / n for k in range(n)]
        C += [tuple(a + (b - a) * t) for t in T]
    C = np.array(C); d = np.roll(C, -1, 0) - np.roll(C, 1, 0); n_ = np.c_[d[:, 1], -d[:, 0]] / np.linalg.norm(d, axis=1)[:, None]; arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    ST = [(55.5, .26), (55.54, .13), (55.65, .04), (55.85, 0)] + [(s, 0) for s in (56.5, 57.2, 57.9, 58.6, 59.1, 59.30, 59.43, 59.56, 60.1, 60.8, 61.5, 62.2, 63.0, 63.8, 64.6, 65.4, 66.2, 67.0, 67.8, 68.6, 69.4, 70.1, 70.7)]
    V_ = []
    for s, e in ST:
        k = min(1.0, max(0.0, (s - 55.5) / .8)); q = C - n_ * e + n_ * (k * (.045 * _froisse(s / 1.5, arc / 1.35) + .022 * _froisse(s / .7 + 9, arc / .62, 1)))[:, None]; x = q[:, 0] + np.where(C[:, 0] > 22.5, _relief_caisson(C[:, 1], s), 0)
        V_ += [ps(a, b, s) for a, b in zip(x, q[:, 1])]
    V_ = np.array(V_); m = len(C); F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(len(ST) - 1) for j in range(m)] + [tuple(range(m)), tuple(range((len(ST) - 1) * m, len(ST) * m))[::-1]]
    G = np.array([17.2, -4.0, A_S - 63.0]); R, UV = [], []
    for f in F:
        q = V_[list(f)]; nf = np.cross(q[1] - q[0], q[2] - q[1]) if len(f) == 4 else np.array([0, 0, float(aire([tuple(p[:2]) for p in q]))])
        if nf @ (q.mean(0) - G) < 0:
            f = f[::-1]; q = q[::-1]; nf = -nf
        k = int(np.argmax(np.abs(nf))); s = A_S - q[:, 2]; R.append(f); UV.append([(float(a), float(b)) for a, b in ((zip(s, q[:, 1])) if k == 0 else (zip(s, q[:, 0])) if k == 1 else (zip(q[:, 0], q[:, 1])))])
    return Piece().ajoute(V_, R, UV, "gaufre")


def caisson():
    """Caisson habille d'une feuille d'inox gaufree, bas arriere gauche de la baie : l'enveloppe, puis ses ferrures."""
    p = Piece(); f = "inox_poli"; xf = lambda y, s: 22.70 + float(_relief_caisson(np.array(y), s))
    # ourlets ecrases et agrafes : arete exterieure du dessus, arete avant du flanc
    H = []
    for i, s in enumerate(np.arange(56.0, 66.2, .60)):
        e = .035 * float(_froisse(i * .9, .3, 3)); H.append([V(22.62, 1.66, s), V(22.80 + e, 1.60, s), V(22.86 + e, 1.34, s), V(22.80 + e, 1.10 + .5 * e, s), V(22.66, 1.12, s)])
    p = p + loft(H, f, bouts=(True, True))
    for s in np.arange(56.6, 66.0, 1.35):
        p = p + tige(-.20, .20, .032, 6, "inox").T(repere(V(22.88, 1.36, s), (.12, 1, 0)))
    H = []
    for i, y in enumerate(np.arange(1.0, -9.0, -.70)):
        e = .03 * float(_froisse(i * .8, 4.3, 5)); H.append([V(22.60, y, 55.62), V(22.80 + e, y, 55.66), V(22.86 + e, y, 55.95), V(22.80 + e, y, 56.18), V(22.66, y, 56.16)])
    p = p + loft(H, f, bouts=(True, True))
    for y in np.arange(.3, -8.6, -1.5):
        p = p + tige(-.18, .18, .032, 6, "inox").T(repere(V(22.88, y, 55.92), (0, 0, 1)))
    # mise a l'air du flanc
    M = repere(V(22.66, -.35, 58.42), (1, 0, 0), (0, 0, -1)); p = p + revolution([(-.10, 1.02), (.10, 1.02), (.13, .98), (.15, .85), (.95, .765), (1.02, .765), (1.04, .74), (1.02, .69), (.10, .70)], 30, "inox", seuil=32).T(M) + tige(.05, .16, .71, 24, "interieur_noir", 0).T(M)
    # platine lisse ou entrent les deux gaines rouges, bagues d'etancheite
    M = repere(V(22.0, 1.70, 67.4), norme((.085, 1, 0)), (0, 0, -1)); p = p + bloc(rect(2.5, 2.25, .16), -.06, .05, .015, f).T(M) + aux(bombee(.13, "visserie"), [(a, b) for a in (-1.08, 1.08) for b in (-.95, .95)], .05).T(M)
    for x, s in ((22.47, 67.3), (21.5, 67.72)):
        p = p + revolution([(-.02, .40), (-.02, .53), (.10, .53), (.16, .48), (.18, .40)], 22, "gaine_noire", seuil=50).T(repere(V(x, 1.78, s), (0, 1, 0)))
    # arrivees d'air sur la face avant
    for x, y, r_, e in ((19.95, -3.95, .80, .34), (18.25, -4.45, .50, .22)):
        p = p + revolution([(-.05, r_ + e), (.07, r_ + e), (.09, r_ + .06), (.62, r_ + .03), (.62, r_ - .08)], 26, "alu_brut").T(repere(V(x, y, 55.5), (0, 0, 1))) + aux(bombee(.10, "visserie"), [polaire(r_ + e * .62, 90 * i + 45) for i in range(4)], .07).T(repere(V(x, y, 55.5), (0, 0, 1))) + feuillard(V(x, y, 54.98), (0, 0, 1), r_ + .055, .30, "inox", (.3, -1, 0))
    p = p + tige(-.1, .55, .19, 10, "or_anodise").T(repere(V(17.45, -5.10, 55.5), (0, 0, 1))) + six_pans(.46, .16, fin="visserie").T(repere(V(17.45, -5.10, 55.48), (0, 0, 1)))
    # patte et fil de retenue
    M = repere(V(20.5, 1.86, 55.62), (.05, 1, 0), (0, 0, 1)); p = p + bloc(rect(1.0, .55, .10), -.06, .05, .015, "inox").T(M) + bombee(.13, "visserie").T(M @ tra(-.28, 0, .05)) + tore(0, .10, .035, 14, 6, "inox").T(M @ tra(.46, 0, .10) @ rot("X", 90))
    p = p + balaye(souple([V(20.5, 1.96, 55.12), V(21.0, 1.90, 54.8), V(21.2, 1.74, 54.13), V(21.25, 1.09, 53.06), V(21.25, .10, 52.09), V(21.25, -.70, 51.82), V(21.25, -2.10, 51.98), V(21.25, -3.95, 52.46), V(21.25, -5.71, 53.15), V(21.2, -6.61, 53.88), V(21.2, -6.64, 54.53), V(21.2, -5.95, 54.91), V(21.25, -4.83, 55.07), V(21.5, -4.2, 55.45)], .6), .045, 6, "inox")
    # cornieres vertes qui portent le caisson sur la cloison
    g = "primaire_vert"
    for x in (13.5, 20.6):
        p = p + boite((x - .5, x + .5), (-9.86, -9.72), (A_S - 70.9, A_S - 68.9), g, .03) + boite((x - .5, x + .5), (-11.0, -9.80), (A_S - 70.94, A_S - 70.82), g, .03) + aux(ecrou(.22), [(0, -.30), (0, .22)], 0).T(repere(V(x, -10.45, 70.82), (0, 0, 1), (1, 0, 0)))
    for y in (-7.4, -1.6):
        p = p + boite((22.72, 22.84), (y - .5, y + .5), (A_S - 70.9, A_S - 69.7), g, .03) + boite((22.76, 23.8), (y - .5, y + .5), (A_S - 70.94, A_S - 70.82), g, .03) + aux(ecrou(.22), [(0, 0)], 0).T(repere(V(23.4, y, 70.82), (0, 0, 1)))
    return _enveloppe_caisson(), p


# ================================================================== alternateur de secours, compresseur, demarreur
def _axe(c, s):
    return repere(ps(c[0], c[1], s), (0, 0, -1), (0, 1, 0))                                                               # z vers l'arriere, x vers le haut, y vers la gauche de l'avion


def alternateur_secours():
    """Alternateur de secours : carter avant gris a plaque, stator noir, carter arriere a oreilles, deux ventilateurs, poulie doree."""
    M = _axe(AXE_ALT, 0); f = "alu_sable"; l = lambda *q: (M @ np.array([*q, 1.0]))[:3]
    p = revolution([(53.95, .70), (53.95, .81), (54.34, .81), (54.38, 1.35), (54.44, 1.55)], 28, "alu_brut", seuil=30).T(M) + revolution([(54.42, 1.2), (54.42, 1.80), (54.47, 2.25), (54.56, 2.52), (54.68, 2.62), (54.80, 2.655), (55.40, 2.66), (55.42, 2.635), (55.46, 2.635), (55.48, 2.66), (56.16, 2.66), (56.20, 2.55)], 56, f, seuil=24).T(M)
    p = p + revolution([(56.18, 2.585), (57.30, 2.585)], 56, "noir_satin").T(M) + somme([boite((2.57, 2.63), (-.045, .045), (56.2, 57.28), "acier_sombre").T(M @ rot("Z", 30 * i + 8)) for i in range(12)])
    p = p + revolution([(57.27, 2.5), (57.30, 2.70), (57.86, 2.72), (57.90, 2.88), (57.95, 2.92), (58.26, 2.92), (58.32, 2.88), (58.36, 2.60), (58.42, 1.9), (58.42, 1.0)], 56, f, seuil=26).T(M)
    for i in range(12):                                                                                                       # ouies des deux flasques
        p = p + bloc(rect(.62, .30, .12, 1.98, 0), 54.40, 54.52, .02, "interieur_noir").T(M @ rot("Z", 30 * i + 15)) + bloc(rect(.62, .34, .14, 1.75, 0), 58.36, 58.44, .02, "interieur_noir").T(M @ rot("Z", 30 * i))
    for a in (78, 168, 258, 348):                                                                                             # tirants : oreilles, tige, ecrou dore et fil frein
        q = polaire(3.02, a); r = polaire(2.5, a)
        for s0, s1 in ((55.30, 56.30), (57.28, 58.10)):
            p = p + bloc(enveloppe([(*q, .33), (*r, .52)], 16), s0, s1, .05, f, bas=.05).T(M)
        p = p + tige(56.2, 57.4, .115, 8, "visserie").T(M @ tra(*q)) + tige(54.98, 55.32, .10, 8, "visserie").T(M @ tra(*q)) + (ecrou(.23, .24, tige_=.34, fin="or_anodise")).T(M @ tra(*q, 56.30)) + balaye(souple([l(q[0] + .22, q[1], 56.52), l(q[0] + .34, q[1] + .10, 56.40), l(q[0] * .93, q[1] * .93, 56.62)], .15), .018, 5, "visserie")
    # oreille du bras tendeur, trou taraude ; patte coulee vers le boitier d'accessoires
    q = polaire(2.97, 45); c = enveloppe([(*q, .42), (*polaire(2.2, 45), .85)], 18); p = p + bloc(c, 57.36, 58.12, .06, f, bas=.06).T(M) + revolution([(58.13, .30), (58.14, .20), (58.02, .15), (57.9, .15), (57.9, 0)], 16, "acier_sombre", seuil=40).T(M @ tra(*q))
    q = V(8.15, 2.55, 57.95); b = l(*polaire(2.1, 218), 57.8); p = p + bloc(enveloppe([(0, 0, .62), (float(np.linalg.norm(b - q)), 0, .95)], 18), -.30, .30, .06, f, bas=.06).T(repere(q, (0, 0, 1), b - q)) + ecrou(.34).T(repere(q + np.array([.1, .05, .30]), (0, 0, 1)))
    # ventilateur : disque plein a bord clair, pales triangulaires repliees vers le carter
    for k in range(9):
        N = M @ rot("Z", 40 * k + 14); p = p + extrusion([(2.05, 58.52), (2.84, 58.60), (2.86, 59.02), (1.75, 59.02)], -.022, .022, fin="acier_sombre").T(N @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    p = p + revolution([(59.00, .8), (59.00, 2.84), (59.02, 2.90), (59.06, 2.92)], 64, "acier_sombre", seuil=30).T(M) + revolution([(59.06, 2.92), (59.09, 2.90), (59.10, 2.82)], 64, "alu_brut").T(M) + revolution([(59.10, 2.82), (59.10, .8)], 64, "acier_sombre").T(M) + revolution([(58.4, .82), (59.70, .82)], 24, "acier_sombre").T(M)
    # poulie doree : deux joues, petite gorge, gorge noire de la courroie, joue et ecrou au fond d'un lamage
    e = S_COURROIES[1]; g = "or_anodise"
    p = p + revolution([(59.12, .6), (59.12, 1.32), (59.16, 1.40), (59.44, 1.40), (59.48, 1.30), (59.54, 1.30), (59.58, 1.40), (59.68, 1.40), (59.72, 1.32)], 44, g, seuil=30).T(M) + revolution([(59.72, 1.32), (59.75, 1.16), (e + .22, 1.16), (e + .26, 1.32)], 44, "gaine_noire").T(M)
    p = p + revolution([(e + .26, 1.32), (e + .32, 1.40), (e + .72, 1.40), (e + .78, 1.34), (e + .78, .74), (e + .60, .70), (e + .60, .40)], 44, g, seuil=30).T(M) + (tige(-.1, .10, .42, 20, "acier_usine") + ecrou(.50, .26, tige_=.10)).T(M @ tra(0, 0, e + .56)) + aux(bombee(.10, "rouge_vif"), [polaire(.95, 35), polaire(.95, 52)], e + .78).T(M)
    # bornes avant : deux goujons, cosses, manchon blanc, capuchon rouge, boucles noires
    q = polaire(2.28, 76); N = M @ tra(*q, 54.60) @ rot("X", 180); p = p + tige(-.1, .72, .10, 8, "visserie").T(N) + ecrou(.20, tige_=0).T(N) + bloc(enveloppe([(0, 0, .17), (.42, .12, .10)], 12), .20, .245, .01, "cuivre").T(N) + ecrou(.20, tige_=0, fin="rouge_vif").T(N @ tra(0, 0, .25))
    w = V(15.85, 6.35, 54.10); p = p + balaye(souple([V(15.1, 8.55, 53.30), V(15.55, 7.5, 53.65), w], .5), .19, 12, "cable_blanc") + balaye(souple([w, V(15.88, 5.95, 54.28), l(q[0] + .12, q[1], 54.36)], .3), .06, 7, "inox") + balaye(souple([w + np.array([.05, 0, .04]), V(15.98, 5.9, 54.05), l(q[0] + .1, q[1] + .12, 54.2)], .3), .045, 6, "cable_blanc")
    q = polaire(2.20, 158); N = M @ tra(*q, 54.55) @ rot("X", 180); p = p + tige(-.1, .30, .16, 10, "acier_usine").T(N) + revolution([(.18, .20), (.20, .25), (.62, .24), (.80, .14), (.82, 0)], 14, "rouge_vif", seuil=50).T(N)
    for z, y in ((0, 0), (.24, .10)):
        p = p + balaye(souple([l(-.6, 1.75, 54.5) + np.array([0, y, 0]), V(14.6 + z, 3.55, 53.4), V(14.2 + z, 2.35, 53.0), V(13.6 + z, 1.95, 53.5), V(12.9 + z, 2.6 + y, 54.0), V(12.5 + z, 3.3 + y, 54.45)], .35), .11, 8, "gaine_noire")
    return p + ligature(V(14.32, 2.40, 53.02), norme((-.55, -.75, -.15)), .24, (.4, 0, 1))


def compresseur_clim():
    """Compresseur de climatisation, son support dore, le connecteur et la borne coiffee de rouge."""
    M = _axe(AXE_CLIM, -1.6); f = "alu_sable"; e = S_COURROIES[0] + 1.6
    p = revolution([(55.4, 0), (55.4, 1.7), (55.6, 1.95), (56.4, 2.02), (56.45, 2.25), (56.85, 2.28), (56.9, 2.05), (59.5, 2.05), (59.55, 2.32), (60.05, 2.32), (60.1, 2.05), (61.2, 1.85), (61.62, 1.55), (61.66, 1.0)], 40, f, seuil=30).T(M)
    for a in (10, 55, 100, 145, 190, 235, 280, 325):
        q = polaire(2.12, a); p = p + tige(56.0, 60.2, .24, 10, f).T(M @ tra(*q)) + chc(.19).T(M @ tra(*q, 60.2)) + (chc(.19).T(rot("X", 180)).T(tra(0, 0, 56.0))).T(M @ tra(*q))
    for s in (57.6, 58.4, 59.1):
        p = p + revolution([(s, 2.0), (s + .02, 2.16), (s + .16, 2.16), (s + .18, 2.0)], 40, f).T(M)
    for x, y, s0, s1 in ((8.78, 12.06, 57.65, 58.95), (9.10, 11.50, 57.55, 58.55)):                                          # bossages et vis du flasque arriere
        p = p + (tige(s0, s1, .235, 14, f, .04) + revolution([(s1, .16), (s1 + .02, .19), (s1 + .05, .19)], 14, "visserie") + six_pans(.30, .20, fin="visserie", z0=s1 + .05, deux_faces=True)).T(_axe((x, y), 0))
    p = p + bloc(rect(1.5, 1.3, .3, 0, 0), 0, .55, .12, f).T(repere(V(6.85, 11.95, 57.6), (0, 1, 0), (0, 0, -1))) + revolution([(.35, .62), (.55, .60), (1.35, .32), (1.42, .24), (1.42, 0)], 24, "alu_brut", seuil=40).T(repere(V(6.75, 12.0, 57.62), (-.06, 1, .10)))      # cone du raccord avant
    p = p + bloc(rect(1.1, 1.0, .25), 0, .60, .10, f).T(repere(V(7.0, 11.9, 58.75), (0, 1, 0), (0, 0, -1))) + (revolution([(0, .36), (.40, .36), (.42, .30)], 18, "alu_brut") + six_pans(.62, .26, fin="nickel", z0=.40, deux_faces=True) + revolution([(.66, .27), (.84, .25), (.86, 0)], 16, "nickel")).T(repere(V(7.0, 12.55, 58.75), (0, 0, -1)))
    p = p + bloc(rect(.52, .44, .10), 0, .34, .06, "nickel").T(repere(V(7.75, 12.35, 56.55), (0, 1, 0))) + tore(0, .20, .07, 16, 6, "nickel").T(repere(V(7.8, 13.05, 56.55), (1, 0, .2))) + balaye(souple([V(7.8, 13.02, 56.58), V(7.7, 13.0, 57.4), V(7.6, 12.86, 58.1), V(7.55, 12.62, 58.75), V(7.5, 12.15, 59.2), V(7.35, 11.75, 59.62)], .3), .085, 7, "gaine_noire")
    p = p + revolution([(-.35, .74), (-.35, .90), (.10, .90), (.12, .74)], 24, "alu_brut").T(repere(V(7.95, 10.6, 53.80), (0, 0, 1)))        # raccord avant, ou arrive la grande gaine rouge
    # embrayage et poulie large
    p = p + revolution([(61.75, .8), (61.75, 2.30), (61.82, 2.42), (62.10, 2.42), (62.16, 2.28), (e + .46, 2.28), (e + .49, 2.42), (e + .62, 2.42), (e + .68, 2.32), (e + .68, 1.95)], 52, "noir_brillant", seuil=30).T(M)
    p = p + revolution([(e + .66, 1.98), (e + .78, 1.9), (e + .82, 1.5), (e + .82, .55), (e + 1.02, .5), (e + 1.07, .3), (e + 1.07, 0)], 36, "noir_satin").T(M) + aux(ecrou(.2, tige_=0), [polaire(1.25, 60 * i) for i in range(6)], e + .82).T(M) + aux(revolution([(e + .74, .28), (e + .90, .24), (e + .93, 0)], 12, "noir_satin"), [polaire(1.6, 60 * i + 30) for i in range(6)]).T(M)
    # support dore a trois nervures ; la chape du milieu tient le bras tendeur vert
    g = "or_anodise"; o = V(AXE_CLIM[0] + 2.7, AXE_CLIM[1] + .75, 56.4); X = repere(o, (0, 1, 0), (0, 0, -1))              # x local = arriere, y local = droite de l'avion
    p = p + bloc(adouci([(-2.75, -.62), (-1.2, -1.15), (2.2, -1.15), (2.2, .9), (-2.75, .50)], .28), 0, .16, .03, g).T(X)
    for x in (-1.0, .52, 1.35):
        p = p + bloc(adouci([(-1.45, -1.1), (.2, -1.1), (1.15, -.62), (1.15, .05), (-1.0, .05)], [.45, .30, .25, .05, .05]), -.09, .09, .02, g).T(repere(o + np.array([.85, 0, -x]), (0, 0, -1), (1, 0, 0)))
    p = p + (tige(-1.35, 1.6, .17, 10, "visserie") + ecrou(.34, fin="or_anodise").T(tra(0, 0, 1.55)) + six_pans(.55, .25, fin="or_anodise").T(tra(0, 0, -1.55))).T(repere(o + np.array([1.55, -.35, -.1]), (0, 0, -1)))
    for x, y in ((-1.9, .15), (1.75, .45)):
        p = p + (ecrou(.36, tige_=0) + tige(-2.0, 0, .34, 12, f)).T(X @ tra(x, y, .16))
    # borne isolee, capuchon rouge et connecteur vertical a bague bleue
    b = V(9.70, 11.42, 53.75); p = p + bloc(rect(1.15, 1.0, .1), -.62 + .60, .10, .02, g).T(repere(b + np.array([0, .10, 0]), (0, 1, 0), (0, 0, 1))) + bloc(rect(1.0, .9, .06), .10, .26, .02, "jaune_vif").T(repere(b + np.array([.12, .10, .12]), (0, 1, 0), (0, 0, 1)))
    p = p + (tige(.2, 1.6, .24, 12, "rouge_vif", .1) + revolution([(-.05, 0), (-.05, .40), (.35, .38), (.45, .25)], 14, "rouge_vif", seuil=50)).T(repere(b + np.array([.15, .55, .10]), (.75, .22, -.35)))
    p = p + connecteur(.34, 1.05, "acier_usine", None, 18).T(repere(b + np.array([0, .02, .05]), (0, -1, 0))) + tube(.12, .27, .30, .375, 18, "nylon_bleu").T(repere(b, (0, -1, 0))) + revolution([(1.0, .30), (1.05, .27), (1.55, .25), (1.6, .14)], 14, "acier_usine").T(repere(b, (0, -1, 0)))
    return p + balaye(souple([b + np.array([1.25, .90, -.45]), V(10.1, 12.62, 53.55), V(9.0, 12.92, 54.0), V(8.3, 13.31, 55.2), V(7.85, 13.66, 56.35), V(7.7, 13.58, 56.82), V(7.66, 13.2, 56.92), V(7.64, 12.55, 56.88)], .35), .115, 9, "gaine_noire")


def bras_tendeur():
    """Bras vert cintre entre le support du compresseur et l'oreille de l'alternateur : il regle la tension de la courroie."""
    f = "primaire_vert"; P = np.array(souple([V(11.45, 10.55, 56.32), V(12.35, 10.15, 56.45), V(13.25, 9.45, 56.65), V(14.05, 8.75, 56.80), V(14.80, 8.0, 56.88), V(15.42, 7.15, 56.92)], .45)); n = len(P)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; S_ = []; e, h = .17, .36
    for q, t in zip(P, T):
        a = norme(np.cross((0, 0, 1), t)); b = np.cross(t, a); S_.append([q + a * u + b * v for u, v in ((-h, -e + .04), (-h + .04, -e), (h - .04, -e), (h, -e + .04), (h, e - .04), (h - .04, e), (-h + .04, e), (-h, e - .04))])
    p = loft(S_, f, bouts=(True, True)); a = P[-1]; t = T[-1]
    p = p + bloc(enveloppe([(0, 0, h), (.05, 0, h)], 24), -e, e, .04, f, bas=.04).T(repere(a, (0, 0, 1), t)) + bloc(enveloppe([(0, 0, h), (-.05, 0, h)], 24), -e, e, .04, f, bas=.04).T(repere(P[0], (0, 0, 1), T[0]))
    return p + (tige(-1.25, .30, .16, 10, "visserie") + six_pans(.46, .20, fin="visserie").T(tra(0, 0, e)) + revolution([(e, .27), (e + .05, .27)], 16, "inox")).T(repere(a, (0, 0, 1))) + boite((P[0][0] - .16, P[0][0] + .10), (P[0][1] + .33, P[0][1] + .40), (P[0][2] - .10, P[0][2] + .10), "rouge_vif", .01)


def courroies():
    """Courroies : large et plate vers le compresseur ; etroite, devant elle, vers l'alternateur."""
    p = Piece()
    for c, r, rd, s, l, e in ((AXE_CLIM, 2.30, 2.57, S_COURROIES[0], .42, .13), (AXE_ALT, 1.18, 1.80, S_COURROIES[1], .20, .15)):
        a = [(*AXE_DEM, rd), (*c, r)]; ext = enveloppe([(x, y, q + e) for x, y, q in a], 48); inn = enveloppe(a, 48)
        p = p + extrusion(ext, A_S - s - l, A_S - s + l, [inn], "gaine_noire")
    return p


def demarreur_generateur():
    """Demarreur-generateur sur la semelle gauche du boitier d'accessoires. Devant lui, sur le meme axe, la poulie cannelee de l'alternateur puis la large poulie du compresseur."""
    M = repere(pe(*AXE_DEM, 0), (0, 0, -1), (0, 1, 0)); g = [(59.70, 1.2), (59.72, 1.72), (59.75, 1.86), (59.78, 1.86)]
    for i in range(15):
        g += [(59.815 + .085 * i, 1.75), (59.855 + .085 * i, 1.86)]
    p = revolution(g + [(61.10, 1.86), (61.13, 1.5), (61.54, 1.5)], 52, "fonte_grise", seuil=20).T(M) + revolution([(61.54, 1.5), (61.55, 2.60), (61.58, 2.70), (61.60, 2.70), (61.62, 2.55), (62.47, 2.55), (62.49, 2.70), (62.53, 2.70), (62.57, 2.58), (62.60, 2.1), (63.48, 2.0), (63.55, 2.1)], 52, "acier_sombre", seuil=30).T(M)
    p = p + collier_v((M @ np.array([0, 0, 63.95, 1]))[:3], (0, 0, -1), 2.55, .5, tete=(.2, 1, 0), fin="inox")
    p = p + revolution([(63.6, 2.0), (63.75, 2.62), (64.2, 2.72), (64.25, 2.95), (64.5, 3.02), (68.4, 3.02), (68.5, 2.94)], 48, "peinture_noire", seuil=25).T(M) + revolution([(68.48, 2.95), (68.6, 3.05), (69.3, 3.05), (69.4, 2.95), (69.45, 2.5), (69.9, 2.2), (70.35, 1.6), (70.45, 1.2), (70.45, 0)], 48, "alu_brut", seuil=30).T(M)
    for i in range(12):
        p = p + bloc(rect(.42, .60, .12), 3.0, 3.07, .01, "interieur_noir").T(repere((M @ np.array([0, 0, 68.95, 1]))[:3], (M[:3, :3] @ np.array([*polaire(1, 30 * i + 15), 0])), (0, 0, 1)))
    for i in range(8):
        p = p + chc(.17).T(M @ tra(*polaire(2.78, 45 * i + 10), 64.2) @ rot("X", 180)) + chc(.17).T(M @ tra(*polaire(2.7, 45 * i), 69.42))
    # adaptateur vert de la semelle et petit carter beige, visibles entre l'alternateur et le caisson
    p = p + revolution([(57.75, 3.80), (57.80, 3.90), (59.10, 3.74), (59.30, 3.62), (59.38, 3.42)], 52, "vert_fonderie", seuil=30).T(M) + bloc(adouci([(6.2, 3.3), (8.35, 3.3), (8.35, 5.15), (6.2, 5.6)], .30), 58.10, 59.62, .12, "boitier_beige").T(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_E], [0, 0, 0, 1.0]])) + aux(bombee(.13, "visserie"), [(8.05, 3.6), (8.05, 4.85), (6.6, 5.1)], 59.62).T(np.array([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, A_E], [0, 0, 0, 1.0]]) @ np.diag([1, -1, 1, 1.0]))
    # bornier lateral
    N = repere((M @ np.array([0, 0, 66.6, 1]))[:3], (.80, .60, 0), (0, 0, -1)); p = p + bloc(rect(3.1, 2.0, .2), 2.6, 3.35, .06, "noir_satin").T(N)
    for i, x in enumerate((-1.1, -.37, .37, 1.1)):
        p = p + (tige(3.3, 4.05, .13, 8, "cuivre") + ecrou(.24, tige_=0).T(tra(0, 0, 3.38))).T(N @ tra(x, .35)) + balaye(coude([(N @ np.array([x, .35, 3.62, 1]))[:3], (N @ np.array([x, 1.1, 3.75, 1]))[:3], (N @ np.array([x + .2, 1.9, 2.6, 1]))[:3], (N @ np.array([x + 1.6, 2.6, .8, 1]))[:3]], .4), .17 if i % 3 else .22, 8, "gaine_noire")
    return p + bloc(rect(1.9, 1.2, .1), 3.0, 3.05, .015, "plaque_grise").T(repere((M @ np.array([0, 0, 66.4, 1]))[:3], (.98, -.2, 0), (0, 0, -1)))


# ================================================================== durites et harnais du compartiment
def _embase(q, d, r_, f="inox"):
    """Collerette vissee qui recoit une gaine, axe d."""
    M = repere(q, d); return revolution([(-.03, r_ + .52), (.10, r_ + .52), (.12, r_ + .08), (.62, r_ + .04), (.62, r_ - .10)], 28, f).T(M) + aux(chc(.15), [polaire(r_ + .33, 60 * i + 30) for i in range(6)], .10).T(M)


def _pres(P, q):
    """Distance, le long de la polyligne P, du sommet le plus proche du point q."""
    return float(longueur(P)[int(np.argmin(np.linalg.norm(P - np.asarray(q), axis=1)))])


def durites():
    """Gaines anti-feu, gaines annelees, faisceaux tresses et leurs colliers, d'apres la video."""
    r_ = Piece(); n_ = Piece(); h = Piece(); f = "manchon_rouge"

    def dur(pts, r, fin=f, pas=.7, n=16):
        P = allege(souple(pts, pas), 6.0); return balaye(P, r, n, fin, lg=10.5), P

    def lien(P, q, r, tete):
        nonlocal n_
        a, t = au_long(P, max(.05, _pres(P, q))); n_ = n_ + ligature(a, t, r, tete)
    # grande gaine rouge : condenseur (droite), dessous du moteur, flanc gauche par l'exterieur du bras inferieur, sous le bras superieur, face avant du compresseur
    R = .62; q, P = dur([V(-13.05, -9.3, 54.4), V(-11.95, -9.4, 53.9), V(-11.5, -9.9, 51.0), V(-11.5, -10.9, 46.0), V(-11.6, -11.7, 41.6), V(-11.2, -12.1, 37.6), V(-9.5, -12.0, 34.9), V(-6.4, -11.66, 33.66), V(0, -11.60, 33.62), V(6.4, -11.66, 33.66), V(9.7, -11.3, 33.9), V(12.0, -9.6, 34.3), V(13.35, -7.6, 34.9), V(13.75, -5.4, 36.0),
                V(14.15, -3.0, 38.7), V(14.75, -.9, 41.9), V(14.95, 1.7, 45.0), V(14.5, 4.9, 46.5), V(13.5, 6.6, 47.4), V(12.3, 7.7, 48.7), V(10.9, 8.95, 50.3), V(9.4, 10.05, 51.7), V(8.35, 10.55, 52.9), V(7.95, 10.6, 53.9)], R); r_ = r_ + q; L = longueur(P)[-1]
    r_ = r_ + manchon(P, L - 1.05, L - .35, R + .03, "jaune_vif", 18, .01) + manchon(P, L - 2.75, L - 1.85, R + .03, "jaune_vif", 18, .01) + manchon(P, L - 4.3, L - 3.6, R + .035, "inox_poli", 18, .01)
    for q, l in ((V(12.5, 7.6, 48.5), .55), (V(14.58, -1.55, 40.7), .78)):
        d = _pres(P, q); r_ = r_ + manchon(P, d - l, d + l, R + .14, "gaine_noire", 18, .07) + manchon(P, d - .14, d + .14, R + .17, "inox", 18, .01)
    a, t = au_long(P, _pres(P, V(12.5, 7.6, 48.5))); r_ = r_ + collier(a, t, R, (.5, -.8, 0), "gaine_noire", l=.7, lp=.6, ep=.12); r_ = r_ + _embase(V(-13.15, -9.3, 54.4), (1, 0, 0), R)
    for d in (12.0, 24.0):
        a, t = au_long(P, d); n_ = n_ + ligature(a, t, R + .02, (0, 1, 0))
    for x in (-6.2, 6.2):                                                                                                  # colliers coussines : la gaine est tenue a l'arceau du bati
        a, t = au_long(P, _pres(P, V(x, -11.66, 33.66)) + .01); n_ = n_ + collier(a, t, R, (0, .68, -1), "gaine_noire", l=.7, lp=.66, ep=.12)
    # deux gaines du montant arriere : sortent de la cloison, passent derriere le noeud blanc et entrent dans le dessus du caisson ; cable noir entre les deux
    r = .385; q, A = dur([V(15.6, 13.4, 70.9), V(15.7, 13.45, 68.5), V(15.9, 13.2, 67.4), V(16.25, 12.6, 66.45), V(17.0, 11.2, 65.80), V(17.8, 9.7, 65.75), V(18.6, 8.2, 65.95), V(20.6, 5.9, 66.5), V(22.0, 4.0, 67.0), V(22.45, 2.6, 67.25), V(22.47, 1.4, 67.3)], r); r_ = r_ + q
    q, B = dur([V(17.6, 12.2, 70.9), V(17.6, 12.2, 67.7), V(17.65, 11.9, 66.95), V(17.95, 10.8, 66.60), V(18.4, 9.3, 66.80), V(18.75, 8.3, 67.05), V(20.4, 5.72, 67.5), V(21.35, 3.62, 67.7), V(21.5, 2.4, 67.72), V(21.5, 1.4, 67.72)], r); r_ = r_ + q
    n_ = n_ + manchon(B, .05, 3.55, .60, "gaine_noire", 22, .05)
    K_ = [V(18.3, 10.7, 70.9), V(18.75, 10.25, 69.5), V(19.45, 9.2, 68.3), V(20.0, 7.7, 67.45)]                              # cable noir : il descend de la cloison derriere le bras inferieur, puis se couche dans le creux des deux gaines, cote exterieur
    for y in (6.3, 5.5, 4.7, 3.9, 3.2, 2.5, 1.9, 1.4):
        a, b = (X[int(np.argmin(np.abs(X[:, 1] - y) + 9 * (X[:, 0] < 18.9)))] for X in (A, B)); t = norme(np.array([.62, -.78, 0]) if y > 3 else np.array([.1, -1.0, 0])); e = b - a; n = norme(np.cross(t, e)); n = n if n @ np.array([1, .5, 0]) > 0 else -n
        K_.append((a + b) / 2 + n * math.sqrt(max(.02, (r + .25) ** 2 - float(e @ e) / 4)))
    q, C = dur(K_, .21, "gaine_noire", .5, 12); h = h + q
    lien(C, V(20.8, 5.5, 67.05), .245, (1, .3, .2)); lien(A, V(20.5, 6.0, 66.5), r + .015, (.6, .3, .8)); lien(B, V(18.4, 9.3, 66.8), r + .015, (.9, .2, .5))
    a, b, c_ = (au_long(X, _pres(X, Y)) for X, Y in ((A, V(22.0, 4.0, 67.0)), (B, V(21.35, 3.62, 67.7)), (C, V(22.0, 3.7, 67.4)))); m = (a[0] + b[0]) / 2; t = norme(a[1] + b[1]); M = repere(m, t, a[0] - b[0]); I = np.linalg.inv(M); k = [((I @ np.array([*q[0], 1]))[:2], w) for q, w in ((a, r), (b, r), (c_, .23))]; c = lambda e: enveloppe([(*q, w + e) for q, w in k], 16)      # collier commun, coussin noir et feuillard inox
    n_ = n_ + extrusion(c(.09), -.32, .32, [c(.0)], "gaine_noire").T(M) + extrusion(c(.12), -.13, .13, [c(.08)], "inox").T(M)
    # cables de puissance du demarreur, sous gaine rouge
    for pts, k, r2 in (([V(13.2, 14.4, 70.9), V(13.1, 14.45, 68.4), V(12.95, 14.35, 67.1), V(12.75, 14.2, 66.1), V(12.5, 13.8, 65.35), V(12.2, 13.2, 65.0), V(11.9, 12.55, 64.85), V(11.2, 11.7, 64.65), V(10.3, 10.6, 64.6), V(9.6, 9.0, 64.9), V(9.0, 7.2, 65.6), V(8.3, 5.9, 66.0), V(7.7, 5.1, 66.1)], V(11.9, 12.55, 64.85), .245),
                       ([V(14.3, 13.9, 70.9), V(14.2, 13.92, 68.4), V(14.05, 13.75, 67.4), V(13.85, 13.45, 66.6), V(13.55, 12.95, 65.95), V(13.2, 12.35, 65.5), V(12.9, 11.95, 65.3), V(12.2, 11.1, 65.25), V(11.3, 9.8, 65.4), V(10.5, 8.0, 66.1), V(9.5, 6.0, 67.0), V(8.0, 4.4, 67.4)], V(12.9, 11.95, 65.3), .245)):
        P = allege(souple(pts, .55), 6.0); d = _pres(P, k); i = int(np.searchsorted(longueur(P), d)); a, _ = au_long(P, d); r_ = r_ + balaye(np.vstack([P[:i], a]), r2, 14, f, lg=10.5); h = h + balaye(np.vstack([a, P[i:]]), .15, 10, "gaine_noire") + manchon(P, d - .35, d + .45, r2 + .015, "gaine_noire", 14, .03)      # gaine rouge pres de la cloison, cable noir nu ensuite
        for e in (3.4, d - 1.3):
            a, t = au_long(P, e); n_ = n_ + ligature(a, t, r2 + .02, (.4, 1, 0))
    # durites roses du circuit de climatisation, sur le dessus, sous la poutre
    for pts, dd in (([V(7.0, 12.50, 58.80), V(6.98, 13.20, 58.72), V(6.85, 13.62, 58.45), V(6.6, 13.81, 58.03), V(6.3, 13.82, 57.55), V(5.9, 13.70, 57.12), V(5.2, 13.42, 56.75), V(3.8, 12.95, 56.55), V(1.8, 12.5, 56.7), V(-.2, 12.2, 57.5), V(-1.7, 12.0, 59.2), V(-2.1, 11.95, 61.5), V(-2.1, 12.0, 70.9)], (.55, 2.05, 6.0, 12.5)),
                    ([V(6.72, 12.95, 57.55), V(6.62, 13.28, 57.15), V(6.5, 13.24, 56.45), V(6.3, 13.08, 55.6), V(5.7, 12.95, 54.95), V(4.4, 12.88, 54.62), V(2.4, 12.72, 54.55), V(.2, 12.52, 54.9), V(-1.7, 12.32, 56.0), V(-3.0, 12.12, 57.9), V(-3.4, 12.0, 60.6), V(-3.4, 12.0, 70.9)], (.95, 2.0, 6.5, 13.0))):
        q, P = dur(pts, .37, "manchon_rose", .55); r_ = r_ + q
        for i, d in enumerate(dd):
            a, t = au_long(P, d); r_ = r_ + tube(-.13, .13, .36, .405, 16, "inox" if i == 0 else "cable_blanc", .01).T(repere(a, t)); n_ = n_ + (ligature(*au_long(P, d + .35), .385, (.5, 1, 0)) if i in (1, 2) else Piece())
    # carburant : cloison vers rechauffeur, et huile vers le radiateur
    q, _ = dur([V(-6.2, -8.6, 70.9), V(-6.0, -8.6, 66.5), V(-4.4, -7.9, 63.8), V(-4.0, -7.75, 62.4)], .46); r_ = r_ + q
    (u1, _), (u2, _) = raccords_radiateur()                                                                                  # les deux tuyaux d'huile passent au-dessus des pattes de la jambe de train
    q, P1 = dur([np.array(pe(4.58, -8.8, 64.25)), V(4.45, -10.5, 63.9), V(5.3, -12.2, 62.6), V(7.4, -13.3, 60.6), V(9.7, -14.0, 58.0), V(11.2, -15.3, 55.6), V(12.35, -16.95, 53.7), u1], .52); r_ = r_ + q
    q, P2_ = dur([V(-.6, -8.6, 59.6), V(.6, -10.0, 60.8), V(2.1, -11.4, 60.4), V(3.8, -12.4, 59.6), V(6.6, -13.4, 57.7), V(9.2, -14.1, 55.6), V(11.1, -15.3, 53.5), V(12.35, -16.95, 52.0), u2], .52); r_ = r_ + q
    for X_ in (6.4, 9.6):                                                                                                   # colliers doubles entre les deux tuyaux
        (a, t1), (b, t2) = (au_long(X, float(np.interp(X_, np.maximum.accumulate(X[:, 0]), longueur(X)))) for X in (P1, P2_)); e_ = float(np.linalg.norm(b - a)) / 2 - .58
        n_ = n_ + collier(a, t1, .52, b - a, "gaine_noire", l=.5, lp=max(.30, e_), ep=.10, vis=False) + collier(b, t2, .52, a - b, "gaine_noire", l=.5, lp=max(.30, e_), ep=.10, vis=False) + ecrou(.19, tige_=.12).T(repere((a + b) / 2, np.cross(t1, b - a)))
    # gaine annelee noire : air de refroidissement de l'alternateur, pris au flanc du capot avant
    g = annelee([V(15.65, -4.6, 26.5), V(15.9, -2.6, 27.35), V(16.5, .2, 28.85), V(16.6, 2.2, 31.0), V(15.4, 2.7, 33.2), V(14.05, 2.1, 35.2), V(13.5, 1.07, 37.6), V(13.35, 3.0, 41.2), V(12.75, 4.25, 46.2), V(13.9, 4.45, 50.4), V(13.55, 4.70, 52.7), V(13.35, 5.0, 54.0)], .90, .43, .10, 18, "gaine_noire", .5)
    g = g + _embase(V(15.63, -4.85, 26.4), (0, 1, .35), .88, "alu_brut") + feuillard(V(13.35, 5.0, 53.98), (0, 0, 1), .92, .34, "inox", (.8, .5, 0))
    # grosse gaine annelee grise : ventilation du caisson ; elle remonte derriere la jambe verte
    g = g + annelee([V(16.55, -13.05, 27.35), V(15.4, -13.4, 29.3), V(14.4, -13.7, 34.0), V(14.2, -13.7, 40.0), V(14.6, -13.4, 46.0), V(15.7, -13.2, 49.8), V(17.4, -12.6, 51.8), V(19.1, -11.4, 52.5), V(19.85, -9.5, 52.9), V(19.95, -7.6, 53.0), V(19.95, -5.8, 53.35), V(19.95, -4.45, 54.1), V(19.95, -3.95, 55.0)], .785, .34, .085, 18, "tuyau_annele", .5) + _embase(V(16.82, -13.0, 27.2), (-.95, -.1, -.3), .785, "alu_brut")
    # gaine annelee argentee : elle passe entre la jambe verte et le tube de derivation
    g = g + annelee([V(16.9, -7.7, 37.6), V(17.5, -7.4, 39.8), V(18.2, -7.0, 42.5), V(18.75, -6.5, 45.7), V(18.8, -5.75, 48.6), V(18.74, -5.0, 50.7), V(18.45, -4.6, 52.6), V(18.25, -4.45, 54.0), V(18.25, -4.45, 55.0)], .45, .26, .055, 14, "alu_brut", .5)
    g = g + revolution([(-.02, .72), (.10, .72), (.13, .50), (.6, .48), (.6, .40)], 20, "alu_brut").T(repere(V(16.75, -7.76, 37.1), (-.2, -.1, -.98)))
    # faisceaux tresses verts : du connecteur de l'actionneur a la cloison, par le dessus du bras superieur ; une branche descend vers le bas de la cloison
    vt = "gaine_verte"; Q = _q2(); a0 = _l(Q, .62, 5.83, .55); G = [a0, V(18.46, 8.35, 50.0), V(17.69, 8.95, 51.9), V(16.35, 9.60, 53.4), V(16.85, 9.98, 56.2), V(18.1, 10.40, 60.4), V(18.80, 10.66, 62.7), V(18.65, 10.80, 63.9), V(17.8, 11.0, 64.65), V(16.7, 11.45, 65.0), V(15.6, 12.2, 65.4), V(15.0, 12.95, 66.05), V(14.92, 13.45, 66.9), V(15.0, 13.95, 68.2), V(15.25, 14.45, 70.9)]
    q, P = dur(G, .20, vt, .6, 12); h = h + q; d = _pres(P, V(16.7, 11.45, 65.0)); h = h + manchon(P, d - .55, d + .45, .222, "gaine_noire", 12, .02)
    q, P2 = dur([V(16.35, 9.60, 53.4), V(15.35, 9.5, 53.0), V(14.92, 8.7, 52.75), V(14.98, 7.7, 52.75), V(15.3, 6.6, 52.85), V(15.35, 5.4, 52.85), V(15.0, 3.9, 52.55), V(14.9, 1.8, 52.45), V(14.2, .2, 53.0), V(12.6, -.9, 53.9), V(11.2, -2.4, 55.2), V(10.75, -5.0, 57.0), V(10.7, -7.2, 60.0), V(10.7, -7.6, 64.0), V(10.7, -7.6, 70.9)], .19, vt, .6, 12); h = h + q
    for k in ((16.85, 9.98, 56.2), (17.45, 10.2, 58.3), (18.6, 10.6, 62.0)):
        lien(P, V(*k), .215, (0, 1, 0))
    lien(P2, V(15.3, 6.4, 52.85), .205, (1, 0, .3)); lien(P2, V(10.7, -7.5, 62.0), .205, (1, .2, 0))
    B_ = V(9.70, 9.80, 53.70); h = h + balaye(allege(souple([B_, B_ + np.array([.05, -.45, .02]), V(10.4, 9.0, 53.75), V(11.8, 8.9, 53.6), V(13.6, 9.2, 53.45), V(15.2, 9.6, 53.3), V(16.35, 9.60, 53.4)], .45), 6), .13, 10, vt)
    # cable de la vanne carree vers le faisceau de l'actionneur ; cable de la sonde jusqu'au bras inferieur
    q = _l(_q1(), .30, 2.78, 2.20); h = h + balaye(allege(souple([q, q + N1 * .55, V(17.05, 6.75, 39.4), V(16.55, 7.15, 42.6), V(15.75, 8.1, 46.2), V(15.35, 9.0, 48.7), V(15.6, 9.45, 51.3), V(16.2, 9.58, 53.1)], .5), 6), .115, 8, "gaine_noire")
    h = h + balaye(allege(souple([V(16.98, -3.93, 45.40), V(16.35, -3.25, 46.3), V(15.5, -2.1, 46.6), V(14.80, -1.10, 45.7), V(14.52, -1.12, 44.2), V(14.0, -1.75, 42.4), V(13.3, -2.62, 40.8), V(12.4, -3.28, 39.4), V(11.35, -3.45, 38.0), V(10.6, -3.3, 36.8)], .5), 6), .08, 7, "gaine_noire")
    # nappe du bas : conduit creme a bouche ouverte, trois tresses, gros tube vert a rubans ; elle file sous le caisson jusqu'a la cloison
    N_ = [V(13.45, -4.45, 40.75), V(13.5, -5.05, 42.1), V(13.7, -5.8, 43.7), V(14.1, -6.7, 45.6), V(14.9, -7.75, 47.9), V(16.1, -9.4, 50.3), V(17.5, -10.6, 53.2), V(18.8, -10.9, 57.5), V(19.1, -10.9, 64.0), V(19.3, -11.35, 68.0), V(19.3, -11.9, 70.9)]
    P = allege(souple(N_, .7), 6.0); L = longueur(P); a, t = P[0], norme(P[1] - P[0]); h = h + balaye(P, np.interp(L, [0, .5, 1.0], [.66, .62, .50]), 18, "mastic_creme", lg=10.5, bouts=False) + (revolution([(.10, .58), (-.02, .60), (-.05, .655), (-.02, .70), (.12, .70), (.16, .66)], 28, "mastic_creme", seuil=60) + tige(.55, .57, .60, 20, "interieur_noir", 0)).T(repere(a, t))
    for dx, dy, rr, fin in ((-.10, -.87, .17, "tresse_metal"), (-.47, -.79, .17, "tresse_metal"), (-.78, -.48, .15, "gaine_noire")):
        W_ = [V(12.5 + dx, -6.4 + dy * .5, 36.7), V(12.75 + dx, -5.15 + dy * .6, 37.4), V(13.05 + dx * .6, -4.35 + dy * .6, 38.5), V(13.3 + dx * .8, -4.5 + dy * .95, 39.8)] + [np.array(z) + np.array([dx, dy, 0]) for z in N_[1:-2]] + [V(18.1 + dx * .55, -12.0 + dy * .5, 68.4), V(18.1 + dx * .55, -12.1 + dy * .5, 70.9)]; q, X = dur(W_, rr, fin, .7, 10); h = h + q
    q, X = dur([V(13.0, -6.55, 38.6), V(13.35, -6.75, 41.0), V(13.5, -7.25, 43.6), V(13.6, -8.4, 46.0), V(13.7, -9.9, 48.5), V(14.0, -11.3, 51.5), V(14.6, -12.15, 55.0), V(15.0, -12.4, 58.5), V(15.0, -12.4, 70.9)], .50, "primaire_vert", .8, 16); h = h + q + revolution([(-.12, .30), (-.10, .56), (.35, .56), (.38, .50)], 20, "nickel", seuil=40).T(repere(X[0], X[1] - X[0]))
    for d, l, fin in ((3.35, .85, "ruban_brun"), (5.6, 1.5, "manchon_rouge"), (9.5, .8, "ruban_brun")):
        h = h + manchon(X, d, d + l, .515, fin, 18, .01)
    for q in (N_[4], N_[8]):
        d = _pres(P, q); a, t = au_long(P, d); M = repere(a, t, (0, 1, 0)); I = np.linalg.inv(M); k = [(0, 0, .50)] + [(*(I @ np.array([*(a + np.array([dx, dy, 0])), 1]))[:2], w) for dx, dy, w in ((-.10, -.87, .19), (-.78, -.48, .17))]; c = lambda e: enveloppe([(x, y, w + e) for x, y, w in k], 14)
        n_ = n_ + extrusion(c(.11), -.34, .34, [c(.02)], "gaine_noire").T(M) + extrusion(c(.14), -.12, .12, [c(.10)], "inox").T(M)
    return r_, g, h, n_


def vanne_cloison():
    """Vanne noire verticale fixee a la cloison derriere le montant, sa plaque, son raccord a ressort, sa ferrure verte."""
    M = repere(V(17.3, 5.75, 67.95), (0, 1, 0), (0, 0, -1)); f = "noir_brillant"
    p = revolution([(-.35, 0), (-.35, .30), (-.30, .36), (-.02, .38), (0, .52), (.06, .62), (1.55, .62), (1.62, .55), (1.66, .40), (1.80, .38)], 28, f, seuil=35).T(M) + six_pans(.62, .28, fin="acier_sombre", z0=1.78, deux_faces=True).T(M) + six_pans(.42, .20, fin="bronze", z0=2.08, deux_faces=True).T(M)
    p = p + ressort_simple(M @ tra(0, 0, 2.28), .17, .03, 1.0, 7) + tige(2.25, 3.35, .075, 8, "inox").T(M) + revolution([(3.30, 0), (3.30, .16), (3.36, .20), (3.44, .20), (3.50, .13), (3.52, 0)], 16, "inox_poli").T(M)
    p = p + bloc(rect(1.15, .95, .10, 0, -.85), .60, .64, .01, "noir_satin").T(repere(M[:3, 3], (.88, 0, .47), (-.47, 0, .88)))
    # platine creme a l'arriere, ferrure verte vers la cloison
    p = p + boite((16.75, 16.86), (5.6, 8.9), (A_S - 69.2, A_S - 68.0), "boitier_beige", .02) + aux(bombee(.12, "visserie"), [(0, 0), (0, .85)], 0).T(repere(V(16.86, 7.3, 68.35), (1, 0, 0), (0, 0, 1)))
    c = adouci([(68.72, 5.6), (70.9, 4.9), (70.9, 9.0), (69.3, 8.2), (68.72, 7.4)], [.30, .05, .05, .5, .3]); p = p + bloc(c, 17.62, 17.72, .02, "primaire_vert").T(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, A_S], [0, 0, 0, 1.0]])) + boite((17.62, 18.5), (5.0, 8.9), (A_S - 70.94, A_S - 70.84), "primaire_vert", .02) + aux(ecrou(.17), [(0, -1.2), (0, 0), (0, 1.2)], 0).T(repere(V(18.15, 6.95, 70.84), (0, 0, 1), (1, 0, 0)))
    p = p + boite((16.86, 17.64), (6.35, 6.47), (A_S - 69.6, A_S - 68.45), "primaire_vert", .02)
    return p


def ressort_simple(M, R, r, h, tours):
    """Petit ressort helicoidal, axe z du repere M."""
    t = np.linspace(0, 2 * math.pi * tours, int(tours * 12) + 1); return balaye(np.array([(M @ np.array([R * math.cos(a), R * math.sin(a), r + (h - 2 * r) * a / t[-1], 1]))[:3] for a in t]), r, 6, "inox")


def boitiers_divers():
    """Boitier electronique dore derriere la poulie du compresseur, petit miroir de lecture du niveau d'huile."""
    M = repere(ps(.9, 10.95, 60.75), (0, 1, .05), (0, 0, -1)); p = bloc(rect(3.3, 3.0, .10), 0, 2.2, .05, "ruban_brun").T(M) + aux(chc(.13), [(-1.4, -1.25), (1.4, -1.25), (-1.4, 1.25), (1.4, 1.25)], 2.2).T(M)
    E = repere((M @ np.array([-1.05, -1.5, 1.62, 1]))[:3], (1, 0, 0), M[:3, 2]); p = p + bloc(rect(.92, .42, .02), 0, .02, .003, "interieur_noir").T(E) + somme([boite((-.42, .42), (y - .012, y + .012), (.015, .026), "peinture_blanche").T(E) for y in (-.15, -.07, .10, .16)])
    p = p + somme([boite((x - .22, x + .22), (10.78, 10.95), (A_S - 70.95, A_S - 62.2), "primaire_vert", .04) for x in (.1, 1.8)]) + aux(connecteur(.42, 1.0, "acier_usine", "gaine_noire", 18, .7), [(-.05, -.75), (-.05, .75)], 0).T(repere(ps(.9, 12.0, 62.38), (0, 0, -1), (0, 1, 0)))
    M = repere(ps(4.0, 13.86, 61.45), (.80, -.28, .53), (0, 1, 0)); c = adouci([(-1.0, -.62), (1.0, -1.08), (1.0, 1.08), (-1.0, .62)], [.42, .16, .16, .42])
    p = p + bloc(c, 0, .10, .02, "primaire_vert").T(M) + bloc(adouci([(-.60, -.50), (.50, -.76), (.50, .76), (-.60, .50)], .10), .09, .125, .01, "acier_poli").T(M) + aux(rivet(.09), [(.78, -.80), (.78, .80), (-.78, -.40), (-.78, .40)], .10).T(M)
    a = (M @ np.array([.95, 0, .02, 1]))[:3]; return p + balaye(coude([a, a + np.array([-.35, .12, -.15]), np.array(ps(2.75, float(K.hauteur(61.9)) - 1.25, 61.9))], .15), .10, 8, "primaire_vert")


# ================================================================== poutre centrale
def longeron():
    """Poutre superieure en omega, primaire vert : ames percees de trous oblongs, semelle, charnieres des deux portes."""
    f = "primaire_vert"; h = K.hauteur; p = Piece()
    a = math.atan2(float(h(69.0) - h(32.6)), 69.0 - 32.6); L = 36.4 / math.cos(a); o = np.array(ps(0, float(h(32.6)) - 1.25, 32.6)); M = repere(o, (0, math.cos(a), math.sin(a)), (0, math.sin(a), -math.cos(a)))      # x local = arriere, z local = haut
    trous = [rect(4.4, 2.0, 1.0, x, 0) for x in np.linspace(4.2, L - 4.2, 5)]; obl = [rect(2.75, .80, .40, x, .78) for x in (5.6, 12.1, 18.6, 25.1, 31.6)]
    p = p + extrusion([(0, -2.24), (L, -2.24), (L, 2.24), (0, 2.24)], .10, .18, trous, f).T(M)
    for c in (-1, 1):
        W = M @ np.array([[1, 0, 0, 0], [0, 0, c, c * 2.52], [0, 1, 0, 0], [0, 0, 0, 1.0]]); p = p + extrusion([(0, .30), (L, .30), (L, .78), (0, .78)], 0, .08, fin=f).T(W)                                   # ame verticale courte sous la charniere
        p = p + extrusion([(0, 0), (L, 0), (L, 1.56), (0, 1.56)], -.04, .04, obl, f).T(M @ np.array([[1, 0, 0, 0], [0, c * .783, c * .621, c * 1.35], [0, .621, -.783, -.62], [0, 0, 0, 1.0]]))      # face inclinee percee de lumieres ovales
        p = p + extrusion([(0, c * .88), (L, c * .88), (L, c * 1.38), (0, c * 1.38)], -.70, -.62, fin=f).T(M) + extrusion([(0, c * 2.50), (L, c * 2.50), (L, c * 3.30), (0, c * 3.30)], .69, .78, fin=f).T(M)
        p = p + somme([rivet(.10, "primaire_vert").T(M @ tra(x, c * 2.85, .78)) for x in np.arange(.8, L, 1.75)]) + somme([rivet(.10, "primaire_vert").T(W @ tra(x, .50, .08)) for x in np.arange(1.2, L, 1.75)])
        for x in np.arange(.3, L - .4, 1.0):                                                                                  # noeuds de charniere
            p = p + tige(0, .48, .085, 7, "alu_brut").T(M @ tra(x, c * 3.30, .76) @ rot("Y", 90))
    return p

# ================================================================== encadrement fixe (groupe FUSELAGE)
Y_SEUIL, X_SEUIL = -11.4, 19.5
S_RECEPT, DEMI_REC = (77.9, 91.25), 1.30                                              # receptacles des deux penes du pan oblique, demi-largeur de l'interruption de l'habillage [M] ho_pilote, dh_pilote
Y_CLAIR_AV, Y_CLAIR_AR = 2.6, 12.62                                                  # l'habillage est clair au-dessus, gris ardoise au-dessous [M]
# sections de l'habillage (e, d) : du bord de la bande rivetee (0) a l'arrondi (6) puis au retour sous la garniture de cabine (9) [M] largeurs relevees sur hahf_pilote, n330kt_XF, us_avant
HA = [(-.02, -.88), (-.05, -1.05), (-.08, -1.35), (-.06, -1.80), (.03, -2.15), (.18, -2.45), (.40, -2.66), (.70, -2.78), (1.10, -2.79), (1.15, -2.75)]                    # haut et pan oblique
HT = [(-.02, -.88), (-.05, -1.02), (-.05, -1.24), (.04, -1.50), (.33, -1.82), (.61, -2.12), (.85, -2.38), (1.03, -2.58), (1.12, -2.715), (1.15, -2.75)]                  # haut : linteau horizontal a y 27,70, comme le chant de la porte qui sort a l'horizontale ; crete de la porte relevee sur t980_pilote_z
HV = [(.09, -.88), (.15, -1.02), (.235, -1.24), (.35, -1.50), (.52, -1.82), (.69, -2.12), (.87, -2.38), (1.04, -2.58), (1.12, -2.715), (1.15, -2.75)]                  # coin haut arriere : degage du coin de la garniture, qui sort en montant [M] bande claire plus large sur hahf_pilote et n960dh_pilote
HB = [(-.02, -.88), (-.07, -1.10), (-.16, -1.60), (-.26, -2.20), (-.33, -2.75), (-.28, -3.12), (-.10, -3.34), (.22, -3.36), (.76, -3.06), (1.15, -2.75)]                  # montant avant, au-dessus des charnieres
HC = [(-.04, -2.10), (-.08, -2.20), (-.16, -2.45), (-.26, -2.75), (-.32, -3.05), (-.26, -3.30), (-.08, -3.46), (.24, -3.44), (.78, -3.10), (1.15, -2.75)]                  # montant avant, a la hauteur des charnieres
HR = [(-.12, -.60), (-.16, -.90), (-.24, -1.50), (-.34, -2.30), (-.45, -3.20), (-.56, -4.15), (-.60, -4.72), (-.44, -5.02), (.35, -4.40), (1.15, -2.75)]                  # montant arriere bas : large joue ou s'ouvre la grille du haut-parleur [M] hahf_pilote
HL = [(-.36, -1.10), (-.42, -1.25), (-.56, -1.60), (-.76, -2.10), (-.90, -2.60), (-.94, -2.95), (-.84, -3.20), (-.50, -3.34), (.40, -3.16), (1.15, -2.75)]                  # montant arriere, bas de la partie claire
HH = [(-.55, -1.86), (-.58, -1.98), (-.62, -2.20), (-.62, -2.55), (-.57, -2.90), (-.42, -3.16), (-.18, -3.30), (.16, -3.28), (.72, -3.02), (1.15, -2.75)]                  # montant arriere haut
HS = [(-.05, -.62), (-.10, -.80), (-.18, -1.20), (-.26, -1.80), (-.33, -2.45), (-.34, -2.90), (-.24, -3.18), (.02, -3.34), (.60, -3.12), (1.15, -2.75)]                    # aux deux bouts du seuil
CLES = [(12.0, HS), (15.5, HS), (21.0, HR), (41.0, HR), (44.6, HL), (46.4, HL), (49.0, HH), (56.6, HH), (59.6, HA), (59.81, HA), (60.42, HV), (62.1, HV), (63.6, HT), (71.0, HT), (74.5, HA), (95.0, HA), (99.0, HB), (102.0, HB), (104.9, HC), (117.6, HC), (120.4, HS), (134.0, HS)]


def habit(s):
    """section de l'habillage a l'abscisse s : (n, 10, 2)"""
    s = tr_(s); x = np.array([c[0] for c in CLES]); A = np.array([c[1] for c in CLES]); i = np.clip(np.searchsorted(x, s, side="right") - 1, 0, len(x) - 2); t = np.clip((s - x[i]) / (x[i + 1] - x[i]), 0, 1); t = (t * t * (3 - 2 * t))[:, None, None]; P = A[i] * (1 - t) + A[i + 1] * t; an, jo = lisse_(s, 22.0, 24.2) * (1 - lisse_(s, 28.9, 31.0)), lisse_(s, 14.5, 16.5) * (1 - lisse_(s, 24.0, 26.0))
    for k, a, b in ((3, .16, 0), (4, .21, .02), (5, .21, .12), (6, .16, .13), (7, .06, .08)): P[:, k, 0] += np.maximum(a * an, b * jo)          # joue creusee derriere l'anneau d'air, et en retrait en face du coin arriere bas de la garniture
    return P


def s_y(y, arriere):
    d = np.arange(20.0, 60.0, .05) if arriere else np.arange(97.0, 121.5, .05); return float(d[np.abs(K.point(au(d)[0])[:, 1] - y).argmin()])


def retour(P, y):
    """trois derniers points et dos : retour sous la garniture de cabine au-dessus de la tablette, bord replie au-dessous"""
    n = len(P); t = lisse_(y, 11.5, 12.5)[:, None]; P = P.copy(); p6 = P[:, 6]
    for i, (e, d) in ((7, (.16, .05)), (8, (.27, .16)), (9, (.30, .36))): P[:, i] = t * P[:, i] + (1 - t) * (p6 + (e, d))
    d1, d2, eb = F.COLLERETTE; u = np.ones((n, 1)); do = [t * (u * (eb, d1)) + (1 - t) * (P[:, 9] + (-.05, .10)), t * np.stack([np.clip(P[:, 7, 0] + .14, .74, 1.14), d1 + .16 * np.clip((P[:, 7, 0] - .72) / .3, 0, 1)], 1) + (1 - t) * (P[:, 8] + (-.10, .12)), t * (P[:, 5] + (.24, .30)) + (1 - t) * (P[:, 6] + (.10, .14)), P[:, 3] + (.09, .02), P[:, 0] + (.08, .02)]
    return np.concatenate([P, np.stack(do, 1)], 1)


def charn(n):
    """repere d'une charniere : colonnes p (vers l'arriere), t (axe, vers le haut), n (dehors) ; origine sur l'axe. zs(t) : hauteur de la peau."""
    c = TR.centre(n); t = TR.AXE; q = K.normale(K.de_points(c[None]))[0]; q = _n(q - (q @ t) * t); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(t, q), t, q, c; return M


def z_peau(M, p, t):
    """hauteur de la peau au-dessus du plan (p, t) de la charniere"""
    s = 0.0
    for _ in range(8): P = (M @ [p, t, s, 1])[:3]; q = K.de_points(P[None]); s += float((K.point(q)[0] - P) @ K.normale(q)[0] / (M[:3, 2] @ K.normale(q)[0]))
    return s


S_CH = [float(abscisse([(charn(n) @ [p, 0, .6, 1])[:3]])[0]) for n, p in (("HAUTE", 1.55), ("BASSE", 1.44))]                    # les deux charnieres sur le contour


def cadre():
    L = []; en = []
    for c in S_CH: en += [c - .545, c - .53, c + .53, c + .545]                                                              # entailles ou passent les bras
    s = pas_s(pas=3.4, tol=.02, plus=en, fin=.55); zc = pas_s(s_y(Y_CLAIR_AR, True), S_RECEPT[0] - DEMI_REC, pas=2.6, tol=.02, fin=.55); s = np.sort(np.r_[s[(s < zc[2] - .3) | (s > zc[-1] - .1)], zc[2:-1]])          # memes abscisses que l'habillage dans le coin : les deux surfaces, tres proches, ne se croisent pas
    h = ch(s); P0 = habit(s)[:, 0]; gc = .012 + .3 * np.maximum(P0[:, 0] + .02, 0); D0 = -.10 - 1.13 * h; bas = (s > BAS[0] + TOUR); ent = np.any([np.abs(s - c) < .535 for c in S_CH], 0); n = len(s); PR = np.zeros((n, 7, 2)); ha = np.where(ent, -.72, -.056)
    P0 = np.where(bas[:, None], (.06, -.62), P0)
    for i, (e, d) in enumerate(((.03, ha), (.025, np.minimum(D0, ha - .01)), (-.005, D0 - .44), (P0[:, 0] + gc, P0[:, 1] - .07), (P0[:, 0] + gc + .058, P0[:, 1] - .07), (.09, D0 - .44), (.09, ha))): PR[:, i, 0] = e; PR[:, i, 1] = d
    p = file_(s, PR, "gris_boitier", True)
    for c, (a, b) in zip(S_CH, ((1.30, 1.95), (1.55, 1.35))):                                                               # ferrure usinee de chaque charniere, plaquee sur la paroi : son bord fait un petit relief [M] n330kt_XF
        z = np.array([c - a, c - .56, c - .545, c + .545, c + .56, c + b]); z = np.sort(np.r_[z, (c - a + c - .56) / 2, (c + b + c + .56) / 2]); e2 = np.abs(z - c) < .55; u = np.where(e2, -.735, -.066); PR = np.zeros((len(z), 4, 2)); fo = -.80 - .02 * np.arange(len(z))
        for i, (e, d) in enumerate(((.045, u), (.002, u), (.002, fo), (.045, fo))): PR[:, i, 0] = e; PR[:, i, 1] = d
        p = p + file_(z, PR, "gris_boitier")
    for c in S_RECEPT:                                                                                                      # fond visible derriere les receptacles
        z = np.linspace(c - 1.6, c + 1.6, 4); p = p + file_(z, [(.10, -.84), (.10, -2.17), (.225, -2.42), (.425, -2.61), (.71, -2.73), (.71, -2.68), (.45, -2.565), (.27, -2.39), (.15, -2.15), (.15, -.84)], "gris_boitier")          # il suit l'habillage par derriere
    r = .075; riv = revolution([(-.012, r), (.030, r * .74), (.050, 0)], 6, "gris_boitier", seuil=80); M = []
    for s0, s1 in ((47.5, 57.2), (80.2, 90.2), (93.6, 118.6)):
        z = np.arange(s0, s1, .97); q = habit(z)[:, 0]; l = -.10 - 1.13 * ch(z) - .44; m = np.stack([(q[:, 0] + .012 - .005) / 2, (q[:, 1] - .07 + l) / 2 + .02], 1); M += [rep_chant(v, d, e)[:4, :4] @ rot("X", 180) for v, (e, d) in zip(z, m)]
    L.append(dict(p=p + T.seme(riv, M), nom="PP_CADRE", os_=FU, atlas="D", densite=.9, ouvert=1, eclate=(3, 0, 0), ref="[M] [P]", libelle="Encadrement de la porte : paroi de la baie peinte en gris ardoise, ferrures des charnières et bande de rivets à tête ronde au pas de 25 mm"))
    s = pas_s(pas=3.2, tol=.018, fin=.55); h = ch(s); D0 = -.10 - 1.13 * h; k = np.interp(s, [102.0, 106.0, 114.0, 118.0, 121.0], [1.0, .8, .7, .5, .62]); PR = np.zeros((len(s), 9, 2))
    for i, (e, d) in enumerate(((.05, 0), (-.11, -.03), (-.02, -.125), (-.11, -.185), (-.02, -.28), (-.11, -.335), (-.07, -.40), (-.02, -.45), (.05, -.45))): PR[:, i, 0] = np.where(e < 0, e * k, e); PR[:, i, 1] = D0 + d
    L.append(dict(p=X.lisse(file_(s, PR, "joint_caoutchouc", True), 50), nom="PP_CADRE_JOINT", os_=FU, atlas="D", densite=.9, eclate=(5, 0, 0), ref="[M] [P]", libelle="Joint noir à trois lèvres, sur tout le tour de la baie ; il passe derrière les charnières"))
    return L


def habillage():
    """Habillage des montants : clair en haut, gris ardoise en bas, puis fond sombre jusqu'a la garniture basse de la cabine."""
    L = []; s_ar, s_av = s_y(Y_CLAIR_AR, True), s_y(Y_CLAIR_AV, False); cl, gr, fo = Piece(), Piece(), Piece(); dz = DEMI_REC

    def bande(a, b, fin, pas=2.6): s = pas_s(a, b, pas=pas, tol=.02, fin=.55); return file_(s, retour(habit(s), K.point(au(s)[0])[:, 1]), fin)
    for a, b in ((s_ar, S_RECEPT[0] - dz), (S_RECEPT[0] + dz, S_RECEPT[1] - dz), (S_RECEPT[1] + dz, s_av)): cl = cl + bande(a, b, "garniture_claire")
    for a, b in ((S0, s_ar - .03), (s_av + .03, TOUR + BAS[0])): gr = gr + bande(a, b, "gris_boitier", 3.4)
    L.append(dict(p=X.lisse(cl, 45), nom="PP_HABILLAGE_CLAIR", os_=FU, atlas="C", densite=.9, eclate=(-6, 0, 0), ref="[M] [P]", libelle="Habillage clair des montants et du haut de la baie, interrompu au droit des deux gâches"))
    yh = F.Y_TABLETTE + .15; xi = F.X_BAS
    for a, b in ((S0, s_y(yh, True)), (s_y(yh, False), TOUR + BAS[0])):
        s = pas_s(a, b, pas=3.8, tol=.03, fin=.7); q, w, _ = au(s); P = K.point(q); D = K.point(q + .1 * w) - P; D[:, 0] = 0; D /= np.linalg.norm(D, axis=1, keepdims=True); p6 = habit(s)[:, 6]; e0 = p6[:, 0] + .13; A = K.point(q + e0[:, None] * w, p6[:, 1] + .22); V = []
        for de, x in ((0, None), (0, xi - .15), (1.15, xi - .15), (1.15, xi - .01), (.10, xi - .01), (.10, None)):
            v = A + D * ((1.15 - e0) if de == 1.15 else np.full(len(s), de))[:, None]; v[:, 0] = A[:, 0] if x is None else x; V.append(v)
        fo = fo + coque(np.stack(V, 1), "garniture_noire")
    L.append(dict(p=X.lisse(gr + fo, 45), nom="PP_HABILLAGE_GRIS", os_=FU, atlas="C", densite=.8, eclate=(-6, 0, 0), ref="[M] [P] ; joue sombre [E]", libelle="Habillage gris ardoise du bas des deux montants, et joue sombre jusqu'à la garniture basse de la cabine"))
    return L


def seuil():
    """Seuil plat, tole nue, qui recoit le marchepied ; bord releve sous le joint, nez vers la cabine."""
    s = np.linspace(TOUR + BAS[0] - .22, TOUR + BAS[1] + .22, 12); q, w, _ = au(s, .02); P = K.point(q, -.30); a = P[:, 2]; xe = P[:, 0]; n = len(a); y = Y_SEUIL; V = []
    for x, z in ((xe, y), (X_SEUIL + .06, y), (X_SEUIL, y - .06), (X_SEUIL, y - .34), (X_SEUIL + .06, y - .34), (X_SEUIL + .06, y - .10), (xe, y - .05)): V.append(np.stack([np.broadcast_to(x, n), np.full(n, z), a], 1))
    p = coque(np.stack(V, 1), "alu_brosse"); V = []
    for x, z in ((X_SEUIL - .01, y - .12), (F.X_BAS - .15, y - .12), (F.X_BAS - .15, y - .95), (F.X_BAS - .01, y - .95), (F.X_BAS - .01, y - .20), (X_SEUIL - .01, y - .20)): V.append(np.stack([np.full(n, x), np.full(n, z), a], 1))
    p = p + coque(np.stack(V, 1), "gris_boitier"); return [dict(p=p, nom="PP_SEUIL", os_=FU, atlas="D", densite=1.0, eclate=(2, -6, 0), ref="[R] [M]", libelle="Seuil plat de la porte pilote, en tôle nue, sur lequel est posé le marchepied")]

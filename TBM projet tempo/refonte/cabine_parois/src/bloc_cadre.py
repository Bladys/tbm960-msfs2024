def cadre_hublot(nom, fond=-F.GARNI):
    """encadrement d'un hublot en nappes : la tranche grise vue de dehors a travers la glace et le bord noir qui la suit ; les quatre gradins clairs derriere la vitre teintee ; le filet noir et le jonc qui bordent la vitre ; l'embrasure claire, profonde de 37 mm, qui rejoint la garniture point pour point a la profondeur fond et avec sa normale ; le corps de la commande de teinte (sa face est posee par `hublots`)"""
    k, c = F.contour(nom); _, C, R, v, Cf = _bords(nom); G = []; un = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9); cr = CREME if nom in ("F3", "R2") else "zp_lisse"          # F3 et R2 sont entoures par les garnitures de la porte et de l'issue : leur teinte est la leur
    for g, H, fi in ((bord_filet(nom)[1], TRANCHE_H, [GRIS]), (leger(k, courbe(c), .045, 5.0, plan=.014), GRADINS[:2], ["noir_mat"]), (leger(k, c, .045, 5.0, plan=.035), [(-.316, -.645)] + GRADINS[2:], ["zp_gradin", "zp_gradin_gris", "zp_gradin", "zp_gradin_gris"])):
        W = T._dehors(g); m = len(H); e = np.array([np.broadcast_to(q[0], len(g)) for q in H]); d = np.array([q[1] for q in H]); s = np.clip((-.52 - d) / (-.52 - GRADINS[-1][1]), 0, 1)
        P = k.point((g[None] + s[:, None, None] * v + e[..., None] * W[None]).reshape(-1, 2), np.repeat(d, len(g))).reshape(m, -1, 3); q = np.roll(P, -1, 1) - np.roll(P, 1, 1); N = np.array([[np.cross(q[i + z], P[i + 1] - P[i]) for z in (0, 1)] for i in range(m - 1)]); N *= np.sign(((P.mean((0, 1)) - P[-2]) * N[-1, 0]).sum())
        if m == 5: t = un(P[-1] - P[-2]); N = un(N); N[-1] = [.74 * N[-1, 0] - .67 * t, .74 * N[-1, 1] + .67 * t]                                  # le bourrelet parait rond
        G.append(nappe_boucle(P, N, T.longueur(g), 40 * len(G) + np.r_[0, np.cumsum(np.hypot(np.diff(e.mean(1)), np.diff(d)))], fi))
    # filet noir et jonc : contour plus serre que celui de l'embrasure, car il se decoupe sur la lumiere du verre
    g = leger(k, Cf, .0075, 3.4, plan=.0075); W = T._dehors(g); de = -k.normale(g)                                       # de : vers la cabine
    P = np.array([k.point(g + e * W, D_TEINTE + d) for e, d in JONC_H]); la = un(P[3] - P[0] - ((P[3] - P[0]) * de).sum(1, keepdims=True) * de); b = [un(np.cos(a) * de + np.sin(a) * la) for a in np.radians((-26, -70, 2, 62))]; G.append(nappe_boucle(P, np.array([[b[0], b[0]], [b[1], b[2]], [b[2], b[3]]]), T.longueur(g), np.array([500, 500.09, 500.18, 500.27]), ["joint_noir", "alu_brosse", "alu_brosse"])); W = T._dehors(C); L = T.longueur(C); autour = lambda P: np.roll(P, -1, 0) - np.roll(P, 1, 0)
    # embrasure : conge doux en bas et sur les cotes, soffite plat a arete vive en haut
    h = np.clip((F.cote(nom) * W[:, 0] - .35) / .50, 0, 1); h = (h * h * (3 - 2 * h))[:, None]; doux, vif = (np.array(q) for q in CONGE); C0 = C + E_CONGE * W; f = lambda x, z: k.point(C0 + x * (R - C0), D_CONGE + (fond - D_CONGE) * z[:, 0]); X_ = [doux[i, 0] * (1 - h) + vif[i, 0] * h for i in range(4)]; Z_ = [doux[i, 1] * (1 - h) + vif[i, 1] * h for i in range(4)]; P = np.array([f(x, z) for x, z in zip(X_, Z_)]); N = []
    for i, (dx, dz) in enumerate(((.30, 1.0), (.58, 1.0), (1.0, .62))):
        t = np.concatenate([dx * (1 - h) + h, dz * (1 - h) + h], 1); t = .02 * t / np.linalg.norm(t, axis=1, keepdims=True); N.append(np.cross(autour(P[i]), f(X_[i] + t[:, :1], Z_[i] + t[:, 1:]) - f(X_[i] - t[:, :1], Z_[i] - t[:, 1:])))
    N = np.array(N); N *= np.sign((N[2] * -k.normale(R)).sum()); N = np.concatenate([un(N), -k.normale(R)[None]]); G.append(nappe_boucle(P, np.stack([N[:-1], N[1:]], 1), L, 510 + 1.9 * np.array([0, .33, .72, 1.0]), [cr] * 3))
    # dos de la bordure : du dehors, on le voit dans le bord de la vitre teintee
    g = leger(k, C, .05, 5.0, plan=.05); w = T._dehors(g); P = np.array([k.point(g + e * w, D_TEINTE - .003) for e in (-.09, .20)]); q = np.broadcast_to(k.normale(g), P.shape); G.append(nappe_boucle(P, q[None], T.longueur(g), np.array([520, 520.3]), ["gris_boitier"]))
    return G + _corps_pave(nom)


def pave(nom):
    """commande de teinte au bas du hublot : plaque noire brillante en relief, trapeze a coins hauts tres arrondis, 98 mm a la base et 34 mm de haut [M] EB237652, N960MR. Rend (carte, contour, milieu du bord bas, sens du haut)"""
    k, C = bord_interieur(nom); s = 1 if F.cote(nom) > 0 else -1; b = np.array([s * (s * C[:, 0]).min(), .5 * (C[:, 1].min() + C[:, 1].max())]); q = T.arrondi([(1.90, .10), (1.42, 1.36), (-1.42, 1.36), (-1.90, .10)], [.0, .46, .46, .0], .16); return k, np.stack([b[0] + s * q[:, 1], b[1] + q[:, 0]], 1), b, s


def _corps_pave(nom):
    """flancs de la plaque et pied : une equerre arrondie qui s'avance de 8 mm sur le bas de l'embrasure [P] N960MR, page « dimmable windows » de Daher"""
    k, Q, b, s = pave(nom); Q = T.direct(Q); n = len(Q); w = T._dehors(Q); L = T.longueur(Q); P = np.array([k.point(Q, D_PAVE + .015), k.point(Q, D_TEINTE + .002)]); la = k.point(Q + .05 * w) - k.point(Q); la /= np.linalg.norm(la, axis=1, keepdims=True); G = [nappe_boucle(P, np.broadcast_to(la, P.shape)[None], L, np.array([530, 530.1]), ["ecran"])]
    S_ = [(.30, D_PAVE + .004, 0), (.205, D_PAVE - .006, 14), (.150, D_PAVE - .060, 48), (.115, D_PAVE - .250, 78), (.085, D_PAVE - .292, 40), (.020, D_PAVE - .300, 4), (-.075, D_PAVE - .296, 0)]; X_ = np.array([-1.90, 1.90]); V, NN = [], []                          # section du pied : (hauteur, profondeur, angle de la normale vers le haut)
    for y, d, a in S_:
        p = np.stack([np.full(2, b[0] + s * y), b[1] + X_ * (1 - .012 * max(0, y - .1) / .1)], 1); nu = -k.normale(p); up = k.point(p + [s * .05, 0]) - k.point(p); up -= (up * nu).sum(1, keepdims=True) * nu; up /= np.linalg.norm(up, axis=1, keepdims=True); V.append(k.point(p, d)); NN.append(np.cos(np.radians(a)) * nu + np.sin(np.radians(a)) * up)
    V, NN = np.array(V), np.array(NN); m = len(S_); H = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[:, 0], axis=0), axis=1))]; Fa, No, U = [], [], []
    for i in range(m - 1):
        f = [(2 * i, NN[i, 0], (0, H[i])), (2 * i + 1, NN[i, 1], (3.8, H[i])), (2 * i + 3, NN[i + 1, 1], (3.8, H[i + 1])), (2 * i + 2, NN[i + 1, 0], (0, H[i + 1]))]; q = np.cross(V[i, 1] - V[i, 0], V[i + 1, 1] - V[i, 0]); f = f if q @ (NN[i, 0] + NN[i + 1, 0]) > 0 else f[::-1]; Fa.append(tuple(x[0] for x in f)); No += [x[1] for x in f]; U += [(x[2][0], x[2][1] + 540) for x in f]
    VV = V.reshape(-1, 3); o = len(VV); fd = k.point(np.stack([np.full(2, b[0] - s * .075), b[1] + X_], 1), D_TEINTE); VV = np.concatenate([VV, fd])                              # joues du pied
    for j, sg in ((0, -1), (1, 1)):
        i = [2 * r + j for r in range(1, m)] + [o + j]; ax = (V[0, 1] - V[0, 0]) * sg; ax = ax / np.linalg.norm(ax); q = VV[i]; a = sum(np.cross(q[x] - q[0], q[x + 1] - q[0]) for x in range(1, len(q) - 1)); i = i if a @ ax > 0 else i[::-1]; Fa.append(tuple(i)); No += [ax] * len(i); c0 = VV[i[0]]; U += [(550 + 5 * j + float((VV[x] - c0)[2] * .3 + (VV[x] - c0)[0]), 540 + float((VV[x] - c0)[1])) for x in i]
    return G + [(VV, Fa, np.array(No), np.array(U, float), ["ecran"] * len(Fa))]


def etiquette_pave(nom, piece, k, b, s):
    """signes de la commande : moins, cinq points, plus, et CABIN dans son cadre ; dessines par dessins_fus_cabine_parois.py, poses sur la face en relief"""
    c = F.cote(nom); q = np.array([[b[0] + s * .665, b[1]]]); DECORS.append(dict(nom="teinte_" + nom.lower(), sur=piece, o=tuple(k.point(q, D_PAVE)[0]), n=tuple(-k.normale(q)[0]), x=(0, 0, c), l=2.62, h=.68, plat="mediane", libelle="Commande de teinte du hublot %s : moins, cinq points lumineux, plus, et CABIN pour tous les hublots" % nom, ref="[M] EB237652, [P] Daher"))

def _smaxv(d, g, r):
    """intersection arrondie de deux champs, rayon r donne point par point."""
    return np.minimum(-r, np.maximum(d, g)) + np.hypot(np.maximum(r + d, 0), np.maximum(r + g, 0))


def u_bande(x, y, a):
    """abscisse le long de la bande noire du bas, depuis son bord contre le rebord."""
    return (x - np.interp(a, _b0a, _b0t[:, 0])) * T_B[0] + (y - np.interp(a, _b0a, _b0t[:, 1])) * T_B[1]


_ey, _ea = np.linspace(-20.0, -6.0, 113), np.linspace(-243.0, -191.0, 417)


def _table_bord():
    """au pied (y, a) sur la peau : ecart e au bord de la porte (negatif dedans) et abscisse du point le plus proche du bord."""
    g, h = np.meshgrid(_ey, _ea, indexing="ij"); q = K.flanc(np.stack([h.ravel(), g.ravel()], 1), 1); E_, S_ = [], []
    for z in np.array_split(q, 60): v = z[:, None] - _cf[None]; d = np.linalg.norm(v, axis=2); j = np.argmin(d, 1); i = np.arange(len(z)); E_.append(np.sign((v[i, j] * _wf[j]).sum(1)) * d[i, j]); S_.append(_sf[j])
    return np.concatenate(E_).reshape(g.shape), np.concatenate(S_).reshape(g.shape)


_ET, _ST = _table_bord(); _MT, _MU = (np.interp(_ST, L, np.r_[v, v[:1]]) for v in (D_MUR, E_MUR)); _DXA = np.gradient(_TX, _ta, axis=1); _NXA = 1 / np.sqrt(1 + _dx ** 2 + _DXA ** 2)


def _bil(y, a, T_):
    """lecture lineaire des tables du bord bas."""
    p = np.clip((y - _ey[0]) / (_ey[1] - _ey[0]), 0, len(_ey) - 1.001); q = np.clip((a - _ea[0]) / (_ea[1] - _ea[0]), 0, len(_ea) - 1.001); i, j = p.astype(int), q.astype(int); u, v = p - i, q - j; return (T_[i, j] * (1 - u) + T_[i + 1, j] * u) * (1 - v) + (T_[i, j + 1] * (1 - u) + T_[i + 1, j + 1] * u) * v


def _pied(x, y, a):
    """pied sur la peau (y, a) et hauteur d d'un point proche du flanc."""
    yf, af = y, a
    for _ in range(3): k = x_peau(yf, af, _NXA); d = (x - x_peau(yf, af)) / k; yf, af = y + d * k * x_peau(yf, af, _dx), a + d * k * x_peau(yf, af, _DXA)
    return yf, af, d


A_FOND = [-239.0, -232.8, -227.0, -221.7, -217.0, -212.0, -207.7, -198.0], [.72, .72, .97, 1.06, 1.04, .91, .72, .72]      # profondeur du pied de la bande des crochets, sous la peau [M]
def champ_poutre(P):
    """structure noire du bas de la porte, d'une piece et sans jour : plage qui part du rebord, bande des crochets, coin avant arrondi, fond arriere, trois logements de crochets [M] F-HAHF, N960DH."""
    x, y, a = P.T; yf, af, d = _pied(x, y, a); e, m = _bil(yf, af, _ET), _bil(yf, af, _MT); w, u = w_bande(x, y, a), u_bande(x, y, a); k = np.clip((-e - .5) / 1.9, 0, 1)
    plage = .02 - m + np.maximum(np.interp(a, *A_FOND) - .72, 0) * k; mu = _bil(yf, af, _MU); pan = np.maximum.reduce([-plage - d, d + .12, e - np.minimum(mu, -.42) + .04, y + 9.9, np.where(a > -200.2, -9.0, u - 1.4)])
    corps = _smaxv(w, a - AF_AV, np.interp(u, [0, 2.9], [1.55, .14])); corps = _smax(corps, np.where(a < -230, e + .985, -9.0), r=.22); t = rampe(a, -199.5, -199.2); corps = np.maximum(corps, (u - 2.93) * (1 - t) + (y - np.interp(x, *_PIED) - .15) * t); corps = np.maximum(corps, d + .30)
    O = AXE(a); arc = np.hypot(18.585 - O[:, 0], -14.43 - O[:, 1]) + .10 - np.hypot(np.minimum(x, 18.64) - O[:, 0], y - O[:, 1]) - np.maximum(x - 18.64, 0) * 3; corps = np.maximum(corps, np.minimum(arc, -13.9 - y))      # rien au-dessus de l'arc que decrit le nez du plancher
    creux = np.min([np.abs(a - v) for v in A_CR], 0) - .585; creux = np.maximum(_smax(creux, np.abs(u - 1.22) - 1.08, r=.16), -w - .17); corps = _smax(corps, -creux, r=.05); return B._u2(corps, pan, .20)


def _soude(o, seuil=24.0):
    """normales des pieces moulees : les coins voisins d'un meme sommet dont les normales different de moins de `seuil` degres partagent leur moyenne ; les aretes vives restent nettes et le jeu ne recoit plus deux sommets la ou un seul suffit."""
    me = o.data; n = len(me.loops); v = np.empty(n, np.int64); me.loops.foreach_get("vertex_index", v); N = np.empty(3 * n, np.float32); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3).astype(float); c = math.cos(math.radians(seuil)); ordre = np.argsort(v, kind="stable"); b = np.r_[0, np.nonzero(np.diff(v[ordre]))[0] + 1, n]
    for i, j in zip(b[:-1], b[1:]):
        k = ordre[i:j]; libre = np.ones(len(k), bool)
        while libre.any():
            q = np.nonzero(libre)[0]; G_ = N[k[q]]; s = G_ @ G_.T > c; g = q[s[np.argmax(s.sum(1))]]; m = N[k[g]].sum(0); N[k[g]] = m / max(np.linalg.norm(m), 1e-9); libre[g] = False
    me.normals_split_custom_set(N.tolist()); me.update(); return o


def moule(f, lo, hi, nom, triangles, soude=24.0, **k):
    """B.coule, repris avec une grille un peu decalee si la surface passe pile par un noeud (triangle nul retire, arete ouverte)."""
    for i in range(8):
        o = B.coule(f, tuple(v - .0137 * i for v in lo), hi, nom, triangles=triangles, bavard=False, **k); v = np.empty(len(o.data.loops), np.int64); o.data.loops.foreach_get("vertex_index", v); v = v.reshape(-1, 3); e = np.sort(np.concatenate([v[:, [0, 1]], v[:, [1, 2]], v[:, [2, 0]]]), 1)
        if (np.unique(e[:, 0] * len(o.data.vertices) + e[:, 1], return_counts=True)[1] == 2).all(): break
        if i < 7: jette(o)
    return _soude(o, soude) if soude else o


def poutre():
    return moule(champ_poutre, (17.0, -19.6, -238.6), (25.2, -9.6, -196.2), "PC_POUTRE", 3000, fin="peinture_noire", pas=.08, vif=.012)


Z_JOUE = .74                                                     # demi-ecart des joues des gaches ; axe de 37 mm entre elles [M] faits 25, N330KT


def crochets():
    """les trois crochets, verrouilles : oeil sur l'axe, corps nickele epais qui s'affine, griffe en C autour du galet, pied poli plus large, attache doree a deux vis et ecrous dores en bout d'axe [M] F-HAHF, N960DH, figure 7.2.4."""
    ri, re = .425, .735; an = lambda t, r: (X_G + r * math.cos(math.radians(t)), Y_G + r * math.sin(math.radians(t))); oeil = [(.30 * math.cos(t), .30 * math.sin(t)) for t in np.radians(np.linspace(62, 268, 12))]
    dos = oeil + [(.30, -.275), (.62, -.235), (1.05, -.25), (1.40, -.315)] + [an(t, re) for t in (252, 262, 273, 284, 296)]; dedans_ = [an(t, ri) for t in (296, 283, 270, 257, 244, 231, 218, 205)] + [(1.545, .27), (1.515, .315), (1.40, .315), (1.365, .27), (1.32, .12), (1.20, .035), (1.02, .01), (.62, .01), (.42, .045), (.26, .16)]
    corps = bloc(dos + dedans_, -.54, .54, .045, "nickel", bas=.045); corps.v[:, 2] *= np.interp(corps.v[:, 0], [0, .5, 1.35, 1.6], [1.05, 1.05, .90, .94])      # plus large a l'oeil qu'a la griffe
    c = [an(t, re) for t in np.linspace(292, 362, 7)] + [an(368, re - .05), an(370, (ri + re) / 2), an(368, ri + .05)] + [an(t, ri) for t in np.linspace(362, 292, 7)]; pied = bloc(c, -.68, .68, .05, "inox_poli", bas=.05)
    lev = bloc(adouci([(1.345, .10), (1.55, .12), (1.55, .345), (1.375, .345)], [0, 0, .06, .07], 30), -.60, .60, .035, "inox_poli", bas=.035)
    att = bloc(adouci([(.30, .0), (1.02, -.02), (1.02, .085), (.40, .115)], [0, 0, .04, .05], 45), -.36, .36, .025, "cadmium_jaune", bas=.025); q = corps + pied + lev + att
    for z in (-.18, .18): q = q + G.bombee(.105, "cadmium_jaune", 12).T(tra(.72, .085, z) @ rot("X", -90))
    for sg in (1, -1): q = q + (revolution([(-.01, .13), (-.01, .24), (.035, .24), (.05, .225), (.05, .13)], 18, "cadmium_jaune", ferme=True) + bloc(cercle(0, 0, .185, 6), .045, .175, .035, "cadmium_jaune") + tige(.10, .225, .095, 12, "acier_nu", .025)).T(tra(0, 0, .775 * sg) @ rot("X", 0 if sg > 0 else 180))
    return lisse(somme([q.T(rep_crochet(a)[0]) for a in A_CR]), 34)


def supports_crochets():
    """deux oreilles noires epaisses par crochet, moulees sur la bande, et leur axe."""
    R = Piece()
    for a in A_CR:
        p = piv_crochet(a); w = float((p[:2] - b0(a)[0]) @ N_B); M_ = repere(p, _v, _dans_axe(T_B)); R = R + tige(-.78, .78, .10, 14, "acier_nu", .02).T(M_)
        for sg in (1, -1): R = R + bloc(adouci([(-.27, -w - .12), (.62, -w - .12), (.50, -w + .10), (.26, .10), (.10, .235), (-.12, .235), (-.25, .10)], [0, 0, .06, .14, .14, .14, .10], 30), -.062, .062, .022, "peinture_noire", bas=.022).T(M_ @ tra(0, 0, sg * .665))
    return lisse(R, 40)


def gaches():
    """trois gaches : un galet de bronze sur son axe entre deux joues noires epaisses, sur une embase noire d'une piece boulonnee sur la tole par quatre ecrous dores [M] faits 25, [P] N2PD, N330KT."""
    R = Piece(); z = Z_JOUE; rot_ = lambda sg: rot("X", 0 if sg > 0 else 180)
    galet = revolution([(-z + .02, .12), (-z + .02, .31), (-z + .13, .335), (-z + .16, R_GALET), (z - .16, R_GALET), (z - .13, .335), (z - .02, .31), (z - .02, .12)], 24, "bronze", ferme=True, fins=["caoutchouc_noir"] * 2 + ["bronze"] * 3 + ["caoutchouc_noir"] * 3)
    ecr = lambda r, f, l: revolution([(-.01, r * 1.22), (.03, r * 1.20), (.03, r * .8)], 14, f) + bloc(cercle(0, 0, r, 6), .028, .028 + .72 * r, .03, f) + revolution([(.72 * r, .52 * r), (l, .52 * r), (l + .02, .42 * r), (l + .02, 0)], 8, "acier_nu")
    for a in A_CR:
        M_, h = rep_gache(a); q = bloc(rect(1.08, 3.62, .20, 0, 0, 30), 0, .12, .04, "peinture_noire").T(tra(0, -h, 0) @ rot("X", -90)) + galet
        for sg in (1, -1):
            q = q + bloc(adouci([(-.50, 0), (.50, 0), (.42, h - .06), (.30, h + .22), (-.30, h + .22), (-.42, h - .06)], [0, 0, .20, .20, .20, .20], 30), -.095, .095, .035, "peinture_noire", bas=.035).T(tra(0, -h + .02, sg * (z + .095))) + ecr(.185, "visserie", .20).T(tra(0, 0, sg * (z + .185)) @ rot_(sg))
            for x in (-.32, .32): q = q + ecr(.20, "cadmium_jaune", .24).T(tra(x, -h + .115, sg * 1.44) @ rot("X", -90) @ rot("Z", 12 + 40 * x))
        R = R + q.T(M_)
    return lisse(R, 36)

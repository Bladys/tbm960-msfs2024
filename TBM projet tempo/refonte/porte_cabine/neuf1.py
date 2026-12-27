def _fin_contour(CB_, tol=.0075, mini=.40, maxi=2.6):
    """contour de la porte, arrondi (les coins du contour commun sont des lignes brisees) et dont le pas suit la courbure vue dans l'espace : fleche d'environ .2 mm dans les coins comme le long du flanc."""
    Q = np.vstack([CB_, CB_[:1]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; n = 4000; s = np.linspace(0, l[-1], n, endpoint=False); c = np.stack([np.interp(s, l, Q[:, i]) for i in (0, 1)], 1); h = l[-1] / n
    moy = lambda x, m: sum(np.roll(x, i, 0) for i in range(-m, m + 1)) / (2 * m + 1)
    for _ in range(2): c = moy(c, int(.21 / h))
    m = int(.55 / h); X = K.point(c); t = np.roll(X, -m, 0) - np.roll(X, m, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); k = np.linalg.norm(np.roll(t, -m, 0) - np.roll(t, m, 0), axis=1) / (2 * m * h)
    p = np.clip(np.sqrt(8 * tol / np.maximum(moy(k, m), 1e-5)), mini, maxi); p = np.minimum.reduce([np.roll(p, i) for i in range(-2 * m, 2 * m + 1, max(1, m // 2))]); u = np.r_[0, np.cumsum(h / moy(p, m))]; g = np.linspace(0, u[-1], int(math.ceil(u[-1])) + 1)[:-1]; v = np.interp(g, u, np.r_[s, l[-1]]) / h
    i = np.floor(v).astype(int); f = (v - i)[:, None]; return c[i % n] * (1 - f) + c[(i + 1) % n] * f


C = _fin_contour(CB)


def _place():
    """profondeur disponible derriere la tole au droit de l'escalier releve, le long du bord bas ; l'escalier ne descend pas sous y = -17,75."""
    D = np.linspace(.3, 1.6, 27); E3 = bord(L[:-1], 0, 0)[:, :3, 2]; out = np.full(len(C), 1.6)
    for i in np.nonzero((A < NICHE[0] + .5) & (A > NICHE[1] - .5) & (Y < 0))[0]:
        q = P0[i] - .45 * E3[i] - D[:, None] * N0[i]; ok = (q[:, 1] < -17.75) | (q[:, 0] > X_ESC(q[:, 1], np.clip(A[i], *NICHE[::-1])) + .03); out[i] = D[ok].max() if ok.any() else .3
    return out


PLACE = _place()
D_MUR = D_MUR * (1 - f_ba) - .70 * f_ba


def lisere():
    """filet clair de 2 mm au ras de la peau, tout le tour du chant [M] F-HAHF, N960DH, F-HTBM."""
    r = _recul(); return moul(section((-.34, -.046), (-.066 + r, -.046), (-.047 + r, -.062), (-.047 + r, -.120), (-.066 + r, -.136), (-.34, -.136)), "cadre_porte_gris")


R_JOINT, E_JT, D_JT = .20, -.262, -.335                          # joint tubulaire de la porte : 10 mm, sous le filet clair [M] deux photos porte ouverte


def joint_porte():
    """joint tubulaire gris moyen, finement perce, tout le tour de la porte : bande de la planche commune, un peu tournee vers le dedans d'ou on la regarde."""
    s = L[:-1]; r = _recul(); M_ = bord(s, E_JT + r, D_JT); t = math.radians(14); return RB.ruban(M_[:, :3, 3], math.cos(t) * M_[:, :3, 2] - math.sin(t) * M_[:, :3, 1], "joint_perfore", section=RB.demi_rond(R_JOINT, 8, 204.0), ferme=True)


def chant():
    """chant noir : fond du joint tubulaire, petite levre qui le retient, plage etroite, puis mur ou se logent les verins ; en bas la plage se prolonge par la bande des crochets."""
    m = E_MUR; d = np.minimum(D_MUR, -.70); r = _recul(); w = np.minimum(m, -.40); return moul(section((E_DOS, -.10), (-.30 + r, -.10), (-.30 + r, -.50), (-.185 + r, -.525), (-.165 + r, -.548), (-.165 + r, -.600), (-.205 + r, -.640), (w + .05, -.640), (w, -.690), (w, d + .05), (w - .05, d), (E_DOS, d)), "peinture_noire")

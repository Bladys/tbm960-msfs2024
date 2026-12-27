def _place():
    """profondeur disponible derriere la tole au droit de l'escalier releve, le long du bord bas ; l'escalier ne descend pas sous y = -17,75."""
    D = np.linspace(.3, 1.6, 27); E3 = bord(L[:-1], 0, 0)[:, :3, 2]; out = np.full(len(C), 1.6)
    for i in np.nonzero((A < NICHE[0] + .5) & (A > NICHE[1] - .5) & (Y < 0))[0]:
        q = P0[i] - .45 * E3[i] - D[:, None] * N0[i]; ok = (q[:, 1] < -17.75) | (q[:, 0] > X_ESC(q[:, 1], np.clip(A[i], *NICHE[::-1])) + .03); out[i] = D[ok].max() if ok.any() else .3
    return out


PLACE = _place()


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

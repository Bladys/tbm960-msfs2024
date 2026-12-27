def ligne(P, r=3.0, fin=JAUNE, n=3):
    """cordon droit ou ouvert, en écailles"""
    P = np.asarray(P, float); q = r * np.where(np.arange(len(P)) % 2, 1.0, .74); q[[0, -1]] *= .6; return balaye(P * m, q * m, n, fin)


def soudures():
    """cordons visibles : pieds de l'arceau avant, bouts du protège-roue, nez sur la chape, fourche sur chape, poignées sur les tubes du bac"""
    L = [selle((XL, G.ARCEAU_AV["a"]), 15.6, (XL, H_L, RT + .4), 14)]; g = np.linspace(0, 2 * math.pi, 14, endpoint=False); t = unit(V3(FIN_NEZ[0] - XL, 0, FIN_NEZ[2] - a_obl(H_N))); s = RT / abs(t[0]); L.append(np.stack([np.full(14, X_CH[1] + .6), H_N + np.minimum(RT * np.sin(g), 11.6), FIN_NEZ[2] - (X_CH[1] - FIN_NEZ[0]) * t[2] / abs(t[0]) + s * np.cos(g)], 1))      # ellipse du tube sur le flasque
    p = somme([cordon(q, 3.2) for q in L]); y = np.linspace(H_L - 12.5, H_L + 12.5, 5); e = unit(V3(293 - XL - 6, 0, -178)); n = V3(-e[2], 0, e[0]); o = V3(XL + 6, 0, 74) + e * 15; g = np.linspace(0, 2 * math.pi, 6, endpoint=False)
    for f in (1, -1): p = p + ligne([o + n * f * 3.6 + V3(0, h, 0) for h in y], 2.8)      # plat du protège-roue sur le tube
    for a in (-531.0, -405.0): h = H_S + 7.4 * np.sin(g); p = p + cordon(np.stack([X_S + np.sqrt(RT ** 2 - (h - H_S) ** 2), h, a + 7.4 * np.cos(g)], 1), 2.4)      # poignées
    return deux(p + ligne([(X_CH[1] - .2, h, 530.6) for h in np.linspace(134, 190, 8)], 2.8))

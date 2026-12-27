import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/outils")
from remplace import applique
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_saumon.py"
a = """# fenetre transparente en forme de cacahuete [M] N2PD et F-HAHF (EB237651) : les deux releves concordent a .1 in, sauf le bas cote fuselage, vu rasant (.6 in)
FEN = fin_([(235.36, -.25), (235.22, -.75), (235.20, -1.3), (235.27, -2.0), (235.42, -2.75), (235.78, -3.42), (236.42, -3.86), (237.3, -4.07), (238.3, -4.0), (239.3, -3.77), (240.5, -3.5), (241.4, -3.27), (241.85, -3.33), (242.15, -3.62), (242.5, -3.93), (242.9, -4.0), (243.35, -3.76), (243.85, -3.31), (244.35, -2.73), (244.8, -2.06), (245.15, -1.38), (245.37, -.78), (245.44, -.35),
            (245.38, .06), (245.15, .53), (244.65, 1.4), (243.85, 2.57), (242.85, 3.8), (241.98, 4.6), (241.4, 4.85), (241.03, 4.6), (240.77, 3.98), (240.42, 3.5), (239.75, 3.22), (238.6, 3.07), (237.2, 3.12), (236.0, 3.1), (235.32, 2.7), (235.05, 2.0), (235.12, 1.3), (235.38, .7), (235.46, .2)], 3, True)
"""
b = '''def boucle_lisse(K, n, part=.55):
    """courbe fermee tres lisse (spline cubique periodique) par les places K, rendue en n places : parts egales de longueur (1 - part) et de virage (part), mesures sur la peau"""
    K = np.asarray(K, float); m = len(K); i = np.arange(m); h = np.linalg.norm(np.roll(K, -1, 0) - K, axis=1); g = np.roll(h, 1); A = np.zeros((m, m)); A[i, i] = 2 * (h + g); A[i, (i + 1) % m] += h; A[i, i - 1] += g; D = (np.roll(K, -1, 0) - K) / h[:, None]; Z = np.linalg.solve(A, 6 * (D - np.roll(D, 1, 0)))
    s = np.r_[0, np.cumsum(h)]; x = np.arange(4000) * s[-1] / 4000; j = np.clip(np.searchsorted(s, x, "right") - 1, 0, m - 1); k = (j + 1) % m; t = (x - s[j])[:, None]; H = h[j][:, None]; Q = K[j] + t * (D[j] - H / 6 * (2 * Z[j] + Z[k])) + t ** 2 * Z[j] / 2 + t ** 3 * (Z[k] - Z[j]) / (6 * H)
    X = pt(Q[:, 0], Q[:, 1]); E = np.roll(X, -1, 0) - X; l = np.linalg.norm(E, axis=1); E /= l[:, None]; v = np.arccos(np.clip((E * np.roll(E, 1, 0)).sum(1), -1, 1)); v = np.convolve(np.r_[v[-20:], v, v[:20]], np.ones(41) / 41, "valid"); W = np.r_[0, np.cumsum((1 - part) * l / l.sum() + part * v / v.sum())]; y = np.interp(np.arange(n) * W[-1] / n, W, np.arange(4001)); f = np.floor(y).astype(int) % 4000; return Q[f] + (y - np.floor(y))[:, None] * (np.roll(Q, -1, 0) - Q)[f]


# fenetre transparente en forme de cacahuete, bouts en oeuf [M] bord releve point par point dans N2PD (83 px/in), N960DH (19) et F-HAHF (EB237651, 13), une seule courbe lisse au mieux des trois : ecart moyen .03 in dans N2PD et N960DH, .06 in dans F-HAHF, le plus grand .13 in (dessous cote fuselage, vu rasant).
# Rayons mesures sur la peau : 1,5 a 1,7 in au bout exterieur (arc de 1,2 a 3,2 in), 1,3 a 1,5 in au coin bas interieur
FEN = boucle_lisse([(235.264, -.298), (235.246, -.814), (235.205, -1.566), (235.297, -2.382), (235.629, -3.069), (236.135, -3.516), (236.781, -3.712), (237.632, -3.747), (238.578, -3.732), (239.557, -3.640), (240.648, -3.384), (241.365, -3.270), (241.932, -3.452), (242.446, -3.883), (243.044, -3.948), (243.708, -3.486), (244.441, -2.632), (244.994, -1.742), (245.304, -1.010), (245.406, -.477), (245.336, .018),
                    (245.117, .531), (244.774, 1.151), (244.195, 2.070), (243.495, 3.055), (242.667, 4.000), (241.807, 4.707), (241.241, 4.909), (240.879, 4.657), (240.622, 3.942), (240.342, 3.311), (239.872, 3.077), (239.158, 3.061), (238.353, 3.089), (237.604, 3.115), (236.767, 3.188), (236.070, 3.181), (235.581, 2.964), (235.277, 2.456), (235.145, 1.593), (235.189, .711), (235.242, .153)], 140)
'''
c = """    C = T.propre(T.direct(uvq(FEN)), .02); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([C, C[:1]]), axis=0), axis=1))]; x = lin(0, L[-1], 53)[:-1]; C = np.stack([np.interp(x, L, np.r_[C[:, i], C[0, i]]) for i in (0, 1)], 1); W = T._dehors(C, True); m = BOUT.normale(C)
"""
d = """    C = T.direct(uvq(FEN)); W = T._dehors(C, True); m = BOUT.normale(C)      # memes sommets que le bord du cadre : pas de jour entre les deux
"""
applique(F, [(a, b), (c, d)])

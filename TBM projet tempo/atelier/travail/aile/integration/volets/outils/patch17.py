# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/outils"); sys.dont_write_bytecode = True
from patch1 import patch
patch("mouv_aile_mecavolet.py", [
    # le conge du fond (2,4 mm) croisait celui d'en face dans ces passages etroits : faces du fond retournees
    ('(-198, 524), (-200.5, 512, 8), (-212, 506, 9), (-224, 512, 8), (-227, 531.7, 5)', '(-198, 524), (-200.5, 512.5, 8), (-212, 508.6, 9), (-223.6, 514.5, 8), (-227, 531.7, 5)'),
    ('("oreille", -296, 399, 5.5)', '("oreille", -293.5, 401, 5.5)'),
    ('arc(290, -11.8, -1.6, 3.4) + [(-1.0, 295.4, 5.0),', 'arc(290, -11.8, -2.6, 3.0) + [(-4.0, 296.0, 3.5),'),
])
patch("pieces_aile_volet.py", [
    ('for i in range(1, m - 1): f = (0, i, i + 1); X.face([an[3][k] for k in f]', 'for i in range(1, m - 1): f = (0, i + 1, i); X.face([an[3][k] for k in f]'),
])
patch("pieces_aile_mecavolet.py", [
    ('_DIR = [(math.sqrt(1 - ((i + .5) / 26) ** 2) * math.cos(2.39996 * i), math.sqrt(1 - ((i + .5) / 26) ** 2) * math.sin(2.39996 * i), (i + .5) / 26) for i in range(26)]', '_DIR = [(math.sqrt(1 - ((i + .5) / 64) ** 2) * math.cos(2.39996 * i), math.sqrt(1 - ((i + .5) / 64) ** 2) * math.sin(2.39996 * i), (i + .5) / 64) for i in range(64)]'),
    ('for s, h in ((-309, 552), (-296, 399)): p = p + bague("I"', 'for s, h in ((-309, 552), (-293.5, 401)): p = p + bague("I"'),
    ('("I", (-296, 399), FO.enveloppe([(-296, 399, 11.5),', '("I", (-293.5, 401), FO.enveloppe([(-293.5, 401, 11.5),'),
    # ferrures : le triangle courbe mordait le bord bas de l'ame
    ('ht = hb(0); q = max(-36 * f, bas(-20, -99) + 4.5); T1 = coins([(-54 * f, q, 5), (-33, 1, 5)] + (arcb(28, 186, 252, 4)[1:] + [(-3, -30 * f, 4), (-20, max(-35 * f, q), 6)] if q < -27 else arcb(28, 186, 180 + math.degrees(math.asin((-1.5 - q) / 28)), 3)[1:]), 30); T2 =',
     'ht = hb(0); B_ = sorted((z[0], z[1]) for z in C if z[1] < -8 and av + 20 < z[0] < ar - .5); q = lambda X: float(np.interp(X, *zip(*B_))) + 5.0; g_ = [z for z in arcb(28, 186, 268, 10) if z[1] > q(z[0]) + 1.4]; T1 = coins([(-54 * f, q(-54 * f), 5), (-33, 1, 5)] + g_[1:] + [(g_[-1][0] + 1.5, q(g_[-1][0] + 1.5), 2)], 30)      # bas parallele au bord de l\'ame, 5 mm de metal\n        T2 ='),
    # details remis : le budget est passe a 67 000
    ('    p = p + vert((-40, 12), (-52, 4), (65, 122), g, 0) + vert(', '        for a in (0, 180): p = p + blo([polaire(21, a + u) for u in (-32, -11, 11, 32)] + [polaire(10.5, a + u) for u in (32, -32)], 2.6, 13, .5, CR).T(F)\n    p = p + vert((-40, 12), (-52, 4), (65, 122), g, 0) + vert('),
    ('    p = p + plat([(38, 4), (62, 4), (66, 12), (66, 26), (60, 34), (38, 34)], -60, -53)', '    for x in (-33, 7): p = p + rev([(-.5, 0), (-.5, 4.2), (3.4, 4.2), (3.8, 3.6), (3.8, 0)], 8, "visserie").T(M @ FO.repere((x * K, 8 * K, 65.2 * K), (0, 0, 1)))\n    p = p + plat([(38, 4), (62, 4), (66, 12), (66, 26), (60, 34), (38, 34)], -60, -53)'),
    ('F = [(rond(3, ht - 23, 13.0, 14), None), (rond(-46 * f, 26, 11.0, 12), None),', 'F = [(rond(3, ht - 23, 13.0, 18), None), (rond(-46 * f, 26, 11.0, 16), None),'),
    ('(rond(-74 * f, -14 * f, 10.0, 10), None)', '(rond(-74 * f, -14 * f, 10.0, 14), None)'),
    ('rev([(.10, 8.2), (.95, 4.4)], 10, "cadmium_jaune")', 'rev([(.10, 8.2), (.95, 4.4)], 14, "cadmium_jaune")'),
    # carenages mobiles : une station au bord de fuite, sans quoi le bord haut quittait la peau 28 mm trop tot
    ('        s = JOINT["mobile"] + (fin_[None] - JOINT["mobile"]) * u[:, None];', '        ub = (s_bf(k) - 4 - JOINT["mobile"]) / (float(fin_[0]) - JOINT["mobile"]); u = np.sort(np.r_[u[(np.abs(u - ub) > .035) | (u > .99)], ub])\n        s = JOINT["mobile"] + (fin_[None] - JOINT["mobile"]) * u[:, None];'),
    ('g = np.clip((s - te + 10) / (sh_ - te + 10), 0, 1); hb = np.where(s > te - 10, float(h_peau(k, te - 10, tm)) * (1 - g) + hh * g, hb)', 'g = np.clip((s - te + 4) / (sh_ - te + 4), 0, 1); hb = np.where(s > te - 3.9, h_peau(k, 0 * s + te - 4, t) * (1 - g) + hh * g, hb)'),
    # nez des carenages fixes : la limite se prend avant d'abaisser la pointe (la face interieure traversait l'exterieure)
    ('J[:, 0, 1] = P[:, 0, 1]; J[:, -1, 1] = P[:, -1, 1]\n', 'J[:, 0, 1] = P[:, 0, 1]; J[:, -1, 1] = P[:, -1, 1]; lim = np.maximum(P[:, :1, 1], P[:, -1:, 1]) - .02\n'),
    ('J[..., 1] = np.minimum(J[..., 1], np.maximum(P[:, :1, 1], P[:, -1:, 1]) - .02); base = P.copy()', 'J[..., 1] = np.minimum(J[..., 1], lim); base = P.copy()'),
    ('p = p + somme([_cordon(P, j, sgn) for j, sgn in ((0, -1), (m - 1, 1))]).T(MR[k])', 'p = p + somme([_cordon(P if moitie == "fixe" else P[:-1], j, sgn) for j, sgn in ((0, -1), (m - 1, 1))]).T(MR[k])      # moitie mobile : jusqu\'au bord de fuite'),
    ('''    """mastic noir entre le bord haut d'un flanc et la peau : une bande, de la peau (a larg mm du bord) au flanc (haut mm plus bas)"""
    a, b = P[:, j], P[:, j + (1 if j == 0 else -1)]; l = np.linalg.norm(b - a, axis=1)[:, None]; H = a + [0, .2, sgn * larg]; B = a + (b - a) / np.maximum(l, 1e-6) * np.minimum(haut, .9 * l) + [0, 0, sgn * .2]; n = len(P); x = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))] * K; F, U = [], []
    for i in range(n - 1): F.append((i, i + 1, n + i + 1, n + i)[::-sgn]); U.append([(320 + 20 * sgn + x[q % n], .15 * (q >= n)) for q in F[-1]])
    return Piece().ajoute([tuple(v * K) for v in np.concatenate([H, B])], F, U, "joint_noir")
''', '''    """mastic noir entre le bord haut d'un flanc et la peau : la bande part de la peau (a larg mm du bord), puis epouse le flanc a .3 mm sur haut mm, quel que soit le nombre de facettes ; bouts fermes"""
    n = len(P); o = list(range(P.shape[1])) if j == 0 else list(range(P.shape[1] - 1, -1, -1)); a = P[:, j]; R = [a + [0, .2, sgn * larg], [], [], []]
    for i in range(n):
        q = P[i, o]; d = np.diff(q, axis=0); l = np.hypot(d[:, 1], d[:, 2]); z = l > 1e-3; q = np.concatenate([q[:1], q[1:][z]]); d, l = d[z], l[z]; c = np.r_[0, np.cumsum(l)]; v = sgn * np.stack([0 * l, d[:, 2], -d[:, 1]], 1) / l[:, None]
        for r, w in ((1, 0.0), (2, .5), (3, 1.0)): x = w * min(haut, .45 * c[-1]); f = min(int(np.searchsorted(c, x, side="right")) - 1, len(l) - 1); R[r].append(q[f] + (q[f + 1] - q[f]) * (x - c[f]) / l[f] + .3 * v[f])
    R = [np.array(r) for r in R]; x = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))] * K; F, U = [], []
    for r in range(3):
        for i in range(n - 1): F.append((r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i)[::-sgn]); U.append([(320 + 20 * sgn + x[q % n], .05 * (q // n)) for q in F[-1]])
    W = np.concatenate(R + [a[:1], a[-1:]])
    for e, i, g in ((0, 4 * n, -1), (n - 1, 4 * n + 1, 1)): f = (e, n + e, i); s = float(np.cross(W[f[1]] - W[f[0]], W[f[2]] - W[f[0]])[0]); F.append(f if s * g > 0 else f[::-1]); U.append([(360 + 20 * sgn + g + W[q][2] * K, W[q][1] * K) for q in F[-1]])
    return Piece().ajoute([tuple(v * K) for v in W], F, U, "joint_noir")
'''),
])

# -*- coding: utf-8 -*-
"""structure.py : tout ce qui est peint autour des platines dans les plans "bas" et "colonne", d'un flanc a l'autre : face avant du bas de planche, levre arrondie, retours de flanc, dessous, tole de fond des colonnes jusqu'a la casquette, et fonds noirs des joints."""
import math, sys
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"); sys.dont_write_bytecode = True
import numpy as np
from geo import Piece, somme, cercle, aire
from formes import rentre
from pieces import nappe
import repere as R, plan as PL, familles as F
from familles import tole

BAS, COL = R.PLANS["bas"], R.PLANS["colonne"]
N_BAS, N_COL = -.4, -1.5                                 # retrait de la peinture par rapport a la face des platines (mm)
X_BORD, Y_PLI = 490.75, 9.09                              # frontiere avec planche_centre : x = 19,32 po ; pli entre les deux plans
VP = (Y_PLI - 6.83) * 25.4 / BAS.v[1]                    # le meme pli dans le plan bas (mm)
vc = lambda y: (y - 13.52) * 25.4 / COL.v[1]             # y (pouces) -> v de la tole colonne (mm)
U0, V0, RL = 560.0, -69.0, 2.0                           # debut de l'arrondi : demi-largeur, bas ; rayon de la levre
Y_DOS, X_DOS = 3.62, 559.9                               # bas des retours sur la tole de fond (pouces, mm)
BANDE = (105.8, 108.4)                                   # au-dessus de la console, le dessous reste a y >= 4,24 (demande de console) ; il redescend au-dela
CONSOLE = 106.7                                          # demi-largeur de la console sous la planche (mm) [E]
CASQ = [(495, 18.14), (502, 18.02), (523, 17.37), (540, 16.62), (552, 15.74), (560, 14.63), (564, 13.52), (570, 12.54), (571, 11.64)]      # contact avec la casquette [M, planche_centre]
FLANC = 594.0                                            # bord exterieur sous la casquette (mm)
# bord bas ondule de la tole de fond, moitie gauche de l'avion, x et y en pouces [M : photos D et E ramenees sur le plan a = -114,05]
ONDE = [(23.0, 2.62), (22.1, 2.80), (21.3, 2.95), (20.4, 3.05), (19.0, 3.07), (15.4, 3.07), (14.8, 3.04), (14.2, 2.90), (13.75, 2.60), (13.35, 2.22), (13.08, 2.02), (12.85, 1.98), (12.35, 1.98), (12.12, 2.05), (11.85, 2.35), (11.5, 2.76), (11.1, 2.99), (10.6, 3.07), (8.2, 3.07), (7.0, 3.05), (6.4, 3.01), (5.9, 2.92), (5.4, 2.77), (4.9, 2.55), (4.5, 2.32), (CONSOLE / 25.4, 2.18)]


def lisse(Q, pas):
    """Courbe douce (Catmull-Rom) par les points Q, un point tous les pas mm environ."""
    Q = np.array(Q, float); out = []
    for i in range(len(Q) - 1):
        a, b, c, d = Q[max(i - 1, 0)], Q[i], Q[i + 1], Q[min(i + 2, len(Q) - 1)]; m = max(1, round(np.linalg.norm(c - b) / pas))
        for t in np.linspace(0, 1, m, endpoint=False): out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [tuple(Q[-1])]


def ouvertures(pl):
    """Contours des platines agrandis de 1,1 mm (joint noir), reunis."""
    J = {"bas": [[(72.3, -57.84), (84.1, -57.84), (84.1, 57.84), (72.3, 57.84)], [(-115.4, -57.84), (-107.9, -57.84), (-107.9, 57.84), (-115.4, 57.84)]], "colonne": []}[pl]      # entre les deux GTC, et entre PRESSURIZATION et le premier : un seul joint, sans dent de tole
    return [PL.coupe(c, 1e9) for c in PL.reunion([PL.decale(c, 1.1) for p, c in PL.T.values() if p == pl] + J) if aire(c) > 100]


def peinture_bas(out):
    """Morceaux peints de la face avant : le contour exterieur moins l'ouverture, ouverte vers le haut au-dessus des platines qui touchent le pli."""
    O = ouvertures("bas")[0]; E = [(a, b) for a, b in ((-551.6, -378.5), (-367.0, -271.0), (-186.3, -120.4), (274.7, 381.4), (392.8, 513.6))]; H = PL.reunion([O] + [[(a, 50.0), (b, 50.0), (b, 75.0), (a, 75.0)] for a, b in E]); H = [h for h in H if aire(h) > 0]; return PL.difference(out, H)


def sans_bord(p, n, ch):
    """Retire d'une tole la tranche de son contour exterieur (les n premiers points)."""
    k = n * 2; q = Piece(); q.v = p.v; q.f = p.f[k:]; q.uv = p.uv[k:]; q.m = p.m[k:]; from formes import propre; return propre(q)


def chemin(haut):
    """Points du debut de l'arrondi dans le plan bas, de haut gauche a haut droit en passant par le bas : (u, v), normale vers l'exterieur."""
    V = [VP, 60.5, 57.0, 52.0, 44.0, 32.0, 16.0, 0.0, -16.0, -32.0, -48.0, -60.0]; k = 3 if not haut else 10; r = 4.0; c = [(-U0, v, -1.0, 0.0) for v in V]
    for t in np.linspace(180, 270, k + 1): a = math.radians(t); c.append((-U0 + r + r * math.cos(a), V0 + r + r * math.sin(a), math.cos(a), math.sin(a)))
    X = [x for x in np.linspace(-U0 + 30, U0 - 30, 47 if not haut else 93) if abs(abs(x) - 107.1) > 8] + [-BANDE[1], -BANDE[0], BANDE[0], BANDE[1]]; c += [(u, V0, 0.0, -1.0) for u in sorted(X)]
    for t in np.linspace(270, 360, k + 1): a = math.radians(t); c.append((U0 - r + r * math.cos(a), V0 + r + r * math.sin(a), math.cos(a), math.sin(a)))
    return np.array(c + [(U0, v, 1.0, 0.0) for v in reversed(V)])


def face_bas(haut=False):
    """Face avant du bas de planche avec son ouverture, arrondi du bord, retours de flanc et dessous. Repere : plan bas, mm."""
    from formes import propre
    C = chemin(haut); ch = .45; out = [(u, v) for u, v, *_ in C]; p = Piece(); bord = {(round(u, 3), round(v, 3)) for u, v in out}
    for c in [c for c in peinture_bas(out) if aire(c) > 40]:
        c = [q for i, q in enumerate(c) if math.dist(q, c[i - 1]) > .05]; pli = lambda q: abs(q[1] - VP) < 1e-3; c = [q for a, b in zip(c, c[1:] + c[:1]) for q in (PL.morceaux(a, b) if pli(a) and pli(b) else [a])]; n = len(c); vif = [((round(a[0], 3), round(a[1], 3)) in bord and (round(b[0], 3), round(b[1], 3)) in bord) or (abs(a[1] - VP) < 1e-3 and abs(b[1] - VP) < 1e-3) for a, b in zip(c, c[1:] + c[:1])]      # aretes du contour exterieur : pas de chanfrein
        d, w = [], []
        for i in range(n):                               # aretes chanfreinees partagees en morceaux de 22 mm ; celles du contour gardent les points de la levre
            a, b = c[i], c[(i + 1) % n]; q = [a] if vif[i] else PL.morceaux(a, b); d += q; w += [vif[i]] * len(q)
        c, vif = d, w; p = p + chanfreinee(c, vif, 2.0, ch, 34 if not haut else 17, "planche", N_BAS, haut)
    # peau : du bord de la face jusqu'a la tole de fond
    m = 3 if not haut else 9; th = np.linspace(0, math.pi / 2, m); G = []; dos = []
    for u, v, *_ in C:
        yb = Y_PLI + (v - VP) * (Y_PLI - Y_DOS) / (VP - V0) if v > V0 + 1e-6 or abs(u) > BANDE[0] + 1e-6 else 4.33; D = COL.p(u * X_DOS / U0, vc(yb), N_COL - .15); dos.append(BAS.uv(D))
    dos = np.array(dos); dos[:, 2] = np.minimum(dos[:, 2], N_BAS - .08); prof = np.abs(dos[:, 2] - N_BAS); rr = np.minimum(RL, prof * .42)
    for t in th: G.append(np.c_[C[:, 0] + C[:, 2] * rr * math.sin(t), C[:, 1] + C[:, 3] * rr * math.sin(t), N_BAS - rr * (1 - math.cos(t))])
    G.append(dos); G = np.array(G)[:, ::-1]; return p + nappe(G, "planche")


def chanfreinee(c, vif, e, ch, pas, fin, z, haut):
    """Tole dont les aretes marquees vif restent au contour (la suite de la surface y est soudee) ; les autres sont chanfreinees avec une tranche de e."""
    from formes import propre
    P = np.array(c, float); n = len(P); d = np.roll(P, -1, 0) - P; d /= np.linalg.norm(d, axis=1)[:, None]; nn = np.stack([-d[:, 1], d[:, 0]], 1); w = np.array([0.0 if v else 1.0 for v in vif]); I = []
    for i in range(n):                                   # retrait de chaque sommet : intersection des deux aretes decalees
        a, b = i - 1, i; na, nb, wa, wb = nn[a], nn[b], w[a], w[b]; M = np.array([na, nb])
        if abs(np.linalg.det(M)) < .12: q = P[i] + (na + nb) / np.linalg.norm(na + nb) * ch * max(wa, wb) if wa == wb else P[i] + nb * ch * (wa + wb) / 2 * 0
        else: q = P[i] + np.linalg.solve(M, np.array([wa, wb]) * ch)
        dq = q - P[i]; lq = float(np.linalg.norm(dq))
        if lq > 1e-9:                                    # pointes : le chanfrein se resserre pour ne jamais passer le bord d'en face
            m_ = dq / lq; A_, E_ = P, np.roll(P, -1, 0) - P; D_ = m_[0] * E_[:, 1] - m_[1] * E_[:, 0]; W_ = A_ - P[i]; k_ = np.abs(D_) > 1e-9; t_ = np.where(k_, (W_[:, 0] * E_[:, 1] - W_[:, 1] * E_[:, 0]) / np.where(k_, D_, 1), 1e9); s_ = np.where(k_, (W_[:, 0] * m_[1] - W_[:, 1] * m_[0]) / np.where(k_, D_, 1), -1); g_ = k_ & (t_ > 1e-6) & (s_ >= -1e-9) & (s_ <= 1 + 1e-9); g_[[i, i - 1]] = False; lim = .42 * float(t_[g_].min()) if g_.any() else 1e9; q = P[i] + m_ * min(lq, lim)
        I.append(q)
    I = np.array(I); q = tole([tuple(x) for x in I], (), .01, 0, pas, fin, z=z); g = [i for i, f in enumerate(q.f) if len(f) == 3 and all(abs(q.v[j][2] - z) < 1e-6 for j in f)]; r = Piece(); r.v, r.f, r.uv, r.m = q.v, [q.f[i] for i in g], [q.uv[i] for i in g], [fin] * len(g); r = propre(r); prof = [(1.0, 0.0), (0.0, -ch)] if not haut else [(1 - math.sin(t), -ch * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, 6)]; R_ = [np.c_[P + (I - P) * k, np.full(n, z + h)] for k, h in prof] + [np.c_[P, np.full(n, z - e)]]; F_, U = [], []; L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))]; m = len(R_); H = np.r_[0, np.cumsum([math.dist(R_[k][0], R_[k + 1][0]) for k in range(m - 1)])]
    for i in range(n):
        if vif[i]: continue
        j = (i + 1) % n; y = 40 * int(L[i] // 160); x0 = L[i] - 160 * int(L[i] // 160)
        for k in range(m - 1): F_.append((k * n + i, (k + 1) * n + i, (k + 1) * n + j, k * n + j)); x1 = x0 + L[i + 1] - L[i]; U.append([(x0 + 6000, y - H[k]), (x0 + 6000, y - H[k + 1]), (x1 + 6000, y - H[k + 1]), (x1 + 6000, y - H[k])])
    b = Piece().ajoute(np.vstack(R_), F_, U, fin); return r + propre(b)


def rentre_ext(c, d):
    """Contour tel que son retrait de d redonne c (le bord de la face tombe juste sur le debut de l'arrondi)."""
    P = np.asarray(c, float); s = 1 if aire(P) > 0 else -1; P = P if s > 0 else P[::-1]; Q = P.copy()
    for _ in range(12): Q = Q + (P - np.array(rentre([tuple(q) for q in Q], d)))
    return [tuple(q) for q in Q]


def tole_fond(haut=False):
    """Tole de fond des colonnes et du dessous, d'un seul tenant, dans le plan colonne (mm)."""
    pas = 9.0 if not haut else 3.0; casq = [(x + 4.0, vc(y) + 2.5) for x, y in CASQ[:-1]] + [(571 + 4.0, vc(11.60)), (FLANC, vc(11.45))]; casq = lisse(casq[:-1], pas * 2) + [casq[-1]]; onde = lisse([(x * 25.4, vc(y)) for x, y in ONDE], pas); onde[0] = (FLANC, onde[0][1])
    D = [(X_BORD, vc(9.085)), (X_BORD, vc(12.2)), (X_BORD, vc(15.2)), (X_BORD, vc(18.24))] + casq + [(FLANC, vc(8.6)), (FLANC, vc(5.6))] + onde      # moitie x > 0 : bord interieur, casquette, flanc, bord ondule
    I = [(CONSOLE, vc(3.9)), (546.0, vc(3.9)), (546.0, vc(6.4)), (546.0, vc(9.085))]; c = D + I; g = [(-x, v) for x, v in c]; d = [(x, v) for x, v in c]; r = []
    for poly, s in ((g, "G"), (d, "D")): r.append((poly, [q for q in ouvertures("colonne") if (np.mean([a for a, _ in q]) < 0) == (s == "G")]))
    trous = {"G": [F.anneau(14.4, 7.2, .5, 1, -12.17 * 25.4, vc(3.34))], "D": [cercle(12.89 * 25.4, vc(2.34), 4.7, 12)]}; p = Piece()
    for (poly, tr), s in zip(r, "GD"):
        poly = poly if aire(poly) > 0 else poly[::-1]; k = -1 if s == "G" else 1; q = np.array([z for a, b in zip(tr[0], list(tr[0][1:]) + [tr[0][0]]) for z in PL.morceaux(a, b, .25)]); q = q[np.abs(np.abs(q[:, 0]) - X_BORD) < 1.2]; v0, v1 = q[:, 1].min(), q[:, 1].max()      # l'ouverture de la platine touche presque la frontiere : on l'ouvre jusqu'au bord plutot que de laisser un filet de tole
        bande = [(k * (X_BORD - 6), v0), (k * (X_BORD + 6), v0), (k * (X_BORD + 6), v1), (k * (X_BORD - 6), v1)]; o = max(PL.reunion([tr[0], bande if aire(bande) > 0 else bande[::-1]]), key=aire); c = max(PL.difference(poly, [o]), key=aire); c = [q_ for i, q_ in enumerate(c) if math.dist(q_, c[i - 1]) > .05]
        p = p + tole(PL.coupe(c) if not haut else c, trous[s], 1.4, .4, 40 if not haut else 20, "planche", z=N_COL, haut=haut)
    return p


def fonds():
    """Fonds noirs derriere les joints : un dans le plan bas, deux dans le plan colonne."""
    q = np.array(ouvertures("bas")[0]); T = PL.TUBE; vb = V0 - 1.6; O = PL.coupe([(q[:, 0].min() - 4.0, vb), (-106.0, vb), (-106.0, -60.5), (262.0, -60.5), (262.0, vb), (q[:, 0].max() + 4.0, vb), (q[:, 0].max() + 4.0, 64.4), (q[:, 0].min() - 4.0, 64.4)], 60.0)      # une simple plaque, cachee derriere la face peinte ; plus courte sous les ecrans tactiles, ou passe la console
    f, l, h = PL.coupe(F.anneau(7.0, 68.0, 3.5, 3, -212.4, -1.0), 24), PL.coupe(F.anneau(8.6, 16.6, 4.3, 3, -131.8, 28.2)), F.anneau(19.0, 26.0, 1, 1, 450.0, -31.2); tr = [cercle(*T["G"], 36.0, 24), cercle(*T["D"], 36.0, 24), f, l, h]
    b = F.plan_(O, -3.5, "fond_joint", tr, 45) + F.puits(f, -3.5, -13.0) + F.puits(h, -3.5, -8.5) + F.puits(l, -3.5, -9.5); c = Piece()
    for q in ouvertures("colonne"): q = PL.decale(q, 2.0); k = 1 if np.mean([a for a, _ in q]) > 0 else -1; z = [(k * 480.0, -200.0), (k * 490.5, -200.0), (k * 490.5, 200.0), (k * 480.0, 200.0)]; c = c + F.plan_(max(PL.difference(q, [z if aire(z) > 0 else z[::-1]]), key=aire), -3.6, "fond_joint")
    return b, c

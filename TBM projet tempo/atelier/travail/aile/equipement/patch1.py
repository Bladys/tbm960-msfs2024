# -*- coding: utf-8 -*-
import os
f = os.environ["FDW"] + "/pieces_aile_equipement.py"; s = open(f, encoding="utf8").read()
def rempl(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)

# --- en-tête du radar : place et repère
i, j = s.index("# ================================================================== RADAR\n"), s.index("class ChampAile:")
s = s[:i] + '''# ================================================================== RADAR
RD = G.RADAR; X0, RR = RD["x"], RD["r"]; RC = RR + .05; AX_Y = -4.24; RECUL = .45; CABRE = 2.3 * RAD; ROULIS = 7.5 * RAD; Z_JOINT = -.5      # RECUL [M] EBACE 554, N694PB : le bord d'attaque est à 2,2 in derrière les vis, 2,8 avec G.RADAR["vis"] ; AX_Y [M] F-HEGM -4,26
UR = np.array([0.0, math.sin(CABRE), math.cos(CABRE)]); NR = np.array([0.0, math.cos(CABRE), -math.sin(CABRE)]); OR = np.array([X0, AX_Y, RD["vis"] - RECUL])
_e = np.array([-math.sin(ROULIS), math.cos(ROULIS), 0.0]); EY = norme(_e - (_e @ UR) * UR); EX = np.cross(EY, UR); MR = np.eye(4); MR[:3, 0], MR[:3, 1], MR[:3, 2], MR[:3, 3] = EX, EY, UR, OR
A_FENTE = -143.7                                                               # fente entre le corps et la queue [M] EBACE 554, F-HEGM ; vis .48 in derrière
A_QUEUE = -153.6                                                               # bout de queue [M] -152,9 (D-FBNV) à -155,5 (N850BN)
def y_ba(x): return -3.42 + .1135 * (np.asarray(x, float) - 178.0)               # ligne la plus en avant du bord d'attaque
def local(P): return (np.asarray(P, float) - OR) @ MR[:3, :3]                    # H -> repère du radar
def monde(L): return OR + np.asarray(L, float) @ MR[:3, :3].T


''' + s[j:]

# --- champs du corps et du capot
i, j = s.index("# corps du dessous : ellipse de demi-axes B"), s.index("def contour_mastic(n=361):")
s = s[:i] + '''# corps du dessous : ellipse de demi-axes B (travers) et D - E (vers le bas), centrée E sous l'axe [M] F-HEGM, EBACE 554 (silhouette du dessous), N850BN et D-FBNV (empreinte)
_D = table([(-157, 2.06), (-153.7, 2.08), (-153.2, 2.13), (-152.05, 2.34), (-150.25, 2.77), (-147.65, 3.53), (-144.35, 4.41), (-140.85, 5.14), (-137.4, 5.63), (-135.7, 5.77), (-132.6, 5.95), (-130.5, RC), (-124, RC)])
_E = table([(-157, 1.85), (-153.7, 1.85), (-152, 1.80), (-148, 1.52), (-144, 1.15), (-140, .70), (-136, .18), (-133, 0), (-129.4, 0), (-124, 0)])
_B = table([(-157, .05), (-153.62, .05), (-153.5, .62), (-153.2, 1.05), (-152.6, 1.50), (-151, 2.20), (-149, 2.93), (-146.5, 3.74), (-144, 4.42), (-141.5, 4.90), (-139, 5.27), (-136.5, 5.56), (-134, 5.80), (-131.8, 5.94), (-130.5, RC), (-124, RC)])


def nacelle(P):
    """champ du corps du dessous (sans l'aile)"""
    w = P - OR; z = w @ UR; h = w @ NR; s = P[:, 0] - X0; a = OR[2] + z; B, D, E = _B(a), _D(a), _E(a); y = h + E; r = np.where(y < 0, D - E, RC + E); k0 = np.hypot(s / B, y / r); k1 = np.hypot(s / B ** 2, y / r ** 2)
    return np.maximum(np.where(k1 < 1e-6, -1.0, k0 * (k0 - 1) / np.maximum(k1, 1e-6)), A_QUEUE - a)


# capot du dessus : le cylindre du radome prolongé, qui sort de l'extrados en langue ; empreinte vue de dessus [O] rendu officiel, [M] N694PB, TBM 980 AOPA
_BAISSE = table([(-16.5, .42), (-14.2, .205), (-12, .115), (-9, .045), (-6.5, .005), (-5, 0), (9, 0)])      # la crête quitte le cylindre et meurt à .1 in de la peau, en fonction de z
_EP = table([(-146, .040), (-136.4, .040), (-135.9, .02), (-135.2, -.5), (-124, -.5)])                    # semelle au-dessus de la peau : la langue seulement
_CONGE = table([(-146, .45), (-140, .75), (-137, 1.15), (-124, 1.3)])
_DEMI = [(7.0, -126.0), (7.0, -134.7), (4.95, -135.25), (4.30, -135.82), (3.72, -136.5), (3.14, -137.6), (2.55, -139.0), (2.00, -140.5), (1.55, -141.8), (1.27, -142.75), (1.10, -143.22), (.80, -143.42)]
EMPREINTE = np.array(_DEMI + [(0.0, -143.46)] + [(-s, a) for s, a in _DEMI[::-1]])
_couture = lambda z: np.interp(z, [-1.05, -.55], [1.27, 1.52])                  # hauteur locale Y du bas du capot : coin rabattu contre l'anneau [M] F-HEGM


def _seam(L): return _couture(L[:, 2]) - L[:, 1]                                 # > 0 sous la couture
def _joint(L): return L[:, 2] - Z_JOINT                                          # > 0 devant le joint


def coque_haute(P):
    a = P[:, 2]; L = local(P); w = aile(P); cy = np.hypot(L[:, 0], L[:, 1] + _BAISSE(L[:, 2])) - RC; d = _u(cy, w - _EP(a), _CONGE(a)); e = c._polygone(EMPREINTE)(np.stack([P[:, 0] - X0, a], 1)); d = _i(d, _i(e, _seam(L) * .97, .06), .018); d = _i(d, _joint(L), .02)
    return np.maximum(d, -.10 - w)


def corps_bas(P): L = local(P); return np.maximum(_i(_i(np.maximum(nacelle(P), -.03 - _seam(L)), _joint(L), .02), A_FENTE + .020 - P[:, 2], .015), -.08 - aile(P))
def queue_bas(P): return np.maximum(_i(nacelle(P), P[:, 2] - (A_FENTE - .020), .015), -.08 - aile(P))


# --- oreilles : deux facettes minces qui partent d'un pli sur le cylindre et passent au-dessus du bord d'attaque sans le toucher
# bord libre [M] courbe ajustée sur quatre photos calées (F-HEGM, EBACE 554, N694PB, TBM 980 AOPA), écart 0,01 à 0,3 in ; repère du radar
_BORD = np.array([(6.80, 1.28, -.98), (6.66, 1.83, -1.44), (6.52, 2.36, -1.91), (6.37, 2.87, -2.42), (6.22, 3.34, -2.95), (6.07, 3.76, -3.53), (5.91, 4.15, -4.13), (5.72, 4.48, -4.75), (5.50, 4.78, -5.39), (5.27, 5.05, -6.04)])
_PLI = np.array([(78, -1.36), (74, -1.58), (68, -1.95), (61, -2.42), (53.5, -3.02), (46.5, -3.70), (39.5, -4.38), (33, -5.05), (27.5, -5.62), (22.5, -6.12)])                # pli : angle depuis Y (degrés) et z [M] N694PB et TBM 980
_LIGNE = np.array([(59, -1.15), (52, -1.85), (45.5, -2.52), (39.5, -3.18), (33, -3.90), (27, -4.62), (21, -5.25), (15, -5.80)])                                            # filet en relief, devant le pli [M] mêmes photos ; [E] nature et relief
EP_OREILLE, DEDANS = .105, .16


def _fin(L, t):      # courbe régulière par des points, t de 0 à 1
    q = np.linspace(0, 1, len(L)); return np.stack([pchip(q, L[:, i])(np.asarray(t, float)) for i in range(L.shape[1])], -1)


def _sur_cyl(phi, z, r=RC): f = np.radians(phi); return np.stack([r * np.sin(f), r * np.cos(f) - _BAISSE(z), z], -1)


def oreilles():
    """les deux oreilles (coques fermées de .105 in, coins et bord arrondis) et leurs filets ; normales exactes"""
    V, FA, NO, UV = [], [], [], []; lb = float(np.linalg.norm(np.diff(_BORD, axis=0), axis=1).sum()); rb, ra, bi = .24, .17, .034
    T_ = np.r_[rb * (1 - np.cos(np.linspace(0, PI / 2, 5))) / lb, np.linspace(.11, .90, 8), 1 - ra * (1 - np.cos(np.linspace(PI / 2, 0, 4))) / lb]; m = 3
    pli = lambda t: _sur_cyl(*_fin(_PLI, t).T); bord = lambda t: _fin(_BORD, t)
    def S(t, w): t, w = np.broadcast_arrays(np.asarray(t, float), np.asarray(w, float)); p, b = pli(t), bord(t); return p + w[..., None] * (b - p)
    def N(t, w): h = 2e-3; t, w = np.broadcast_arrays(np.asarray(t, float), np.asarray(w, float)); a = S(np.clip(t + h, 0, 1), w) - S(np.clip(t - h, 0, 1), w); b = S(t, w + h) - S(t, w - h); n = np.cross(a, b); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n * np.sign((n @ np.array([0, .8, .6])))[..., None]
    larg = np.linalg.norm(bord(T_) - pli(T_), axis=1)
    def wmax(r0):      # recul du bord dans les deux coins, plus r0 tout autour
        u, v = T_ * lb, (1 - T_) * lb; k = np.where(u < rb, rb - np.sqrt(np.maximum(rb ** 2 - (rb - u) ** 2, 0)), 0) + np.where(v < ra, ra - np.sqrt(np.maximum(ra ** 2 - (ra - v) ** 2, 0)), 0); return 1 - (k + r0) / larg
    def nappe(r0, d):      # sommets d'une face : rangées t, colonnes w ; r0 = retrait du bord, d = enfoncement sous la face
        t = T_.copy(); t[0], t[-1] = r0 / lb, 1 - r0 / lb; W = wmax(r0); w = -DEDANS / larg; g = np.concatenate([w[:, None], (W[:, None] * np.arange(1, m + 1)[None] / m)], 1); tt = np.repeat(t[:, None], m + 1, 1); return S(tt, g) - d * N(tt, np.maximum(g, 0)), N(tt, np.maximum(g, 0)), np.stack([tt * lb, g * larg[:, None]], -1)
    A, NA, UA = nappe(bi, 0.0); B, NB, UB = nappe(0.0, bi); C, NC, UC = nappe(0.0, EP_OREILLE - bi); D, ND, UD = nappe(bi, EP_OREILLE); n = len(T_); tour = [(0, j) for j in range(m + 1)] + [(i, m) for i in range(1, n)] + [(n - 1, j) for j in range(m - 1, -1, -1)]
    I = tuple(np.array(tour).T); Bt = B[I]; tg = np.gradient(Bt, axis=0); tg[m] = Bt[m + 1] - Bt[m - 1]; O = np.cross(tg, NB[I]); O /= np.linalg.norm(O, axis=1, keepdims=True); O *= np.sign(((Bt - S(.5, .45)) * O).sum(1).mean())
    for sg in (1, -1):
        mi = np.array([sg, 1, 1.0])
        def met(P, F_, Nc, U):      # P (k, 3) local, F_ faces, Nc normales par coin, U uv par coin
            o = sum(len(x) for x in V); V.append(monde(P * mi)); R = MR[:3, :3].T
            for f, q, u in zip(F_, Nc, U):
                f, q, u = list(f), [np.asarray(x) * mi @ R for x in q], list(u)
                a, b, d = (V[-1][i] for i in f[:3]); g = np.cross(b - a, d - a)
                if g @ sum(q) < 0: f, q, u = f[::-1], q[::-1], u[::-1]
                FA.append(tuple(o + i for i in f)); NO.extend(q); UV.extend(u)
        dec = 40 * (sg > 0); ix = lambda i, j: i * (m + 1) + j; Q = [(ix(i, j), ix(i, j + 1), ix(i + 1, j + 1), ix(i + 1, j)) for i in range(n - 1) for j in range(m)]
        for P, Nn, U, s_, du in ((A, NA, UA, 1, 0), (D, ND, UD, -1, 14)): p, nn, uu = P.reshape(-1, 3), s_ * Nn.reshape(-1, 3), U.reshape(-1, 2) + [dec + du, 0]; met(p, Q, [[nn[i] for i in q] for q in Q], [[uu[i] for i in q] for q in Q])
        k = len(tour); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Bt, axis=0), axis=1))]; H_ = [(A[I], NA[I], 0), (B[I], O, .05), (C[I], O, .05 + EP_OREILLE - 2 * bi), (D[I], -ND[I], .1 + EP_OREILLE - 2 * bi)]; P = np.concatenate([h[0] for h in H_]); q, nn, uu = [], [], []
        for r in range(3):
            for i in range(k - 1): q.append((r * k + i, r * k + i + 1, (r + 1) * k + i + 1, (r + 1) * k + i)); nn.append([H_[r][1][i], H_[r][1][i + 1], H_[r + 1][1][i + 1], H_[r + 1][1][i]]); uu.append([(dec + 28 + L_[i], H_[r][2]), (dec + 28 + L_[i + 1], H_[r][2]), (dec + 28 + L_[i + 1], H_[r + 1][2]), (dec + 28 + L_[i], H_[r + 1][2])])
        met(P, q, nn, uu); J = [(i * 1, i + 1, n + i + 1, n + i) for i in range(n - 1)]; P = np.concatenate([A[:, 0], D[:, 0]]); g = np.array([-.8, -.6, 0]); met(P, J, [[g] * 4 for _ in J], [[(dec + 28 + i, 2), (dec + 29 + i, 2), (dec + 29 + i, 2.2), (dec + 28 + i, 2.2)] for i in range(n - 1)]); e0 = [A[0, 0], B[0, 0], C[0, 0], D[0, 0]]; e1 = [A[-1, 0], B[-1, 0], C[-1, 0], D[-1, 0]]
        for e_, g in ((e0, (0, -.6, .8)), (e1, (0, .6, -.8))): met(np.array(e_), [(0, 1, 2, 3)], [[np.array(g, float)] * 4], [[(dec + 30, 3), (dec + 30, 3.05), (dec + 30.1, 3.05), (dec + 30.1, 3)]])
        # filet en relief
        t = np.linspace(0, 1, 15); q = _fin(_LIGNE, t); p = _sur_cyl(q[:, 0], q[:, 1]); nr = np.stack([np.sin(np.radians(q[:, 0])), np.cos(np.radians(q[:, 0])), 0 * t], 1); tg = np.gradient(p, axis=0); tr = np.cross(nr, tg); tr /= np.linalg.norm(tr, axis=1, keepdims=True); k = np.minimum(1, np.minimum(t, 1 - t) / .10); ha = .024 * np.sqrt(k) - .004 * (k <= 0)
        prof = [(-.055, -.035 * np.ones(15)), (-.028, ha), (.028, ha), (.055, -.035 * np.ones(15))]; P = np.concatenate([p + e_ * tr + h_[:, None] * nr for e_, h_ in prof]); lg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; q, nn, uu = [], [], []; nv = [-tr, norme_(nr - .55 * tr), norme_(nr + .55 * tr), tr]
        for r in range(4):
            r2 = (r + 1) % 4
            for i in range(14): q.append((r * 15 + i, r * 15 + i + 1, r2 * 15 + i + 1, r2 * 15 + i)); nn.append([nv[r][i], nv[r][i + 1], nv[r2][i + 1], nv[r2][i]] if r < 3 else [-nr[i], -nr[i + 1], -nr[i + 1], -nr[i]]); uu.append([(dec + 28 + lg[i], 5 + .1 * r), (dec + 28 + lg[i + 1], 5 + .1 * r), (dec + 28 + lg[i + 1], 5.1 + .1 * r), (dec + 28 + lg[i], 5.1 + .1 * r)])
        for i, s_ in ((0, -1), (14, 1)): q.append(tuple(r * 15 + i for r in range(4))); nn.append([s_ * norme(tg[i])] * 4); uu.append([(dec + 45, 5), (dec + 45.05, 5), (dec + 45.05, 5.1), (dec + 45, 5.1)])
        met(P, q, nn, uu)
    return T._objet("EQ_RADAR_OREILLES", np.concatenate(V), FA, np.array(NO), np.array(UV, float), ["fuselage_ext"] * len(FA))


''' + s[j:]
rempl('def norme(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-12)\n', 'def norme(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-12)\ndef norme_(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)\n')
open(f, "w", encoding="utf8").write(s)

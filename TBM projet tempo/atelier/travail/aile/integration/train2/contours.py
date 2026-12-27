# contours fermes (x, a) des deux portes et de l'ouverture : la porte de jambe (polygone releve, coins arrondis), la porte basse (vrai cercle, epaulement, col), et l'ouverture = leur tour decale de JEU
import ch, math, numpy as np
C0 = np.array([40.7, -156.2]); RO = 9.96; JEU = .08; RP = RO - JEU; RD = math.pi / 180; AVEC = 8.5      # degres par segment au plus
# porte de jambe : sommets des droites et rayon de chaque coin (saillant ou rentrant) ; les deux coins du haut et la courbe en S sont de vrais conges [M] D-FBNV, N850BN, photo Daher b
JAMBE = [(50.60, -151.72), (67.30, -153.92), (79.05, -141.66), (78.86, -165.66), (65.95, -166.05), (65.25, -166.45), (57.4, -166.4), (50.25, -166.2)]
R_J = [.22, 2.4, 3.2, 3.15, .55, .55, 2.0, .22]
def aire(C): C = np.asarray(C, float); D = np.roll(C, -1, 0); return .5 * (C[:, 0] * D[:, 1] - D[:, 0] * C[:, 1]).sum()
def coins(P, R, ferme=True, pas=AVEC):
    """coins arrondis, un point tous les 8,5 degres au plus (davantage seulement si la fleche reste sous .0035 in)"""
    P = np.asarray(P, float); n = len(P); R = np.broadcast_to(np.asarray(R, float), n); Q = []
    def tour(i): e0, e1 = P[i] - P[i - 1], P[(i + 1) % n] - P[i]; an = math.atan2(e0[0] * e1[1] - e0[1] * e1[0], e0 @ e1); return an, R[i] * math.tan(abs(an) / 2)
    T_ = [tour(i) for i in range(n)]
    for i in range(n):
        q = P[i]
        if not ferme and i in (0, n - 1): Q.append(q[None]); continue
        p, r = P[i - 1], P[(i + 1) % n]; e0, e1 = q - p, r - q; l0, l1 = np.linalg.norm(e0), np.linalg.norm(e1); e0, e1 = e0 / l0, e1 / l1; an = T_[i][0]; ra = R[i]
        if ra < 1e-6 or abs(an) < 1.5 * RD: Q.append(q[None]); continue
        t = min(T_[i][1], *(T_[i][1] * .96 * l / max(T_[i][1] + T_[k % n][1], 1e-9) if T_[i][1] + T_[k % n][1] > .96 * l else 9e9 for l, k in ((l0, i - 1), (l1, i + 1)))); ra = t / math.tan(abs(an) / 2); a = q - e0 * t; k = max(2, math.ceil(abs(an) / max(pas * RD, 2 * math.acos(1 - min(.0035 / ra, .5))))); nn = np.array([-e0[1], e0[0]]) * np.sign(an); ce = a + nn * ra; g = np.sign(an) * np.linspace(0, abs(an), k + 1); w = a - ce; Q.append(ce + np.stack([w[0] * np.cos(g) - w[1] * np.sin(g), w[0] * np.sin(g) + w[1] * np.cos(g)], 1))
    Q = np.concatenate(Q); return Q[np.r_[True, np.linalg.norm(np.diff(Q, axis=0), axis=1) > .012]]
def arc(r, t0, t1, pas=5.0): t = np.linspace(t0, t1, max(1, math.ceil(abs(t1 - t0) / pas)) + 1) * RD; return C0 + r * np.stack([np.cos(t), np.sin(t)], 1)
def decal(C, d, ferme=True):
    C = np.asarray(C, float); s = 1 if not ferme or aire(C) > 0 else -1
    if ferme: e0, e1 = C - np.roll(C, 1, 0), np.roll(C, -1, 0) - C
    else: k = np.diff(C, axis=0); e0, e1 = np.r_[k[:1], k], np.r_[k, k[-1:]]
    e0 = e0 / np.linalg.norm(e0, axis=1)[:, None]; e1 = e1 / np.linalg.norm(e1, axis=1)[:, None]; n0, n1 = np.stack([e0[:, 1], -e0[:, 0]], 1) * s, np.stack([e1[:, 1], -e1[:, 0]], 1) * s; m = n0 + n1; m /= np.linalg.norm(m, axis=1)[:, None]; return C + d * m / (m * n0).sum(1)[:, None]
# ------------------------------------------------ porte basse, parcours direct (a vers le haut, x vers la droite) : bord droit -> arc arriere -> epaulement -> col -> levre -> col avant -> arc avant
BORD = lambda a: 37.80 + .175 * (a + 147.0)                                             # bord droit cote fuselage
XL = 51.32                                                                            # levre haute
def coupe(r, haut):
    a = -147.0 if haut else -163.8
    for _ in range(60): x = BORD(a); a = C0[1] + (1 if haut else -1) * math.sqrt(r * r - (x - C0[0]) ** 2)
    return np.array([BORD(a), a])
A_, B_ = coupe(RP, True), coupe(RP, False); tA, tB = (math.degrees(math.atan2(*(p - C0)[::-1])) for p in (A_, B_))
T_EP = -77.0; EPAULE = [(44.75, -165.42), (45.95, -164.80), (46.95, -164.20)]              # epaulement arriere [M] D-FBNV et F-HAHF, un peu rentre
E = np.array(JAMBE, float); bord_j = lambda a: E[-1, 0] + (a - E[-1, 1]) * (E[0, 0] - E[-1, 0]) / (E[0, 1] - E[-1, 1])      # bord bas de la porte de jambe
def av_j(x): return E[0, 1] + (x - E[0, 0]) * (E[1, 1] - E[0, 1]) / (E[1, 0] - E[0, 0])     # bord avant prolonge
def tour_basse():
    ar = arc(RP, tB, T_EP)[1:]; f = lambda t: (C0[1] + RP * math.sin(t * RD)) - av_j(C0[0] + RP * math.cos(t * RD)); t0, t1 = 15.0, 45.0
    for _ in range(60): t = .5 * (t0 + t1); (t0, t1) = (t, t1) if f(t) < 0 else (t0, t)
    tF = t; F = C0 + RP * np.array([math.cos(tF * RD), math.sin(tF * RD)])
    P = [B_] + list(ar) + [np.array(p) for p in EPAULE] + [np.array([XL, -164.12]), np.array([XL, -152.30]), np.array([50.42, av_j(50.42)]), F]; R = [.8] + [0] * (len(ar) - 1) + [2.0, 2.0, 2.0, .9, .16, .20, .35, 1.45]
    av = arc(RP, tF, tA)[1:-1]; g = np.radians(np.array([math.degrees(math.atan2(*(p - C0)[::-1])) for p in av])); P += list(av) + [A_]; R += [0] * len(av) + [.28]
    return np.array(P), np.array(R), tF
def finale():
    P, R, tF = tour_basse(); n = len(P); Q = []
    # le cercle est continu : on retire les points d'arc avales par le conge du creux avant
    i = int(np.argmax(np.hypot(*(P - np.array([C0[0] + RP * math.cos(tF * RD), C0[1] + RP * math.sin(tF * RD)])).T) < 1e-6)); long = 1.45 * math.tan(27 * RD) + .1; g = np.ones(n, bool)
    for k in range(i + 1, n - 1): g[k] = np.linalg.norm(P[k] - P[i]) > long * 1.35
    P, R = P[g], R[g]; return coins(P, R)
def ouverture(CB, CJ, RC=.22):
    """tour du trou, parcouru comme l'ancien : dent avant, cercle RO par l'avant, le fuselage et l'arriere, epaulement, ligne du col, coin de la peau, tour de la porte de jambe du bas arriere au haut puis a l'avant"""
    O = decal(CB, JEU); J = decal(CJ, JEU)[::-1]; r = np.hypot(*(CB - C0).T); t = np.degrees(np.arctan2(CB[:, 1] - C0[1], CB[:, 0] - C0[0])) % 360; sur = np.abs(r - RP) < .012
    ar = np.nonzero(sur & (t > 235) & (t < 284))[0]; i0 = ar[0]; k = np.nonzero((np.arange(len(CB)) > ar[-1]) & (CB[:, 0] < 48.5) & (CB[:, 1] < -160))[0]; arriere = O[np.r_[ar, k]]      # arc arriere, epaulement, creux
    av = np.nonzero(sur & (t > 20) & (t < 105))[0]; creux = np.nonzero((np.arange(len(CB)) < av[0]) & (CB[:, 1] > -151.70) & (CB[:, 0] < 50.35))[0]; avant = O[np.r_[creux, av]]
    ta, tb = t[av[-1]], t[ar[0]]; cercle = arc(RO, ta, tb)[1:-1]
    yc = float(np.interp(50.2, [arriere[-1, 0], XL], [arriere[-1, 1], -164.12 - JEU])); xc = float(bord_j(yc)) - JEU
    m = J[:, 0] > 50.9; i = int(np.nonzero(J[:, 1] < -160)[0][0]); dep = [q for q in J if not (q[1] > -153 and q[0] < 50.9)]      # la porte de jambe sans son coin avant bas
    dep = np.array(dep)
    P = np.concatenate([avant, cercle, arriere, [[xc, yc]], dep]); R = np.zeros(len(P)); R[len(avant) + len(cercle) + len(arriere)] = RC; return coins(P, R)
def ecarts(A, O): A = np.asarray(A); O = np.asarray(O); D = np.roll(O, -1, 0) - O; t = np.clip(((A[:, None] - O) * D).sum(2) / (D * D).sum(1), 0, 1); return np.linalg.norm(A[:, None] - O - t[..., None] * D, axis=2).min(1)
if __name__ == "__main__":
    CJ = coins(JAMBE, R_J); CB = finale(); O = ouverture(CB, CJ); np.savez(ch.U + "contours.npz", CJ=CJ, CB=CB, O=O)
    for n, C in (("jambe", CJ), ("basse", CB), ("ouverture", O)): e = np.roll(C, -1, 0) - C; t = np.degrees(np.arctan2(e[:, 1], e[:, 0])); d = np.abs((np.roll(t, -1) - t + 180) % 360 - 180); l = np.linalg.norm(e, axis=1); print(n, len(C), "points, angle maxi %.1f, segments %.3f a %.2f, aire %.1f" % (d.max(), l.min(), l.max(), aire(C))); q = d > 9; print("   angles > 9 :", [(tuple(np.round(np.roll(C, -1, 0)[i], 2).tolist()), round(float(d[i]), 1)) for i in np.nonzero(q)[0]])
    def fin(C): D = np.roll(C, -1, 0); return np.concatenate([p + (q - p) * (np.arange(k) / k)[:, None] for p, q in zip(C, D) for k in [max(1, int(np.linalg.norm(q - p) / .3))]])
    a, b = fin(CJ), fin(CB); ea, eb = ecarts(a, O), ecarts(b, O); ka, kb = a[:, 0] > 50.9, (b[:, 0] < 50.1) & (b[:, 0] > BORD(b[:, 1]) + .05); print("jeu porte de jambe / trou : %.3f %.3f %.3f" % (ea[ka].min(), np.median(ea[ka]), ea[ka].max())); print("jeu porte basse / trou : %.3f %.3f %.3f" % (eb[kb].min(), np.median(eb[kb]), eb[kb].max()))
    from PIL import Image, ImageDraw
    import cotes_aile as G
    def dessin(f, x0, x1, a0, a1, k, L):
        q = Image.new("RGB", (int((x1 - x0) * k), int((a1 - a0) * k)), "white"); d = ImageDraw.Draw(q)
        for C, c, w, pts in L: P = [((x - x0) * k, (a1 - a) * k) for x, a in C]; d.line(P + P[:1], fill=c, width=w); [d.ellipse([u - 2, v - 2, u + 2, v + 2], outline=c) for u, v in P if pts]
        q.save(f)
    L = [(G.OUVERTURE_TRAIN, "#c0c0c0", 1, 0), (G.PORTE_JAMBE, "#f0b0b0", 1, 0), (O, "black", 1, 1), (CJ, "red", 1, 1), (CB, "blue", 1, 1)]
    dessin("ref/c_tout.png", 30, 80.5, -168, -144, 30, L); dessin("ref/c_col.png", 43.5, 52.5, -167, -150, 90, L)

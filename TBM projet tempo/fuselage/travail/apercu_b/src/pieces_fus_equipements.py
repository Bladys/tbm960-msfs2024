# -*- coding: utf-8 -*-
"""Equipements exterieurs du fuselage : antennes du toit et du ventre, prises statiques, grille du condenseur, trappe de la balise de detresse, entree d'air de secours, plaques, ailette, marquages de service.
Repere local d'une antenne : origine au nez de la semelle, sur la peau ; X vers l'arriere, Z vers l'exterieur, Y = Z x X. Cotes en pouces.
Sources : dessins de fabricants (Chelton 16-21, GA 58, KA 61, DM N27, S67-2002, CI 490, Artex 110-338) pour les formes ; photos calees de F-HAHF, N330KT, N961PG, OE-EMH, N90KJ, N14NX pour les places.
Tous les objets sont dans le groupe FUSELAGE : rien ne bouge."""
import math
import numpy as np
import bpy
import cotes_fuselage as F
import surface_fuselage as S
import tolerie as T
import fonte as FT
import trous_fus_equipements as TR
from geo import *
from formes import repere, adouci, rect, bloc, balaye, souple
PI = math.pi; BL = "antenne_blanche"; MASTIC = "joint_blanc"
W_BL = np.diag([IN, IN, IN, 1.0]) @ VERS_BLENDER


# ------------------------------------------------------------------ outils
def sur_peau(x, a, dessous=False):
    """points et normales de la peau, toit ou ventre."""
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); t = S.theta_x(x, a, dessous); return S.point(t, a), S.normale(t, a)


def sur_flanc(y, a, cote):
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); t = S.theta_y(y, a, cote); return S.point(t, a), S.normale(t, a)


def assise(x, a0, a1, dessous=False, penche=0.0):
    """repere d'une semelle posee sur la peau, nez en (x, a0), queue en (x, a1). penche : degres ajoutes autour de l'axe X (bout vers l'exterieur)."""
    P, N = sur_peau([x, x], [a0, a1], dessous); X = P[1] - P[0]; N = N.mean(0); M = repere(P[0], N - (N @ X) * X / (X @ X), X)
    return M @ rot("X", penche) if penche else M


def en_h(M, P):
    """points du repere local -> repere H."""
    P = np.asarray(P, float); return P @ M[:3, :3].T + M[:3, 3]


def carte_de(M, C):
    """contour (x, y) d'une semelle -> carte locale de la peau et contour (u, a) direct."""
    C = np.asarray(C, float); P = en_h(M, np.c_[C, np.zeros(len(C))]); c = P.mean(0); k = T.Carte(math.degrees(math.atan2(c[0], c[1] - float(S.YC(c[2]))))); return k, T.direct(k.de_points(P))


def cordon(M, C, e=.075, h=.065, fin=MASTIC):
    """filet de mastic lisse au pied d'une semelle de contour C (repere local)."""
    k, Q = carte_de(M, C); return T.moulure(k, Q, [(-.030, -.022), (e, -.022), (e * .93, .004), (e * .42, h * .30), (.0, h)], fin, bord=(9, 9))


def lofte(R, fin, bouts=(True, True)):
    """anneaux (m, n, 3) -> solide ferme ; le sens des faces est retabli d'apres le volume."""
    R = np.asarray(R, float); m, n = R.shape[:2]; V = R.reshape(-1, 3); Fa, U = [], []; C = np.concatenate([R, R[:, :1]], 1)
    A = np.concatenate([np.zeros((m, 1)), np.cumsum(np.linalg.norm(np.diff(C, axis=1), axis=2), 1)], 1); A = A - A[:, n // 2:n // 2 + 1]; H = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=2).mean(1))]
    for i in range(m - 1):
        for j in range(n):
            k = (j + 1) % n; Fa.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j)); U.append([(A[i, j], H[i]), (A[i, j + 1], H[i]), (A[i + 1, j + 1], H[i + 1]), (A[i + 1, j], H[i + 1])])
    for i, s in ((0, -1), (m - 1, 1)):
        if bouts[0 if s < 0 else 1]:
            P = R[i] - R[i].mean(0); e = P[np.argmax(np.linalg.norm(P, axis=1))]; e = e / np.linalg.norm(e); z = np.cross(P, np.roll(P, -1, 0)).sum(0); z /= np.linalg.norm(z); w = np.cross(z, e); q = list(range(n))[::s]; Fa.append(tuple(i * n + j for j in q)); U.append([(500 + 60 * s + s * float(P[j] @ e), float(P[j] @ w)) for j in q])
    v = sum(float(V[f[0]] @ np.cross(V[f[i]], V[f[i + 1]])) for f in Fa for i in range(1, len(f) - 1))
    if v < 0: Fa = [f[::-1] for f in Fa]; U = [u[::-1] for u in U]
    return Piece().ajoute(V, Fa, U, fin)


def lisse1(xk, Yk, x):
    """interpolation cubique sans depassement (tangentes harmoniques) de valeurs donnees aux noeuds xk ; Yk (n,) ou (n, m)."""
    xk, Yk, x = np.asarray(xk, float), np.asarray(Yk, float), np.asarray(x, float); u = Yk.ndim == 1; Y = Yk[:, None] if u else Yk; h = np.diff(xk)[:, None]; d = np.diff(Y, axis=0) / h; m = np.empty_like(Y); m[0], m[-1] = d[0], d[-1]; p = d[1:] * d[:-1]; m[1:-1] = np.where(p > 0, 2 * p / np.where(p > 0, d[1:] + d[:-1], 1), 0)
    i = np.clip(np.searchsorted(xk, x, side="right") - 1, 0, len(xk) - 2); H = h[i]; s = (x - xk[i])[:, None] / H; r = (1 + 2 * s) * (1 - s) ** 2 * Y[i] + s * (1 - s) ** 2 * H * m[i] + s * s * (3 - 2 * s) * Y[i + 1] + s * s * (s - 1) * H * m[i + 1]; return r[:, 0] if u else r


def corde(n): return (1 - np.cos(np.linspace(0, PI, n + 1))) / 2                 # abscisses le long d'une corde, serrees aux deux bouts


def anneau(p0, p1, w, forme, cote=(0, 1, 0), s=None):
    """anneau d'une section de lame : p0 bord d'attaque, p1 bord de fuite, w demi-epaisseur, forme(s) profil de 0 a 1 ; part du bord de fuite et tourne dans le sens direct vu du dessus."""
    p0, p1, c = (np.asarray(q, float) for q in (p0, p1, cote)); s = CORDE if s is None else s; e = forme(s) * w; H = p0 + (p1 - p0) * s[:, None]; h, b = H + e[:, None] * c, H - e[:, None] * c; return np.r_[h[::-1], b[1:-1]]


CORDE = corde(13)


def goutte(s, m=.6, p=1.8, q=.85, r=2.2):
    """semelle en goutte : nez pointu, largeur maximale en m, arriere arrondi."""
    s = np.asarray(s, float); a = 1 - np.clip(1 - s / m, 0, 1) ** p; b = 1 - np.clip((s - m) / (1 - m), 0, 1) ** r; return np.where(s < m, a ** q, np.sqrt(np.maximum(b, 0)))


def profil(s, nez=.30, f=.55, bf=.03):
    """profil de lame : nez elliptique, plein, puis aminci vers un bord de fuite arrondi."""
    s = np.asarray(s, float); y = np.where(s < nez, np.sqrt(np.maximum(1 - ((nez - s) / nez) ** 2, 0)), 1 - f * (np.clip(s - nez, 0, 1) / (1 - nez)) ** 1.6); return y * np.sqrt(np.maximum(1 - (np.clip(s - 1 + bf, 0, 1) / bf) ** 2, 0))


def ovale(s): return 2 * np.sqrt(np.maximum(s * (1 - s), 0))


def vis(d=.31, fin="visserie", n=12):
    """vis fraisee cruciforme de la bibliotheque, sans sa jupe cachee : 82 triangles. Dessous ouvert (invisible, au fond d'un trou fraise)."""
    p = T.vis_fraisee(d, fin, h=.004, prof=.055, n=n); a, b = 2 * n + 12, 3 * n + 12; g = [i for i, f in enumerate(p.f) if not any(a <= j < b for j in f)]; q = Piece(); q.v = np.delete(p.v, range(a, b), 0); q.f = [tuple(j - n if j >= b else j for j in p.f[i]) for i in g]; q.uv = [p.uv[i] for i in g]; q.m = [p.m[i] for i in g]; return q


def copie(o, nom, M1, M2):
    """meme piece moulee posee ailleurs : sommets et normales sont transportes."""
    m = o.data.copy(); D = W_BL @ M2 @ np.linalg.inv(M1) @ np.linalg.inv(W_BL); n = len(m.vertices); V = np.empty(3 * n); m.vertices.foreach_get("co", V); N = np.empty(3 * len(m.loops)); m.corner_normals.foreach_get("vector", N)
    m.vertices.foreach_set("co", (V.reshape(-1, 3) @ D[:3, :3].T + D[:3, 3]).ravel()); m.update(); m.normals_split_custom_set((N.reshape(-1, 3) @ D[:3, :3].T).tolist()); m.update(); r = bpy.data.objects.new(nom, m); bpy.context.scene.collection.objects.link(r); r["normales"] = "champ"; return r


# ------------------------------------------------------------------ transpondeurs et DME : lame KA 61, 122 x 31 x 86 mm, fixee par deux goujons sans vis visibles
XPDR = dict(l=4.75, w=.61, h=3.40)


def semelle_xpdr(e=0.0):
    """contour (x, y) de la semelle, retreci de e."""
    l, w = XPDR["l"], XPDR["w"]; R = anneau((e, 0, 0), (l - e, 0, 0), 1.0, lambda s: np.maximum(w * goutte(s) - e, .0)); return R[:, :2]


def transpondeur():
    """semelle epaisse en ovale pointu, grand conge, lame trapezoidale a coins arrondis."""
    l, w, h = XPDR["l"], XPDR["w"], XPDR["h"]; R = []; base = lambda e: (lambda s: np.maximum(w * goutte(s) - e, 0))
    for z, e in ((-.13, 0), (.215, 0), (.258, .012), (.285, .035)): R.append(anneau((e, 0, z), (l - e, 0, z), 1, base(e)))
    xa = lambda z: .55 + .601 * (z - .41); xb = lambda z: 4.42 - .0507 * (z - .41); t = lambda z: np.interp(z, [.4, .95, 3.4], [.27, .225, .145]); e = .065
    for q in (.02, .09, .21, .38, .62, 1.0):
        z = .30 + .66 * q; g = 1 - math.sqrt(1 - (1 - q) ** 2); f = lambda s, g=g, z=z: g * base(e)(s) + (1 - g) * t(z) * profil(s); R.append(anneau((xa(z) * (1 - g) + e * g, 0, z), (xb(z) * (1 - g) + (l - e) * g, 0, z), 1, f))
    rz, r0, r1 = .32, .36, .34
    R.append(anneau((xa(2.0), 0, 2.0), (xb(2.0), 0, 2.0), t(2.0), profil))
    for an in (0, 24, 44, 61, 76, 90):
        c, s_ = math.cos(math.radians(an)), math.sin(math.radians(an)); z = h - rz * (1 - s_); k = max(.22, math.sqrt(max(0, 1 - (max(0, z - (h - .13)) / .13) ** 2))); R.append(anneau((xa(z) + r0 * (1 - c), 0, z), (xb(z) - r1 * (1 - c), 0, z), t(z) * k, profil))
    return lofte(R, BL)


# ------------------------------------------------------------------ GPS : GA 36 et GA 37, 119 x 76 mm, quatre vis au fond de chambrages
def contour_gps(e=0.0):
    """longs cotes droits, bouts bombes a coins ronds."""
    l, w = 2.355 - e, 1.5 - e; R = 3.0; y = np.array([-.62, -.31, 0, .31, .62]); x = l - R + np.sqrt(R * R - y * y); xc = l - R + math.sqrt(R * R - w * w); D = [(-xc, -w), (xc, -w)] + list(zip(x, y)) + [(xc, w), (-xc, w)] + [(-a, b) for a, b in zip(x[::-1], y[::-1])]
    r = [.95, .95] + [0] * 5 + [.95, .95] + [0] * 5; return np.array(adouci(D, r, 13))


VIS_GPS = [(sx * 1.65, sy * .825) for sx in (1, -1) for sy in (1, -1)]


def gps(nom, M, h):
    """galette d'epaisseur h, arete superieure tres arrondie."""
    I = np.eye(4); f = FT.inter(FT.prisme(contour_gps(), I, -.60, h, .34), FT.plan((0, 0, -.12), (0, 0, -1))); trous = [FT.cylindre((x, y, h - .46), (x, y, h + .5), .205, .01) for x, y in VIS_GPS]
    return FT.coule(FT.moins(f, *trous, r=.025), (-2.41, -1.553, -.12), (2.4, 1.55, h), nom, 1500, BL, M, pas=.045)


# ------------------------------------------------------------------ detecteurs de trafic GA 58 : deux lames sur une embase, 143 x 102 x 75 mm
TAS = dict(l=5.63, w=4.03, h=2.97, y=1.18)
VIS_TAS = [(.72, .56), (.72, -.56), (4.93, .56), (4.93, -.56)]


def contour_tas(e=0.0):
    """cotes droits, bouts legerement bombes, coins ronds ; nez en x = 0."""
    l, w = TAS["l"], TAS["w"] / 2 - e; f = .22; y = np.array([-1.2, -.6, 0, .6, 1.2]); b = f * (1 - (y / 2.0) ** 2); x1 = l - e - f + b; x0 = e + f - b; D = [(e + f, -w), (l - e - f, -w)] + list(zip(x1, y)) + [(l - e - f, w), (e + f, w)] + list(zip(x0[::-1], y[::-1])); r = [.55 - .5 * e] * 2 + [0] * 5 + [.55 - .5 * e] * 2 + [0] * 5; return np.array(adouci(D, r, 15))


def tas(nom, M):
    """embase a rebord, plateau, deux lames a grands conges interieurs, quatre vis fraisees entre les lames."""
    I = np.eye(4); h = TAS["h"]; emb = FT.inter(FT.prisme(contour_tas(), I, -.45, .25, .085), FT.plan((0, 0, -.14), (0, 0, -1))); pl = FT.prisme(contour_tas(.30), I, 0.0, .39, .07); L = []
    for s in (1, -1):
        B = repere((0, s * (TAS["y"] + .11), 0), (0, -s, 0), (1, 0, 0)); sg = -s                       # plan de la lame : X vers l'arriere, Y local vers le haut ou le bas selon le cote
        C = adouci([(.52, .15), (5.06, .15), (4.72, h), (1.02, h)], [0, 0, .22, .24], 15); C = [(x, y if (B @ np.array([0, 1, 0, 0]))[2] > 0 else -y) for x, y in C]; L.append(FT.prisme(C, B, 0.0, .24, .075))
    f = FT.union(FT.union(emb, pl, r=.06), *L, r=.20); t = [FT.cylindre((x, y, .20), (x, y, 1.0), .19, .01) for x, y in VIS_TAS]
    return FT.coule(FT.moins(f, *t, r=.02), (-.057, -2.063, -.14), (5.7, 2.05, h), nom, 2400, BL, M, pas=.05)


# ------------------------------------------------------------------ Iridium CI 490-490 : pastille de 90 mm
def iridium(nom, M, h=.79, R=1.77):
    I = np.eye(4); f = FT.inter(FT.cylindre((0, 0, -.6), (0, 0, h), R, .24), FT.plan((0, 0, -.13), (0, 0, -1))); t = [FT.cylindre((1.43 * math.cos(w), 1.43 * math.sin(w), h - .40), (1.43 * math.cos(w), 1.43 * math.sin(w), h + .4), .22, .01) for w in np.radians([45, 135, 225, 315])]
    return FT.coule(FT.moins(f, *t, r=.025), (-1.813, -1.817, -.13), (1.8, 1.8, h), nom, 2000, BL, M, pas=.045)


# ------------------------------------------------------------------ VHF Chelton 16-21 : lame inclinee sur semelle en goutte, tube horizontal au bout, 258 mm de haut
COM = dict(l=4.90, w=1.025, xm=2.79, z1=.40, zt=9.93, x_tube=5.08)
VIS_COM = [(1.59, .53), (1.59, -.53), (2.79, .69), (2.79, -.69), (3.99, .53), (3.99, -.53)]


def contour_com(e=0.0, n=26):
    """semelle en goutte : nez pointu, arriere elliptique."""
    l, w, m = COM["l"], COM["w"], COM["xm"]; x = np.r_[0.0, .03, .09, np.linspace(.2, m, 11), m + (l - m) * np.sin(np.linspace(0, PI / 2, 12))[1:]]; y = np.where(x < m, w * (1 - (1 - np.minimum(x / m, 1)) ** 2) ** .8, w * np.sqrt(np.maximum(1 - (np.maximum(x - m, 0) / (l - m)) ** 2.2, 0))); y[0] = 0; C = np.r_[np.stack([x, -y], 1), np.stack([x, y], 1)[::-1][1:-1]]
    return T.decale(C, -e) if e else C


def lame_com():
    """bords d'attaque et de fuite, demi-epaisseur, en fonction de la hauteur (dessin Chelton)."""
    xa = lambda z: .14 + (z - .41) * 5.30 / 9.25; xb = lambda z: 5.01 + (z - .41) * 3.34 / 9.25; t = lambda z: np.interp(z, [0, 2.1, 9.66], [.235, .225, .135]); return xa, xb, t


def forme_com(s): return profil(s, .16, .62, .05)


def vhf(nom, M):
    I = np.eye(4); xa, xb, t = lame_com(); s = (1 - np.cos(np.linspace(0, PI, 19))) / 2; c0, t0 = 4.0, .19; C = np.r_[np.stack([s * c0, -t0 * forme_com(s)], 1), np.stack([s * c0, t0 * forme_com(s)], 1)[::-1][1:-1]]; g = FT._polygone(C); G = contour_com(); go = FT._polygone(G)

    def lame(P):
        z = np.clip(P[:, 2], .0, 9.9); a, b = xa(z), xb(z); return .82 * g(np.stack([(P[:, 0] - a) / (b - a) * c0, P[:, 1] / t(z) * t0], 1))
    ez, ev = np.array([.30, .40, .62, .85, 1.02, 1.4, 2.1, 2.6]), np.array([.12, .275, .50, .62, .665, .735, .81, .90])

    def pied(P):                                                                # evasement du pied : la goutte retrecie de plus en plus haut
        z = np.clip(P[:, 2], .30, 2.6); e = np.interp(z, ez, ev); d = (np.interp(z + .02, ez, ev) - np.interp(z - .02, ez, ev)) / .04; return (go(P[:, :2]) + e) / np.sqrt(1 + d * d)
    plaque = FT.inter(FT.prisme(G, I, -.5, COM["z1"], .05), FT.plan((0, 0, -.12), (0, 0, -1)))

    def nez(P):                                                                 # la plaque s'amincit vers le nez
        x = np.clip(P[:, 0], 0, 1.16); return (P[:, 2] - (.15 + .25 * np.sin(PI / 2 * x / 1.16))) * .93
    f = FT.union(FT.inter(lame, FT.plan((0, 0, .2), (0, 0, -1)), FT.plan((0, 0, 9.80), (0, 0, 1))), FT.inter(pied, FT.plan((0, 0, .32), (0, 0, -1)), FT.plan((0, 0, 2.55), (0, 0, 1))), r=.10); f = FT.union(FT.inter(plaque, nez, r=.03), f, r=.035)
    poches = [FT.cylindre((x, y, COM["z1"]), (x, y, 3.0), .285, .01) for x, y in VIS_COM]
    puits = [FT.cylindre((x, y, .30), (x, y, .55), .180, .0) for x, y in VIS_COM]
    return FT.coule(FT.moins(FT.moins(f, *poches, r=.02), *puits), (-.053, -1.093, -.12), (8.5, 1.08, 9.8), nom, 2900, BL, M, pas=.045)


def vhf_tube(M):
    """tube horizontal : nez arrondi, cylindre, puis cone jusqu'au bout coupe droit."""
    r = .27; x0 = COM["x_tube"]; w = np.radians(np.linspace(0, 90, 7)); P = [(x0 + r - r * math.cos(q), r * math.sin(q)) for q in w] + [(9.28, r), (11.5, .232), (13.8, .180), (16.10, .128), (16.21, .122), (16.27, .085), (16.27, 0)]; return revolution(P, 20, BL, seuil=50).T(M @ repere((0, 0, COM["zt"]), (1, 0, 0), (0, 0, 1)))


def vhf_bande(M, e=.016):
    """bande de protection du bord d'attaque, en leger relief : 1 po de large, pied arrondi."""
    xa, xb, t = lame_com(); R = []
    for z, k in ((.62, .30), (.70, .62), (.82, .82), (1.0, .95), (1.3, 1.0), (2.1, 1.0), (4.6, 1.0), (7.1, 1.0), (9.25, 1.0), (9.45, .97), (9.56, .80)):
        a, b = xa(z), xb(z); c = b - a; l = 1.02 * k; s = l / c * (1 - np.cos(np.linspace(0, PI / 2, 8))) ; h = forme_com(s) * t(z); x = a + s * c; ex = np.r_[a - e, x[1:]]; H = np.stack([ex, h + e * np.r_[0, np.ones(7)], np.full(8, z)], 1); B = H * (1, -1, 1); i0 = np.stack([x + np.r_[.05, np.zeros(7)], np.maximum(h - .02, 0), np.full(8, z)], 1)[::-1]; i1 = i0 * (1, -1, 1); R.append(np.r_[B[::-1], H[1:], i0, i1[::-1][1:]])
    return lofte(np.array(R), BL).T(M)


# ------------------------------------------------------------------ balise de detresse : fouet Artex 110-338
ELT_AXE = (np.array([-7.53, 31.0, -277.9]), np.array([-9.95, 45.0, -290.5]))      # deux points de l'axe de la tige, ajustes sur cinq photos calees


def elt():
    """repere local (Z normale a la peau), pied conique, tige a embout arrondi, contour de la collerette."""
    A, B = ELT_AXE; t = (B - A) / np.linalg.norm(B - A); q = np.linspace(-1.5, 1.5, 61); P = A + q[:, None] * t; h = P[:, 1] - S.toit(P[:, 0], P[:, 2])[:, 1]; k = float(np.interp(0, h, q)); O = A + k * t; X, N = sur_peau([O[0]], [O[2]]); M = repere(X[0], N[0], (0, 0, -1)); D = np.linalg.inv(M)[:3, :3] @ t; D = D / D[2]
    # deux bords du cone dans le plan (x, z) local, x compte depuis l'axe de la tige au ras de la peau : bord avant droit, bord arriere creux
    u = np.array([D[0], D[1], 1.0]); u /= np.linalg.norm(u); g = np.array([D[0], D[1], 1.0]) * 4.06; r = .268; q = np.array([u[2], 0, -u[0]]) / math.hypot(u[0], u[2]) * r; ha, hb = g - q, g + q
    K = np.array([(.11, -.42, .11, 3.52, .56), (.17, -.36, .30, 3.36, .505), (.36, -.27, .72, 3.15, .455), (.95, 0, 1.40, 3.02, .405), (1.75, 0, 2.20, 2.98, .360), (2.70, 0, 2.95, 3.08, .318), (3.60, 0, 3.52, 3.30, .284), (ha[2], ha[0], hb[2], hb[0], r)]); m = (K[-1, 1] + .27) / (K[-1, 0] - .36); K[3:7, 1] = -.27 + (K[3:7, 0] - .36) * m
    K = lisse1(np.arange(8), K, np.linspace(0, 7, 15)); R = [anneau((q[1], D[1] * (q[0] + q[2]) / 2, q[0]), (q[3], D[1] * (q[0] + q[2]) / 2, q[2]), q[4], ovale, s=corde(12)) for q in K]; return M, lofte(R, BL), D, u, g


def contour_elt(e=0.0):
    x0, x1, w = -.70 + e, 3.72 - e, .98 - e; return anneau((x0, 0, 0), (x1, 0, 0), w, lambda s: ovale(s) ** .82, s=corde(20))[:, :2]


VIS_ELT = [(.40, .67), (.40, -.67), (2.12, .72), (2.12, -.72)]                         # deux par cote, relevees sur N90KJ


# ------------------------------------------------------------------ radiobalise de marquage DM N27-3 : bande blanche a nervure, flanc bas droit
VIS_MARK = [(x, s * .66) for x in (1.22, 7.45, 13.68) for s in (1, -1)]


def contour_marker(e=0.0):
    """14,9 x 1,87 po, bouts en pointe arrondie."""
    return np.array(adouci([(e, -.30), (.62 + e * .4, -.935 + e), (14.28 - e * .4, -.935 + e), (14.9 - e, -.30), (14.9 - e, .30), (14.28 - e * .4, .935 - e), (.62 + e * .4, .935 - e), (e, .30)], [.30, .22, .22, .30, .30, .22, .22, .30], 20))


def marker(nom):
    """repere : X vers l'arriere, Z normale a la peau ; semelle mince, nervure debout a grands conges, six vis."""
    P, N = sur_peau([-19.55, -19.55], [-75.05, -89.95], True); X = P[1] - P[0]; N = N.mean(0); M = repere(P[0], N - (N @ X) * X / (X @ X), X); I = np.eye(4)
    s = FT.inter(FT.prisme(contour_marker(), I, -.5, .115, .04), FT.plan((0, 0, -.12), (0, 0, -1))); B = repere((0, .19, 0), (0, -1, 0), (1, 0, 0)); sg = float((B @ np.array([0, 1, 0, 0]))[2]); C = [(x, y * sg) for x, y in adouci([(.24, .03), (14.66, .03), (14.50, 1.20), (.40, 1.20)], [0, 0, .34, .34], 15)]
    n = FT.prisme(C, B, 0.0, .38, .16); f = FT.union(s, n, r=.30); f = FT.inter(f, FT.prisme(contour_marker(), I, -1, 3, .02)); t_ = [FT.cylindre((x, y, .02), (x, y, 1.5), .185, .0) for x, y in VIS_MARK]; chambre = [FT.cylindre((x, y, .115), (x, y, 1.6), .27, .02) for x, y in VIS_MARK]
    return FT.coule(FT.moins(FT.moins(f, *chambre, r=.03), *t_), (-.03, -.957, -.12), (14.93, .94, 1.2), nom, 2100, BL, M, pas=.05), M


# ------------------------------------------------------------------ troisieme VHF : fouet coude, sur l'axe du ventre
VIS_COM3 = [(1.45, .55), (1.45, -.55), (3.30, .57), (3.30, -.57)]


def contour_com3():
    return anneau((0, 0, 0), (4.47, 0, 0), .86, lambda s: goutte(s, .55, 1.8, .8, 2.0), s=corde(18))[:, :2]


def com3():
    """sections entre les deux bords releves sur F-HAHF et N330KT, tournees jusqu'au manchon horizontal, puis tige de 4,5 mm."""
    n0 = lambda a: float(sur_peau([0.0], [a], True)[0][0, 1]); f = lambda a, y: np.array([0.0, y, a]); y0 = n0(-103.3)
    # (bord d'attaque a, y), (bord de fuite a, y), demi-epaisseur, melange semelle -> lame
    L = [((-101.12, y0 - .06), (-105.20, y0 - .06), .42, 1), ((-101.14, y0 - .10), (-105.16, y0 - .10), .385, 1), ((-101.19, y0 - .15), (-105.08, y0 - .15), .335, .8), ((-101.28, y0 - .25), (-104.99, y0 - .25), .295, .5), ((-101.45, -26.62), (-104.93, -26.66), .27, .25), ((-101.78, -27.12), (-104.87, -27.15), .21, 0), ((-102.12, -27.62), (-104.94, -27.70), .185, 0), ((-103.02, -28.95), (-105.14, -28.95), .170, 0), ((-103.78, -30.1), (-105.33, -30.1), .160, 0), ((-104.90, -31.8), (-105.80, -31.75), .150, 0), ((-105.62, -32.90), (-106.24, -32.62), .148, 0), ((-105.90, -33.27), (-106.38, -32.93), .147, 0), ((-106.12, -33.49), (-106.50, -33.12), .146, 0), ((-106.36, -33.60), (-106.62, -33.24), .146, 0), ((-106.62, -33.64), (-106.76, -33.33), .146, 0), ((-107.0, -33.655), (-107.02, -33.355), .146, 0), ((-108.55, -33.70), (-108.55, -33.40), .146, 0), ((-108.62, -33.665), (-108.62, -33.44), .110, 0)]
    K = np.array([(*p, *q, w, m, min(1, max(0, (i - 8) / 3))) for i, (p, q, w, m) in enumerate(L)]); j = np.r_[0:4, np.linspace(3, 15, 25)[1:], 16, 17]; K = lisse1(np.arange(len(K)), K, j)
    R = [anneau(f(k[0], k[1]), f(k[2], k[3]), k[4], (lambda s, m=k[5], o=k[6]: m * goutte(s, .52, 1.8, .8, 2.0) + (1 - m) * ((1 - o) * profil(s, .32, .45, .06) + o * ovale(s))), (1, 0, 0), s=corde(11)) for k in K]
    M = assise(0, -100.98, -105.45, True); c = contour_com3(); q = bloc(c, -.14, .115, .03, BL, trous=[cercle(x, y, .125, 14) for x, y in VIS_COM3]).T(M)
    t = balaye([(0, -33.55, -108.5), (0, -33.60, -110.5), (0, -33.70, -114.0), (0, -33.80, -117.38), (0, -33.803, -117.45)], [.09, .09, .089, .088, .06], 12, BL); return M, lofte(R, BL) + t + q


# ------------------------------------------------------------------ radioaltimetres Sensor Systems S67-2002 : plaque affleurante de 93 x 89 mm
VIS_RA = [(sx * 1.45, sy * 1.375) for sx in (1, -1) for sy in (1, -1)]


def radioalt(a):
    """repere au centre, X vers l'arriere."""
    M = assise(0, a + 1.825, a - 1.825, True) @ tra(1.825, 0, 0); return M, bloc(rect(3.65, 3.50, .32, pas=15), -.12, .15, .085, BL, trous=[cercle(x, y, .20, 16) for x, y in VIS_RA]).T(M)


# ------------------------------------------------------------------ ailette (strake) sous le flanc gauche : corniere en T collee, 188 x 46 mm
AIL = dict(a0=-108.65, a1=-116.05, y0=-22.60, y1=-22.85, w=1.81, v=1.10)


def ailette():
    """semelle collee sur la peau (lobe arriere) et lame de 2 mm perpendiculaire. Rend la semelle (objet) et la lame (Piece)."""
    q = AIL; k = T.Carte(130.0); H = k.flanc([(q["a0"], q["y0"]), (q["a1"], q["y1"])], 1); e = H[1] - H[0]; l = float(np.linalg.norm(e)); e = e / l; n = np.array([e[1], -e[0]]); n = n if n[0] < 0 else -n      # n : vers le ventre
    C = adouci([(0, 0), (l + .26, 0), (l + .26, .66), (l, .92), (l, q["w"]), (0, q["w"])], [.31, .33, .30, .16, .31, .31], 18); C = np.array([H[0] + x * e + y * n for x, y in C])
    s = T.tole("EQ_AILETTE_SEMELLE", k, C, d0=-.03, d1=.07, maille=(.9, 2.2), biseau=.022, fin="fuselage_ext", fin_dos="fuselage_ext", bord=(.8, 1.8))
    P = np.array([H[0] + q["v"] * n, H[0] + l * e + q["v"] * n]); X, N = k.point(P), k.normale(P).mean(0); L = X[1] - X[0]; lg = float(np.linalg.norm(L)); M = repere(X[0], np.cross(N - (N @ L) * L / lg ** 2, L), L); sg = float((M @ np.array([0, 1, 0, 0]))[:3] @ N); D = [(0, .0), (lg, .0), (lg - .02, 2.80), (.72, 2.22), (.42, 2.02)]
    D = adouci(D, [0, 0, .10, .22, .22], 20); p = bloc([(x, y * sg) for x, y in D], -.04, .04, .018, "fuselage_ext", bas=.018); g = []                      # petit conge de pliage de chaque cote de la lame
    for c in (1, -1): F_ = [(0.0, .055), (0, .20), (.035 * c, .20), (.055 * c, .125), (.13 * c, .074), (.13 * c, .055)]; g.append(extrusion([(y * 1.0, z) for z, y in F_], .03, lg - .03, fin="fuselage_ext").T(M @ repere((0, 0, 0), (1, 0, 0), (0, sg, 0))))
    return s, p.T(M) + somme(g)


# ------------------------------------------------------------------ prises statiques : disque d'aluminium a deux trous
def prise(c):
    """disque affleurant biseaute, deux trous traversants, fond noir derriere la peau."""
    k = TR.carte_stat(c); a, y = TR.STATIQUE[c]; co = 1 if c == "g" else -1; M = T.reperes(k, k.flanc([(a, y)], co))[0]; h = -co; t = [(.04, .235 * h), (-.08, -.29 * h)]
    d_ = bloc(cercle(0, 0, .90, 48), -.035, .050, .035, "alu_poli_ext", trous=[cercle(p, q, .066, 12) for p, q in t], fin_haut="alu_brosse"); f = revolution([(-.30, 0), (-.30, .44), (-.065, .44), (-.065, 0)], 20, "interieur_noir"); return (d_ + f).T(M), M


# ------------------------------------------------------------------ trappe de la balise de detresse
def trappe_elt():
    """panneau affleurant, loquet en deux parties, feuillure et tole d'appui derriere."""
    k = TR.carte_elt(); q = lambda L_, R, e=0.0: T.decale(T.direct(T.arrondi(k.flanc(L_, -1), R, .05)), e); ar = [(-307.95, 17.90), (-306.83, 17.84), (-306.83, 18.36), (-307.95, 18.42)]; av = [(-306.79, 17.74), (-305.95, 17.69), (-305.95, 18.34), (-306.79, 18.39)]
    tr = [(-307.97, 17.88), (-306.80, 17.82), (-306.80, 17.72), (-305.93, 17.67), (-305.93, 18.36), (-306.80, 18.41), (-307.97, 18.44)]
    o = T.tole("EQ_TRAPPE_ELT", k, TR.contour_elt(-TR.JEU), [q(tr, [.10, .02, .03, .15, .15, .03, .10])], d0=-.05, d1=0.0, maille=(1.4, 1.8), biseau=.010, bord=(.8, .8)); C = TR.contour_elt()
    f = T.moulure(k, C, [(-.42, -.115), (.50, -.115), (.50, -.063), (-.42, -.063)], "joint_noir", bord=(.9, .9)); L = []
    L.append(T.tole("EQ_LOQUET_AR", k, q(ar, .08), d0=-.055, d1=.006, maille=(.6, .8), biseau=.014, fin="inox_poli", fin_dos="inox")); L.append(T.tole("EQ_LOQUET_AV", k, q(av, .14), d0=-.055, d1=.010, maille=(.6, .8), biseau=.018, fin="inox_poli", fin_dos="inox"))
    b = T.tole("EQ_LOQUET_FOND", k, q(tr, .05, .10), d0=-.30, d1=-.068, maille=(1.0, 1.4), biseau=.01, fin="interieur_noir", fin_dos="interieur_noir"); return o, f, L, b


# ------------------------------------------------------------------ grille du condenseur : plaque embouti a dix ouies ouvertes vers le nez
HAUTS = [(-280.1, -3.3), (-281.05, -3.1), (-282.0, -2.9), (-283.0, -2.7), (-283.95, -2.5), (-285.5, -2.2), (-286.4, -2.0), (-287.4, -1.8), (-288.4, -1.6), (-289.35, -1.4)]      # haut et bas de chaque fente, du nez vers la queue [M]
BASF = [(-280.4, -8.85), (-281.3, -8.6), (-282.3, -8.45), (-283.3, -8.25), (-284.3, -8.05), (-285.8, -7.8), (-286.8, -7.6), (-287.75, -7.35), (-288.8, -7.2), (-289.8, -7.0)]
VIS_GRILLE = [(-289.98, -1.10), (-288.87, -1.1), (-287.6, -1.32), (-286.4, -1.55), (-285.2, -1.8), (-284.0, -2.05), (-282.8, -2.25), (-281.6, -2.5), (-280.4, -2.75), (-290.57, -2.3), (-290.62, -3.5), (-290.73, -4.7), (-290.81, -5.95), (-290.56, -7.16), (-279.6, -3.45), (-279.6, -4.75), (-279.65, -6.1), (-279.73, -7.4), (-280.0, -8.65),
              (-289.7, -7.5), (-288.6, -7.7), (-287.4, -7.97), (-286.1, -8.2), (-284.9, -8.45), (-283.7, -8.65), (-282.45, -8.85), (-281.2, -9.07)]      # lues sur N90KJ, sauf le milieu et le bas des deux petits cotes [E]
OUIE = dict(h=.31, fente=.14, lip=.257, plat=.50, pied=.92, b0=1.05, b1=.70)


def grille(ep=.05, d1=.055):
    """plaque et ouies d'un seul tenant : domaine plat triangule autour de deux fenetres, grille reguliere dans les fenetres, meme peau decalee pour l'epaisseur, chants des fentes."""
    k = TR.carte_grille(); C = T.serre(T.propre(TR.contour_grille()), .8, .8); Ci = T.decale(C, -.022); c0 = Ci.mean(0); Ci = c0 + (Ci - c0) * (1 + 8e-6 * ((Ci - c0) ** 2).sum(1, keepdims=True)); U0, U1 = k.flanc(HAUTS, -1), k.flanc(BASF, -1); q = OUIE; G = []; LV = []
    for g in (slice(0, 5), slice(5, 10)):
        A, B = U0[g], U1[g]; E = np.polyfit(np.arange(5), A, 1)[0] / 2 + np.polyfit(np.arange(5), B, 1)[0] / 2; v = (B - A).mean(0); o = (A - np.arange(5)[:, None] * E).mean(0); l = np.linalg.norm(v); ev = v / l; es = np.array([ev[1], -ev[0]]); es = es * np.sign(es @ E)      # chaque ouie est un rectangle, decale le long de la fente
        lignes = np.r_[np.linspace(0, q["b0"], 5), [(q["b0"] + l - q["b1"]) / 2], np.linspace(l - q["b1"], l, 5)]; w = q["pied"] - q["plat"]; cols = q["plat"] + w * np.linspace(0, 1, 5)
        H = lambda s, z, w=w, l=l: q["h"] * ((np.maximum((q["pied"] - s) / w, 1e-6)) ** -8 + (np.maximum(z / q["b0"], 1e-6)) ** -8 + (np.maximum((l - z) / q["b1"], 1e-6)) ** -8 + 1) ** (-1 / 8)
        lip = q["fente"] + (q["lip"] - q["fente"]) * H(np.full(len(lignes), q["lip"]), lignes) / q["h"]; r = q["fente"] / 2; an = np.linspace(PI, 0, 7)[1:-1]
        for i in range(5):                                                      # fenetre de l'ouie dans la plaque, puis ses noeuds (lignes, colonnes)
            pt = lambda s, z, oi=o + i * E, es=es, ev=ev: oi + np.asarray(s, float)[..., None] * es + np.asarray(z, float)[..., None] * ev
            cz = lambda c, l=l: .0012 * 4 * (c - q["fente"]) * (q["pied"] - c) / (q["pied"] - q["fente"]) ** 2; cs = lambda z, l=l: .0012 * 4 * z * (l - z) / l ** 2      # cotes cintres d'un millieme vers la plaque : pas de triangle plat entre points alignes
            G.append(np.array([pt(0.0, 0.0)] + [pt(r + r * math.cos(x), -r * math.sin(x)) for x in an] + [pt(c, -cz(c)) for c in np.r_[q["fente"], cols]] + [pt(cols[-1] + cs(z), z) for z in lignes[1:-1]] + [pt(c, l + cz(c)) for c in np.r_[q["fente"], cols][::-1]] + [pt(r + r * math.cos(x), l + r * math.sin(x)) for x in an[::-1]] + [pt(-cs(z), z) for z in lignes[::-1][:-1]]))
            S_ = np.c_[lip, np.tile(cols, (len(lignes), 1))]; Z = np.tile(lignes[:, None], (1, S_.shape[1])); h = H(S_, Z); h[0] = h[-1] = 0; h[:, -1] = 0; e = 1e-3; dn = [(H(S_ + e, Z) - H(S_ - e, Z)) / (2 * e), (H(S_, Z + e) - H(S_, Z - e)) / (2 * e)]; LV.append((pt(S_, Z), h, dn, es, ev))
    V2, Tr, bo, _ = T.triangule(Ci - c0, [w_ - c0 for w_ in G] + [k.flanc([x], -1)[0] - c0 + np.array(cercle(0, 0, .126, 10)) for x in VIS_GRILLE], (1.3, 1.6)); V2 = V2 + c0; UV2 = np.zeros((len(V2) + 2000, 2)) + 1e6; UV2[:len(V2)] = V2; nu = len(V2); hh = [0.0] * len(V2); FA = [tuple(int(i) for i in f) for f in Tr]; ND = {}      # ND : pente (u, a) au noeud, par face d'ouie
    for P, h, (hs, hz), es, ev in LV:
        det = es[0] * ev[1] - es[1] * ev[0]; I = np.empty(h.shape, int); n0, n1 = h.shape
        for i in range(n0):
            for j in range(n1):
                e_ = np.abs(UV2[:nu] - P[i, j]).max(1); x = int(np.argmin(e_))                 # couture par proximite : la triangulation rend des points en simple precision
                if e_[x] > .004: x = nu; UV2[nu] = P[i, j]; nu += 1; hh.append(float(h[i, j]))
                I[i, j] = x; gu = (hs[i, j] * ev[1] - hz[i, j] * es[1]) / det, (-hs[i, j] * ev[0] + hz[i, j] * es[0]) / det; ND[x] = gu
        for i in range(n0 - 1):
            for j in range(n1 - 1):
                a, b, c, d_ = I[i, j], I[i, j + 1], I[i + 1, j + 1], I[i + 1, j]; m = [(a, b, c), (a, c, d_)] if i >= n0 // 2 else [(a, b, d_), (b, c, d_)]
                if det < 0: m = [x[::-1] for x in m]
                FA += [tuple(int(z) for z in x) for x in m]
    UV2 = UV2[:nu]; hh = np.array(hh); X0, N0 = k.point(UV2), k.normale(UV2); eu = k.point(UV2 + (.02, 0)) - X0; ea = k.point(UV2 + (0, .02)) - X0; eu /= np.linalg.norm(eu, axis=1, keepdims=True); ea /= np.linalg.norm(ea, axis=1, keepdims=True); NL = N0.copy()
    for i, (gu, ga) in ND.items(): NL[i] = N0[i] - gu * eu[i] - ga * ea[i]
    NL /= np.linalg.norm(NL, axis=1, keepdims=True); plat = len(Tr); n = len(UV2); haut = X0 + (d1 + hh)[:, None] * N0; dos = haut - ep * NL; b0 = set(int(i) for i in bo[0]); q3 = {}
    ext = np.array([T.decale(V2[bo[0]], .022)]).reshape(-1, 2); Xe, Ne = k.point(ext), k.normale(ext); V = [haut, dos, Xe + (d1 - .022) * Ne, Xe + (d1 - ep) * Ne]; ie = {int(b): i for i, b in enumerate(bo[0])}; m = len(ext)
    F_ = list(FA) + [f[::-1] for f in [tuple(i + n for i in f) for f in FA]]; Nn = []; Uv = []
    for t_, f in enumerate(FA):
        for i in f: Nn.append(N0[i] if t_ < plat else NL[i]); Uv.append(UV2[i])
    for t_, f in enumerate(FA):
        for i in f[::-1]: Nn.append(-(N0[i] if t_ < plat else NL[i])); Uv.append((UV2[i] - UV2.mean(0)) * (-.35, .35) + (40, UV2[:, 1].mean()))
    cote = {}
    for f in FA:
        for i in range(3): cote[(f[i], f[(i + 1) % 3])] = cote.get((f[i], f[(i + 1) % 3]), 0) + 1
    libre = [(a, b) for (a, b) in cote if (b, a) not in cote]; suiv = dict(libre)
    if len(suiv) != len(libre) or max(cote.values()) > 1: raise RuntimeError("grille : couture ratee (%d aretes libres, %d departs, %d aretes doublees)" % (len(libre), len(suiv), sum(v > 1 for v in cote.values())) + str([(np.round(UV2[a], 3).tolist(), [np.round(UV2[y], 3).tolist() for x, y in libre if x == a]) for a in {x for x, _ in libre if sum(1 for z, _ in libre if z == x) > 1}]))
    VV = np.concatenate(V); vus = set(); dec = 60.0
    for d0 in list(suiv):
        if d0 in vus: continue
        L_ = [d0]; vus.add(d0)
        while suiv[L_[-1]] != d0: L_.append(suiv[L_[-1]]); vus.add(L_[-1])
        s = 0.0; ex = L_[0] in b0
        for a, b in zip(L_, L_[1:] + L_[:1]):
            lg = float(np.linalg.norm(haut[b] - haut[a])); bandes = [((a, 0), (b, 0), (2 * n + ie[a], .03), (2 * n + ie[b], .03)), ((2 * n + ie[a], .03), (2 * n + ie[b], .03), (2 * n + m + ie[a], .06), (2 * n + m + ie[b], .06)), ((2 * n + m + ie[a], .06), (2 * n + m + ie[b], .06), (a + n, .08), (b + n, .08))] if ex else [((a, 0), (b, 0), (a + n, .05), (b + n, .05))]
            for (i, z0), (j, _), (i2, z1), (j2, _) in bandes:
                f = (j, i, i2, j2); no = np.cross(VV[i] - VV[j], VV[i2] - VV[i]); no = no / max(np.linalg.norm(no), 1e-9); F_.append(f); Nn += [no] * 4; Uv += [(s + lg, dec + z0), (s, dec + z0), (s, dec + z1), (s + lg, dec + z1)]
            s += lg
        dec += .15
    return T._objet("EQ_GRILLE", VV, F_, np.array(Nn), np.array(Uv, float) + (20, 300), ["alu_poli_ext"] * len(F_)), k


def caisson_grille():
    """caisson noir derriere la grille : parois et fond."""
    k = TR.carte_grille(); C = TR.contour_grille(-.36); p = T.moulure(k, C, [(0, -1.62), (.05, -1.62), (.05, -.055), (0, -.055)], "interieur_noir", bord=(1.4, 1.6)); return p, T.tole("EQ_GRILLE_FOND", k, TR.contour_grille(-.34), d0=-1.68, d1=-1.60, maille=(3, 4), biseau=.01, fin="interieur_noir", fin_dos="interieur_noir", bord=(1.6, 1.8))


# ------------------------------------------------------------------ entree d'air de secours RAM AIR : tole perforee ronde devant le pare-brise droit
def ram_air():
    k = TR.carte_ram(); o = k.dessus([(TR.RAM["x"], TR.RAM["a"])]); M = T.reperes(k, o)[0]; R = TR.RAM["R"]; g = np.arange(-5, 6) * .212; H = [(x, y) for x in g for y in g if math.hypot(x, y) < R - .17]
    p = extrusion(cercle(0, 0, R - .022, 48), -.062, -.018, [cercle(x, y, .070, 8, 22.5) for x, y in H], "fuselage_ext", "fuselage_ext"); g = [i for i, f in enumerate(p.f) if max(p.v[j][2] for j in f) > -.05]; p.f, p.uv, p.m = [p.f[i] for i in g], [p.uv[i] for i in g], [p.m[i] for i in g]; b = tube(-.19, -.064, R - .16, R + .10, 32, "primaire_vert", .012); c = revolution([(-1.7, 0), (-1.7, R + .02), (-.185, R + .02), (-.185, R - .05), (-1.64, R - .05), (-1.64, 0)], 24, "interieur_noir"); return p.T(M), (b + c).T(M), len(H)


# ------------------------------------------------------------------ plaques rapportees
def rivet(r=.10):
    """rivet aveugle : tete bombee, tige creuse sombre."""
    return revolution([(-.012, r), (.010, r), (.030, r * .82), (.043, r * .45), (.043, r * .33), (.012, r * .28), (.012, 0)], 10, "alu_brosse", seuil=60, fins=["alu_brosse"] * 5 + ["fond_vis"])


def lisible(y, a, cote):
    """repere d'une plaque ou d'une etiquette de flanc : X dans le sens de lecture, Y vers le haut, Z sortante."""
    P, N = sur_flanc([y], [a], cote); return repere(P[0], N[0], (0, 0, -cote))


def plaque(nom, theta0, a, y, l, h, cote, r=.10, fin="plaque_alu", ep=.040):
    """plaque mince rectangulaire posee sur la peau du flanc, bords horizontaux. Rend l'objet et ses quatre rivets."""
    k = T.Carte(theta0); M = lisible(y, a, cote); q = lambda C: k.de_points(en_h(M, np.c_[C, np.zeros(len(C))])); p = T.tole(nom, k, T.direct(q(np.array(rect(l, h, r, pas=30)))), d0=-.022, d1=ep, maille=(1.2, 1.6), biseau=.012, fin=fin, fin_dos=fin, bord=(1.0, 1.4))
    return p, T.seme(rivet(), T.reperes(k, q(np.array([(sx * (l / 2 - .20), sy * (h / 2 - .19)) for sx in (1, -1) for sy in (1, -1)])), ep))


# ------------------------------------------------------------------ etiquettes et marquages
def _etiquettes():
    """places calculees sur la peau. Sens de lecture : flanc gauche vers l'arriere, flanc droit vers le nez ; sous le ventre, nez en haut."""
    L = []; f = lambda n: [float(x) for x in n]
    for c in "dg":
        a, y = TR.STATIQUE[c]; co = 1 if c == "g" else -1; k = TR.carte_stat(c); o = k.flanc([(a, y)], co) + (co * .985, 0); P, N = k.point(o)[0], k.normale(o)[0]
        L.append(dict(nom="keep_clean_" + c, sur="PEAU_AR_" + c.upper(), o=f(P), n=f(N), x=(0, 0, -co), l=2.86, h=1.10, libelle="KEEP CLEAN : ne pas boucher la prise statique " + ("gauche" if co > 0 else "droite"), ref="[P] N90KJ, N961PG"))
    P, N = sur_flanc([17.83], [-304.505], -1); L.append(dict(nom="elt_ici", sur="EQ_TRAPPE_ELT", o=f(P[0]), n=f(N[0]), x=(0, -.134, 1), l=2.72, h=1.80, libelle="Triangle rouge de la balise de détresse : ELT LOCATED HERE", ref="[O] manuel, plaque 30 ; [M] N90KJ"))
    P, N = sur_flanc([14.6], [-351.1], 1); L.append(dict(nom="plaque_constructeur", sur="EQ_PLAQUE_CONSTRUCTEUR", o=f(P[0]), n=f(N[0]), x=(0, 0, -1), l=3.28, h=2.28, libelle="Plaque du constructeur : type et certificat, numéro de série laissé vide", ref="[P] F-HAHF, OE-EMH", rug=.4))
    P, N = sur_peau([0, 0], [-138.8, -162.6], True)
    for i in (0, 1): L.append(dict(nom="radioalt_%d" % (i + 1), sur="EQ_RADIOALT_%d" % (i + 1), o=f(P[i]), n=f(N[i]), x=(1, 0, 0), l=2.3, h=3.36, libelle="Radioaltimètre : flèche vers l'avant et consigne DO NOT PAINT", ref="[O] S67-2002"))
    P, N = sur_flanc([-20.55], [-74.80], 1); L.append(dict(nom="cric_avant", sur="PEAU_AV_V", o=f(P[0]), n=f(N[0]), x=(0, 0, -1), l=1.98, h=2.02, libelle="Repère jaune du point de levage avant", ref="[M] F-HAHF et N330KT"))
    for i, (co, a, y, s) in enumerate(((1, -74.92, 3.57, "PEAU_AV_G"), (-1, -74.34, 3.63, "PEAU_PANNEAU_DROIT"), (1, -194.6, .95, "PEAU_MI_G"), (-1, -221.5, .08, "PEAU_MI_D"))):
        P, N = sur_flanc([y], [a], co); L.append(dict(nom="point_jaune_%d" % (i + 1), sur=s, o=f(P[0]), n=f(N[0]), x=(0, 0, -co), l=.62, h=.62, forme="disque", libelle="Point jaune de repérage, peint sur la peau", ref="[M] trois photos calées"))
    return L


# ------------------------------------------------------------------ assemblage
def pieces():
    L = []; d = lambda p, nom, lib, ref, ecl, **k: L.append(dict(dict(p=p, nom=nom, os_="FUSELAGE", libelle=lib, ref=ref, eclate=ecl, atlas="Q", densite=1.25), **k))
    # ---- toit
    xp = transpondeur(); sx = semelle_xpdr(); H = (0, 12, 0); B = (0, -12, 0); M = assise(0, -147.75, -152.5); d(xp.T(M) + cordon(M, sx), "EQ_XPDR_TOIT", "Antenne du transpondeur, sur le toit : lame blanche collée au mastic", "[M] quatre photos calées, [O] KA 61", H)
    V = []; GP = []
    for nom, x, h, lib in (("EQ_GPS_G", 1.77, .83, "Antenne GPS de gauche (GPS et météo par satellite)"), ("EQ_GPS_D", -1.77, .78, "Antenne GPS de droite")):
        M = assise(x, -159.35, -164.05) @ tra(2.35, 0, 0); d(gps(nom, M, h + .06), nom, lib, "[M] [O] GA 36 et GA 37", H); GP.append(cordon(M, contour_gps())); V.append(T.seme(vis(.34), [M @ tra(a, b, h + .06 - .40) @ rot("Z", 25 * i) for i, (a, b) in enumerate(VIS_GPS)]))
    M1 = assise(0, -185.0, -190.63); o = tas("EQ_TAS_TOIT", M1); d(o, "EQ_TAS_TOIT", "Antenne de détection du trafic, sur le toit : deux lames parallèles", "[M] [O] GA 58", H); GP.append(cordon(M1, contour_tas())); V.append(T.seme(vis(.32), [M1 @ tra(a, b, .335) @ rot("Z", 31 * i) for i, (a, b) in enumerate(VIS_TAS)]))
    M = assise(0, -211.53, -215.07) @ tra(1.77, 0, 0); d(iridium("EQ_IRIDIUM", M), "EQ_IRIDIUM", "Antenne du téléphone par satellite Iridium : pastille ronde", "[M] [O] CI 490-490", H); GP.append(cordon(M, cercle(0, 0, 1.77, 40))); V.append(T.seme(vis(.36), [M @ tra(1.43 * math.cos(w), 1.43 * math.sin(w), .45) @ rot("Z", 57 * i) for i, w in enumerate(np.radians([45, 135, 225, 315]))]))
    MC = assise(0, -224.6, -229.5); o2 = vhf("EQ_COM2_LAME", MC); d(o2, "EQ_COM2_LAME", "Antenne VHF n° 2, sur le toit : lame inclinée vers l'arrière et pied à six vis", "[M] six photos, [O] Chelton 16-21", (0, 16, 0)); d(vhf_tube(MC) + vhf_bande(MC), "EQ_COM2_TUBE", "Antenne VHF n° 2 : tube horizontal en bout de lame et bande de bord d'attaque", "[M] [O] Chelton 16-21", (0, 22, 0)); GP.append(cordon(MC, contour_com())); V.append(T.seme(vis(.33), [MC @ tra(a, b, .398) @ rot("Z", 41 * i) for i, (a, b) in enumerate(VIS_COM)]))
    # ---- balise de detresse
    ME, cone, D, u, g = elt(); r = bloc(contour_elt(), -.14, .155, .035, BL, trous=[cercle(x, y, .135, 14) for x, y in VIS_ELT])
    pied = r + cone; Q = repere(g - .10 * u, u, (0, 1, 0)); l = float(np.linalg.norm(np.linalg.inv(ME) @ np.r_[ELT_AXE[1], 1] - np.r_[g, 1])) + .10
    tige_ = revolution([(0, 0), (0, .255), (.13, .255), (.16, .225), (.16, .172), (l * .55, .166), (l - .55, .160), (l - .52, .195), (l - .47, .208), (l - .20, .212), (l - .10, .190), (l - .03, .125), (l, 0)], 18, BL, seuil=50).T(Q)
    d((pied + tige_).T(ME) + cordon(ME, contour_elt()), "EQ_ELT_ANTENNE", "Antenne de la balise de détresse : fouet blanc sur pied conique, à droite du toit", "[M] cinq photos calées, [O] Artex 110-338", (-6, 14, 0)); V.append(T.seme(vis(.25), [ME @ tra(a, b, .152) @ rot("Z", 37 * i) for i, (a, b) in enumerate(VIS_ELT)]))
    # ---- ventre
    V2 = []; GV = []
    for nom, x, a0, lib in (("EQ_XPDR_VENTRE_G", 11.0, -109.75, "Antenne de transpondeur sous le ventre, côté gauche"), ("EQ_XPDR_VENTRE_D", -11.0, -109.75, "Antenne de transpondeur sous le ventre, côté droit"), ("EQ_DME", 0.0, -191.5, "Antenne du mesureur de distance (DME), sous le ventre")):
        M = assise(x, a0, a0 - 4.75, True); d(xp.T(M) + cordon(M, sx), nom, lib, "[M] [O] KA 61", B)
    M3, c3 = com3(); GV.append(cordon(M3, contour_com3())); V2.append(T.seme(vis(.23), [M3 @ tra(a, b, .112) @ rot("Z", 23 * i) for i, (a, b) in enumerate(VIS_COM3)])); d(c3, "EQ_COM3", "Antenne VHF n° 3, sous le ventre : lame coudée et fouet vers l'arrière", "[M] F-HAHF et N330KT à 0,1 in près ; [E] vis", B)
    M2 = assise(0, -213.75, -219.38, True); d(copie(o, "EQ_TAS_VENTRE", M1, M2), "EQ_TAS_VENTRE", "Antenne de détection du trafic, sous le ventre", "[M] [O] GA 58", B); GV.append(cordon(M2, contour_tas())); V2.append(T.seme(vis(.32), [M2 @ tra(a, b, .335) @ rot("Z", 31 * i) for i, (a, b) in enumerate(VIS_TAS)]))
    MD = assise(0, -233.5, -238.4, True); d(copie(o2, "EQ_COM1_LAME", MC, MD), "EQ_COM1_LAME", "Antenne VHF n° 1, sous le ventre : même lame, renversée", "[M] [O] Chelton 16-21", (0, -16, 0)); d(vhf_tube(MD) + vhf_bande(MD), "EQ_COM1_TUBE", "Antenne VHF n° 1 : tube horizontal en bout de lame et bande de bord d'attaque", "[M] [O] Chelton 16-21", (0, -22, 0)); GV.append(cordon(MD, contour_com())); V2.append(T.seme(vis(.33), [MD @ tra(a, b, .398) @ rot("Z", 41 * i) for i, (a, b) in enumerate(VIS_COM)]))
    o, MM = marker("EQ_MARKER"); d(o, "EQ_MARKER", "Antenne de radiobornes (marker) : bande blanche à nervure, bas du flanc droit", "[M] N961PG, [O] DM N27-3", (-8, -8, 0)); GV.append(cordon(MM, contour_marker())); V2.append(T.seme(vis(.32), [MM @ tra(a, b, .112) @ rot("Z", 43 * i) for i, (a, b) in enumerate(VIS_MARK)]))
    for i, a in enumerate((-138.8, -162.6)):
        M, p = radioalt(a); n = "EQ_RADIOALT_%d" % (i + 1); d(p, n, "Antenne %s du radioaltimètre : plaque blanche affleurante sous le ventre" % ("avant", "arrière")[i], "[M] [O] S67-2002", B); GV.append(cordon(M, rect(3.65, 3.50, .32, pas=15), .06, .05)); V2.append(T.seme(vis(.375), [M @ tra(x, y, .146) @ rot("Z", 29 * j) for j, (x, y) in enumerate(VIS_RA)]))
    s, l = ailette(); d(s, "EQ_AILETTE_SEMELLE", "Ailette sous le flanc gauche : semelle collée sur la peau", "[M] [O] MT-Propeller SB 28", (8, -8, 0)); d(l, "EQ_AILETTE_LAME", "Ailette : lame de 2 mm qui redresse l'écoulement de l'hélice à cinq pales", "[M] [O] MT-Propeller SB 28", (12, -12, 0))
    # ---- flancs
    for c, n, x in (("g", "gauche", 8), ("d", "droite", -8)): p, _ = prise(c); d(p, "EQ_STATIQUE_" + c.upper(), "Prise de pression statique %s : disque d'aluminium à deux trous" % n, "[M] N90KJ, N961PG", (x, 0, 0))
    o_, f, Lq, b = trappe_elt(); d(o_, "EQ_TRAPPE_ELT", "Trappe de la balise de détresse, à droite : panneau affleurant", "[M] N90KJ", (-12, 0, 0), densite=1.0); d(f, "EQ_TRAPPE_FEUILLURE", "Feuillure de la trappe de la balise", "[E]", (-4, 0, 0), densite=.7, niv=3)
    d(Lq[0], "EQ_LOQUET_AR", "Loquet affleurant de la trappe : palette", "[M] N90KJ", (-15, 0, 0)); d(Lq[1], "EQ_LOQUET_AV", "Loquet affleurant de la trappe : bouton", "[M] N90KJ", (-15, 0, 0)); d(b, "EQ_LOQUET_FOND", "Boîtier du loquet", "[E]", (-8, 0, 0), densite=.6, niv=2)
    o_, k = grille(); d(o_, "EQ_GRILLE", "Grille du condenseur de climatisation : plaque polie à dix ouïes", "[M] N90KJ, N961PG", (-10, -3, 0)); d(T.seme(vis(.26), [m @ rot("Z", 33 * i) for i, m in enumerate(T.reperes(k, k.flanc(VIS_GRILLE, -1), .055))]), "EQ_GRILLE_VIS", "Vis de la grille du condenseur", "[M] ; [E] côtés", (-13, -4, 0), niv=1, ouvert=1)
    p, b = caisson_grille(); d(p, "EQ_GRILLE_CAISSON", "Caisson derrière la grille du condenseur", "[E]", (-4, -1, 0), densite=.4, niv=3); d(b, "EQ_GRILLE_FOND", "Fond du caisson de la grille", "[E]", (-2, -1, 0), densite=.4, niv=3)
    o_, rv = plaque("EQ_PLAQUE_CONSTRUCTEUR", 80, -351.1, 14.6, 3.4, 2.4, 1); d(o_, "EQ_PLAQUE_CONSTRUCTEUR", "Plaque du constructeur, à gauche sous le plan horizontal", "[M] F-HAHF, OE-EMH", (8, 0, 0)); o_, rw = plaque("EQ_PLAQUE_IMMAT", -80, -352.3, 16.35, 4.1, 1.95, -1, fin="inox_poli"); d(o_, "EQ_PLAQUE_IMMAT", "Plaque d'inox gravée de l'immatriculation, laissée vierge", "[M] N90KJ, N961PG", (-8, 0, 0)); d(rv + rw, "EQ_PLAQUES_RIVETS", "Rivets aveugles des deux plaques", "[P]", (0, 0, -6), niv=1, ouvert=1)
    k = T.Carte(130.0); o_ = T.tole("EQ_PLAQUE_ECHELLE", k, T.direct(T.arrondi(k.flanc([(-118.7, -18.15), (-122.8, -18.25), (-122.8, -19.42), (-118.7, -19.32)], 1), .42, .10)), d0=-.022, d1=.050, maille=(.8, 1.4), biseau=.030, fin="alu_poli_ext", fin_dos="alu_poli_ext", bord=(.9, 1.2)); d(o_, "EQ_PLAQUE_ECHELLE", "Plaque d'appui de l'échelle, en métal poli, bas du flanc gauche", "[M] F-HAHF et N330KT", (8, -6, 0))
    # ---- nez
    p, c, n = ram_air(); d(p, "EQ_RAM_AIR", "Entrée d'air de secours RAM AIR : tôle perforée devant le pare-brise droit", "[R] place, [E] perforation", (0, 8, 0), ouvert=1); d(c, "EQ_RAM_AIR_CONDUIT", "Conduit de l'entrée d'air de secours", "[E]", (0, 3, 0), densite=.5, niv=3)
    d(somme(GP), "EQ_JOINTS_TOIT", "Filets de mastic blanc au pied des antennes du toit", "[P]", (0, 5, 0), niv=2); d(somme(GV), "EQ_JOINTS_VENTRE", "Filets de mastic blanc au pied des antennes du ventre", "[P]", (0, -5, 0), niv=2)
    d(somme(V), "EQ_VIS_TOIT", "Vis à empreinte cruciforme des antennes du toit", "[O] [P]", (0, 20, 0), niv=1, ouvert=1); d(somme(V2), "EQ_VIS_VENTRE", "Vis à empreinte cruciforme des antennes du ventre", "[O] [P]", (0, -20, 0), niv=1, ouvert=1)
    return L


DECORS = _etiquettes()

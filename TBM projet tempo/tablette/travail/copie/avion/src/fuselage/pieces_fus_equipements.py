# -*- coding: utf-8 -*-
"""Equipements exterieurs du fuselage : antennes du toit et du ventre, prises statiques, grille du condenseur, trappe de la balise de detresse, entree d'air de secours, plaques, ailette, marquages de service.
Repere local d'une antenne : origine au nez de la semelle, sur la peau ; X vers l'arriere, Z vers l'exterieur, Y = Z x X. Cotes en pouces.
Sources des formes : dessins et photos de fabricants (Chelton 16-21, GA 58, S67-2002, CI 490, Artex 110-338, Comant CI 105) ; antenne marker, grille, trappe, prises, plaques et RAM AIR relevees sur photos d'avions. Places : photos calees de F-HAHF, N330KT, N961PG, OE-EMH, N960DH, N4MD, N90KJ, N14NX.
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


def joint_plat(M, C, h, e=.04):
    """joint plat sombre pris entre la peau et une embase de contour C : bord en retrait de e, h d'epaisseur."""
    k, Q = carte_de(M, C); return T.moulure(k, Q, [(-.40, -.022), (-e, -.022), (-e, h + .012), (-.40, h + .012)], "joint_noir", bord=(9, 9))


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


def corde_goutte(m, n1, n2):
    """abscisses pour une semelle en goutte : serrees au nez, et a pas d'angle egal sur l'arrondi arriere."""
    return np.r_[m * (1 - np.cos(np.linspace(0, PI / 2, n1 + 1))), m + (1 - m) * np.sin(np.linspace(0, PI / 2, n2 + 1))[1:]]


def tour(y, l, n, part=.2, p=1.0):
    """n + 1 abscisses de 0 a 1 le long d'un demi-contour y(s) long de l, a pas egal d'angle tourne (p = 1) ou de fleche (p = .5) et, pour part, de longueur : aucune facette ne se voit plus qu'une autre."""
    s = corde(4000); d = np.diff(np.stack([l * s, y(s)], 1), axis=0); a = np.arctan2(d[:, 1], d[:, 0]); m = np.hypot(d[:, 0], d[:, 1]); g = np.r_[0, np.cumsum(m)]; m = (m[1:] + m[:-1]) / 2 + 1e-12; c = np.r_[0, np.cumsum((np.maximum(-np.diff(a), 0) / m) ** p * m), 0]; c[-1] = c[-2]; return np.interp(np.linspace(0, 1, n + 1), (1 - part) * c / c[-1] + part * g / g[-1], s)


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


def adoucit(o, angle=27, tours=2):
    """normales de coin d'une piece de fonte : moyenne, sommet par sommet, de celles qui different de moins de angle, ponderee par la surface. Les facettes des petits conges disparaissent, les aretes vives et les grands plats restent nets."""
    m = o.data; n = len(m.loops); N = np.empty(3 * n); m.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3); v = np.empty(n, np.int32); m.loops.foreach_get("vertex_index", v); X = np.empty(3 * len(m.vertices)); m.vertices.foreach_get("co", X); T3 = X.reshape(-1, 3)[v].reshape(-1, 3, 3)
    e1, e2 = np.roll(T3, -1, 1) - T3, np.roll(T3, 1, 1) - T3; w = np.arccos(np.clip((e1 * e2).sum(2) / np.maximum(np.linalg.norm(e1, axis=2) * np.linalg.norm(e2, axis=2), 1e-18), -1, 1)) * np.linalg.norm(np.cross(e1[:, 0], e2[:, 0]), axis=1)[:, None]; w = w.ravel(); o_ = np.argsort(v, kind="stable"); vo = v[o_]; c = math.cos(math.radians(angle))
    for _ in range(tours):
        A = N * w[:, None]
        for k in range(1, int(np.bincount(v).max())):
            q = np.nonzero(vo[k:] == vo[:-k])[0]; i, j = o_[q], o_[q + k]; z = (N[i] * N[j]).sum(1) > c; i, j = i[z], j[z]; np.add.at(A, i, N[j] * w[j, None]); np.add.at(A, j, N[i] * w[i, None])
        N = A / np.maximum(np.linalg.norm(A, axis=1, keepdims=True), 1e-20)
    m.normals_split_custom_set(N.tolist()); m.update(); o["normales"] = "champ"; return o


class Coque:
    """maillage direct a normales exactes, dans le repere local d'une piece : anneaux cousus, plats perces, chambrages."""
    UP = np.array([0, 0, 1.0])

    def __init__(self): self.v, self.f, self.n, self.u = [], [], [], []
    def pts(self, P): i = len(self.v); self.v += [np.asarray(p, float) for p in P]; return list(range(i, len(self.v)))
    def face(self, I_, N, U): self.f.append(tuple(int(i) for i in I_)); self.n.extend(N); self.u.extend(U)

    def bande(self, A, B, Na, Nb, u0=(0, 0)):
        """quadrilateres entre l'anneau A et l'anneau B place dessous ou dehors, tous deux dans le sens direct vu du dessus."""
        n = len(A); V = self.v; s = np.r_[0, np.cumsum([np.linalg.norm(V[B[(i + 1) % n]] - V[B[i]]) for i in range(n)])]; t = np.mean([np.linalg.norm(V[a] - V[b]) for a, b in zip(A, B)])
        for i in range(n): j = (i + 1) % n; self.face((A[i], B[i], B[j], A[j]), (Na[i], Nb[i], Nb[j], Na[j]), [(u0[0] + s[i], u0[1] + t), (u0[0] + s[i], u0[1]), (u0[0] + s[i + 1], u0[1]), (u0[0] + s[i + 1], u0[1] + t)])
        return u0[1] - .15

    def dessus(self, D, I_, N, bords, U=None):
        """nappe triangulee : D positions dans le plan deroule, I_ sommets, N normales, bords : boucles d'indices dans D, le contour exterieur en dernier ; l'interieur des autres reste vide. U : positions pour l'image, D par defaut."""
        from mathutils.geometry import delaunay_2d_cdt
        E = [(b[i], b[(i + 1) % len(b)]) for b in bords for i in range(len(b))]; D = np.asarray(D, float); V2, _, F2, ov, _, _ = delaunay_2d_cdt([tuple(x) for x in D.tolist()], E, [], 1, 1e-6)
        if len(V2) != len(D) or not all(ov): raise RuntimeError("nappe : %d points pour %d, bord croise en %s" % (len(V2), len(D), [tuple(round(x, 4) for x in v) for v, o in zip(V2, ov) if not o][:4]))
        ix = [o[0] for o in ov]
        F2 = [[ix[i] for i in t] for t in F2]; m = D[np.array(F2)].mean(1); vide = np.zeros(len(F2), bool)
        for b in bords[:-1]: vide |= T.dedans(m, D[b])
        for t, v in zip(F2, vide):
            if v: continue
            if np.cross(D[t[1]] - D[t[0]], D[t[2]] - D[t[0]]) < 0: t = t[::-1]
            self.face([I_[i] for i in t], [N[i] for i in t], [(D if U is None else U)[i] for i in t])

    def chambrage(self, A, Na, c, r, zh, zf, u0):
        """trou borgne sous l'anneau A : arete cassee, paroi de rayon r depuis les hauteurs zh, fond en zf."""
        m = len(A); an = np.array([math.atan2(self.v[i][1] - c[1], self.v[i][0] - c[0]) for i in A]); co = np.stack([np.cos(an), np.sin(an), 0 * an], 1); ce = np.array([c[0], c[1], 0]); B = self.pts(np.c_[(ce + r * co)[:, :2], zh]); C = self.pts(np.c_[(ce + r * co)[:, :2], np.full(m, zf)]); q = 2 * PI * r / m; H = zh.max()
        for i in range(m):
            j = (i + 1) % m
            for P, Q, Np, Nq, y0, y1 in ((A, B, Na, -co, H + .03, H), (B, C, -co, -co, H, zf)): self.face((P[i], P[j], Q[j], Q[i]), (Np[i], Np[j], Nq[j], Nq[i]), [(u0[0] - i * q, u0[1] + y0), (u0[0] - (i + 1) * q, u0[1] + y0), (u0[0] - (i + 1) * q, u0[1] + y1), (u0[0] - i * q, u0[1] + y1)])
        self.face(C, [self.UP] * m, [(u0[0] + x, u0[1] + 1.6 + y) for x, y in r * co[:, :2]])

    def empile(self, R, g, u0, bas=None, nor=None):
        """anneaux R (n, 3) cousus du haut vers le bas ; g : direction sortante en plan ; normales d'apres la pente entre anneaux voisins, celle du dernier peut etre imposee, ou toutes (nor). Rend les sommets et les normales."""
        A = [self.pts(r) for r in R]; t = np.c_[-g[:, 1], g[:, 0], np.zeros(len(g))]; N = []; n = len(g); s = np.r_[0, np.cumsum(np.linalg.norm(np.roll(R[-1], -1, 0) - R[-1], axis=1))]; y = u0[1]
        for i in range(len(R)): q = np.cross(R[min(i + 1, len(R) - 1)] - R[max(i - 1, 0)], t); N.append(q / np.linalg.norm(q, axis=1, keepdims=True))
        N[0] = np.tile(self.UP, (n, 1))
        if bas is not None: N[-1] = np.tile(np.asarray(bas, float), (n, 1)) if np.ndim(bas) == 1 else bas
        if nor is not None: N = nor
        for i in range(len(R) - 1):
            d = float(np.mean(np.linalg.norm(R[i + 1] - R[i], axis=1))); y -= d
            for j in range(n): k = (j + 1) % n; self.face((A[i][j], A[i + 1][j], A[i + 1][k], A[i][k]), (N[i][j], N[i + 1][j], N[i + 1][k], N[i][k]), [(u0[0] + s[j], y + d), (u0[0] + s[j], y), (u0[0] + s[j + 1], y), (u0[0] + s[j + 1], y + d)])
        return A, N

    def nappe(self, R, u0, bouts=(True, True)):
        """anneaux quelconques (m, n, 3) empiles du bas vers le haut, sens direct vu du dessus : normales par differences centrees, bouts fermes par un plat."""
        R = np.asarray(R, float); m, n = R.shape[:2]; N = np.cross(np.roll(R, -1, 1) - np.roll(R, 1, 1), np.concatenate([R[1:2] - R[:1], R[2:] - R[:-2], R[-1:] - R[-2:-1]])); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12); I_ = [self.pts(r) for r in R]
        s = np.concatenate([np.zeros((m, 1)), np.cumsum(np.linalg.norm(np.diff(np.concatenate([R, R[:, :1]], 1), axis=1), axis=2), 1)], 1); s = s - s[:, n // 2:n // 2 + 1]; y = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=2).mean(1))]
        for i in range(m - 1):
            for j in range(n): k = (j + 1) % n; self.face((I_[i][j], I_[i][k], I_[i + 1][k], I_[i + 1][j]), (N[i][j], N[i][k], N[i + 1][k], N[i + 1][j]), [(u0[0] + s[i][j], u0[1] + y[i]), (u0[0] + s[i][j + 1], u0[1] + y[i]), (u0[0] + s[i + 1][j + 1], u0[1] + y[i + 1]), (u0[0] + s[i + 1][j], u0[1] + y[i + 1])])
        for i, c in ((0, -1), (m - 1, 1)):
            if bouts[0 if c < 0 else 1]:
                Q = R[i] - R[i].mean(0); z = np.cross(Q, np.roll(Q, -1, 0)).sum(0); z /= np.linalg.norm(z); e = Q[0] / np.linalg.norm(Q[0]); w = np.cross(z, e); q = list(range(n))[::c]; self.face([I_[i][j] for j in q], [z * c] * n, [(u0[0] + c * float(Q[j] @ e), u0[1] + (y[-1] + 2 if c > 0 else -2) + float(Q[j] @ w)) for j in q])
        return I_

    def fond(self, A, u0): self.face(A[::-1], [-self.UP] * len(A), [(u0[0] - self.v[i][0], u0[1] + self.v[i][1]) for i in A[::-1]])
    def objet(self, nom, M, fin=BL): return T._objet(nom, en_h(M, np.array(self.v)), self.f, np.array(self.n, float) @ M[:3, :3].T, np.array(self.u, float), [fin] * len(self.f))


def dehors(C):
    """normales sortantes d'un contour direct, ponderees par la longueur des cotes : un long cote droit garde sa normale."""
    d = np.roll(C, -1, 0) - C; no = np.stack([d[:, 1], -d[:, 0]], 1); g = no + np.roll(no, 1, 0); return g / np.linalg.norm(g, axis=1, keepdims=True)


def rond_de(c, r, m=18): a = np.arange(m) * 2 * PI / m; return np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1)


def galette(nom, M, C0, h, re, trous, rt, zf, rond=None, zb=-.12, pas=6, b=.022, m=24, haut=None, bout=0.0):
    """pastille moulee : dessus plat, arrondi elliptique large de re (plus bout aux deux extremites) et haut de haut (re par defaut), flanc droit, chambrages a arete cassee qui peuvent entamer l'arrondi. C0 : contour direct ; rond : rayon du contour s'il est circulaire."""
    C0 = np.asarray(C0, float); n = len(C0); g = dehors(C0); K = Coque(); hz = haut or re; large = lambda u: re + bout * u[:, :1] ** 2

    def pose(P):                                                                # points (x, y) -> domaine deroule, point 3D, normale
        if rond is None:                                                        # distance au contour, normale interpolee le long du cote le plus proche
            B = np.roll(C0, -1, 0) - C0; t = np.clip(((P[:, None] - C0) * B).sum(2) / (B * B).sum(1), 0, 1); d = np.linalg.norm(P[:, None] - C0 - t[..., None] * B, axis=2); i = d.argmin(1); a = np.arange(len(P)); t = t[a, i][:, None]; u = g[i] * (1 - t) + g[(i + 1) % n] * t; u /= np.linalg.norm(u, axis=1, keepdims=True); r = -d[a, i]; q = 0.0
        else: r = np.linalg.norm(P, axis=1); u = P / np.maximum(r, 1e-9)[:, None]; q = rond
        e = large(u); k = np.clip((r[:, None] - q + e) / e, 0, 1); f = np.arcsin(k); N = np.c_[u * k / e, np.cos(f) / hz]; return P + u * (e * (f - k)), np.c_[P, h - hz * (1 - np.cos(f))], N / np.linalg.norm(N, axis=1, keepdims=True)
    L = [pose(rond_de(t, rt + b, m)) for t in trous]; nt = m * len(trous)
    e = large(g)
    for f in np.linspace(0, PI / 2, pas + 1): N = np.c_[g * math.sin(f) / e, np.full(n, math.cos(f) / hz)]; L.append((C0 - e * g + e * f * g, np.c_[C0 - e * (1 - math.sin(f)) * g, np.full(n, h - hz * (1 - math.cos(f)))], N / np.linalg.norm(N, axis=1, keepdims=True)))
    D, X, N = (np.concatenate([q[i] for q in L]) for i in range(3)); garde = np.ones(len(D), bool)
    for t in trous: garde[nt:] &= np.linalg.norm(X[nt:, :2] - np.asarray(t), axis=1) > rt + b + .014
    garde[-n:] = True; D, X, N = D[garde], X[garde], N[garde]; I_ = K.pts(X); e = len(D) - n; bords = [list(range(k * m, k * m + m)) for k in range(len(trous))] + [list(range(e, e + n))]; K.dessus(D, I_, N, bords); G = np.c_[g, np.zeros(n)]
    B = K.pts(np.c_[C0, np.full(n, zb)]); K.bande(I_[e:], B, G, G, (0, 8)); K.fond(B, (20, 0))
    for k, t in enumerate(trous): K.chambrage([I_[i] for i in bords[k]], N[bords[k]], t, rt, pose(rond_de(t, rt, m))[1][:, 2] - b, zf, (32 + 3 * k, 0))
    return K.objet(nom, M)


# ------------------------------------------------------------------ transpondeurs et DME : lame Comant CI 105, 82 mm de haut, fixee par deux goujons sans vis visibles
# forme tiree de la photo du fabricant par calage d'une camera (hauteur officielle, reste un cinquieme de pixel, soit .004 po) ; places et aplombs mesures sur N330KT, N960DH, OE-EMH et N961PG
XPDR = dict(x0=.12, x1=4.23, w=.554, h=3.23)


def goutte_x(s): return goutte(s, .466, 1.5, .482, 1.755)                             # bord inferieur de la photo reprojete sur le plan de pose : reste .007 po


S_SEM, S_LAM = tour(lambda s: .554 * goutte_x(s), 4.11, 16, .15, .6), tour(lambda s: .19 * profil(s), 2.4, 16)      # abscisses de la semelle et de la lame


def semelle_xpdr(e=0.0):
    """contour (x, y) de la semelle, retreci de e."""
    q = XPDR; return anneau((q["x0"] + e, 0, 0), (q["x1"] - e, 0, 0), q["w"] - e, goutte_x, s=S_SEM)[:, :2]


def transpondeur():
    """semelle en barque a bord rond, conge court devant et derriere, large sur les cotes, lame trapezoidale : bord de fuite d'aplomb, bord d'attaque incline de 32 degres, coins du haut tres arrondis."""
    q, h = XPDR, XPDR["h"]; x0, x1, w = q["x0"], q["x1"], q["w"]; R = [anneau((x0 + e, 0, z), (x1 - e, 0, z), w - e, goutte_x, s=S_SEM) for z, e in ((-.13, 0), (.112, 0), (.171, .017), (.220, .055), (.256, .115))]
    xa = lambda z: .741 + .622 * (z - .88); xb = lambda z: 3.673 - .003 * (z - .88); t = lambda z: np.interp(z, [.3, .9, 3.23], [.251, .196, .156]); e = .145; z0 = .2674; rond = lambda q, p: (1 - min(1, max(0, q))) ** p
    for z in (.2674, .285, .311, .344, .391, .462, .565, .719):
        g, k = rond((z - z0) / .2125, 2.2), rond((z - z0) / .513, 1.9); f = lambda s, k=k, z=z: k * (w - e) * goutte_x(s) + (1 - k) * t(z) * profil(s); R.append(anneau((xa(z) * (1 - g) + (x0 + e) * g, 0, z), (xb(z) * (1 - g) + (x1 - e) * g, 0, z), 1, f, s=k * S_SEM + (1 - k) * S_LAM))
    rz, r0, r1 = .302, .412, .432; R.append(anneau((xa(1.8), 0, 1.8), (xb(1.8), 0, 1.8), t(1.8), profil, s=S_LAM))
    for an in (0, 15, 29, 42, 54, 66, 78, 90):
        c, s_ = math.cos(math.radians(an)), math.sin(math.radians(an)); z = h - rz * (1 - s_); k = max(.22, math.sqrt(max(0, 1 - (max(0, z - (h - .13)) / .13) ** 2))); R.append(anneau((xa(z) + r0 * (1 - c), 0, z), (xb(z) - r1 * (1 - c), 0, z), t(z) * k, profil, s=S_LAM))
    return lofte(R, BL)


# ------------------------------------------------------------------ GPS : GA 36 et GA 37, 119 x 76 mm, quatre vis au fond de chambrages
def contour_gps(e=0.0):
    """longs cotes droits, bouts bombes a coins ronds."""
    l, w = 2.355 - e, 1.5 - e; R = 3.0; y = np.array([-.62, -.31, 0, .31, .62]); x = l - R + np.sqrt(R * R - y * y); xc = l - R + math.sqrt(R * R - w * w); D = [(-xc, -w), (xc, -w)] + list(zip(x, y)) + [(xc, w), (-xc, w)] + [(-a, b) for a, b in zip(x[::-1], y[::-1])]
    r = [.95, .95] + [0] * 5 + [.95, .95] + [0] * 5; return np.array(adouci(D, r, 9))


VIS_GPS = [(sx * 1.74, sy * .84) for sx in (1, -1) for sy in (1, -1)]              # mesure sur la photo d'une AT575-126


def gps(nom, M, h):
    """galette d'epaisseur h, arete superieure tres arrondie : .42 po sur les flancs (photo d'une AT575-126 vue de dessus), .58 po aux bouts (profil de N90KJ, F-HAHF et N960DH)."""
    return galette(nom, M, contour_gps(), h, .42, VIS_GPS, .205, h - .46, haut=.52, bout=.16)


# ------------------------------------------------------------------ detecteurs de trafic GA 58 : deux lames sur une embase, 143 x 102 x 75 mm
# cotes hors tout du fabricant ; ecartement, bords des lames, bombe des bouts, rayons et vis tires de sa photo par calage d'une camera (reste .3 a .5 pixel, soit .006 po)
TAS = dict(l=5.63, w=4.03, h=2.97, y=1.335)
VIS_TAS = [(.56, .87), (.56, -.87), (5.07, .87), (5.07, -.87)]


def contour_tas():
    """cotes droits, bouts bombes, coins tres ronds ; nez en x = 0."""
    l, w, f = TAS["l"], TAS["w"] / 2, .47; y = np.linspace(-1.35, 1.35, 7); b = f * (1 - (y / w) ** 2); D = [(f, -w), (l - f, -w)] + list(zip(l - f + b, y)) + [(l - f, w), (f, w)] + list(zip((f - b)[::-1], y[::-1])); return np.array(adouci(D, ([.785] * 2 + [0] * 7) * 2, 12))


def tas(nom, M):
    """embase a lisiere mince et bord tres rond, deux lames en trapeze a conges, quatre vis noyees entre les lames."""
    K = Coque(); C0 = contour_tas(); g = dehors(C0); n = len(C0); h, hp, hw, r = TAS["h"], .39, .118, .165; aq = np.radians([0, 30, 60, 90]); co, si = np.r_[np.cos(aq), -np.sin(aq), -np.cos(aq), np.sin(aq)], np.r_[np.sin(aq), np.cos(aq), -np.sin(aq), -np.cos(aq)]; gl = np.stack([co, si], 1); sx, sy = np.repeat([1, -1, -1, 1], 4), np.repeat([1, 1, -1, -1], 4)

    def section(z, dx, dy, y0):                                                 # rectangle a coins ronds : bords inclines de 9 degres, retrait dx en long et dy en large
        xa = .728 + (z - .55) * .1574 + dx; b = hw - dy; c = max(.095 - dy, .012); return np.stack([np.where(sx > 0, TAS["l"] - xa - c, xa + c) + c * co, y0 + sy * (b - c) + c * si, np.full(16, z)], 1)
    ro = lambda z, q: q - math.sqrt(max(0, q * q - max(0, z - h + q) ** 2)); bords, D, I_ = [], [], []; tr = [rond_de(t, .187) for t in VIS_TAS]; o = 0
    for c in tr: k = K.pts(np.c_[c, np.full(18, hp)]); I_ += k; D.append(c); bords.append(list(range(o, o + 18))); o += 18
    for s in (1, -1):
        R = [section(z, ro(z, .115), ro(z, .075), s * TAS["y"]) for z in (h, h - .006, h - .022, h - .045, h - .075, h - .115)] + [section(hp + r * (1 - math.cos(f)), -r * (1 - math.sin(f)), -r * (1 - math.sin(f)), s * TAS["y"]) for f in np.radians([90, 68, 46, 23, 0])]
        A, _ = K.empile(R, gl, (0 if s > 0 else 14, -8), K.UP); K.face(A[0], [K.UP] * 16, [(x, y * 1.0 - 12 * s) for x, y, _ in R[0]]); I_ += A[-1]; D.append(R[-1][:, :2]); bords.append(list(range(o, o + 16))); o += 16
    P = [(.245 - .190 * math.sin(f), hp - .22 * (1 - math.cos(f))) for f in np.radians([0, 22, 44, 67, 90])] + [(.050, .105), (.036, .087), (.015, .080), (.003, .068), (0, .052), (0, -.14)]; R = [np.c_[C0 - e * g, np.full(n, z)] for e, z in P]; A, _ = K.empile(R, g, (0, -2), np.c_[g, np.zeros(n)]); K.fond(A[-1], (28, 0)); D.append(R[0][:, :2]); I_ += A[0]; bords.append(list(range(o, o + n))); D = np.concatenate(D); K.dessus(D, I_, np.tile(K.UP, (len(D), 1)), bords)
    for k, t in enumerate(VIS_TAS): K.chambrage([I_[i] for i in bords[k]], np.tile(K.UP, (18, 1)), t, .165, np.full(18, hp - .022), .19, (32 + 3 * k, 0))
    return K.objet(nom, M)


# ------------------------------------------------------------------ Iridium CI 490-490 : pastille de 90 mm
VIS_IRI = [(1.36 * math.cos(w), 1.36 * math.sin(w)) for w in np.radians([39, 129, 219, 309])]      # reperes tournes de 6 degres : encoches vues sur N90KJ et F-HAHF


def iridium(nom, M, h=.87, R=1.77):
    """dessus plat et tres grand arrondi (.60 po) entame par les quatre chambrages : profil lu sur N90KJ ; hauteur hors tout .91 po avec le dessus du toit bombe, soit 23 mm (fiche du fabricant : 20 a 23) [O]."""
    return galette(nom, M, cercle(0, 0, R, 48), h, .60, VIS_IRI, .222, .35, rond=R, pas=7)


# ------------------------------------------------------------------ VHF Chelton 16-21 : lame inclinee sur semelle en goutte, tube horizontal au bout, 258 mm de haut
# courbes relevees dans les traces vectoriels du dessin du fabricant (18,52 points par pouce), en pouces depuis le nez et le dessous de la plaque
COM = dict(l=4.913, w=1.008, m=2.71, z1=.382, zb=.129, zt=9.944, x_tube=5.102)       # plaque : longueur, demi-largeur, place du maitre-couple, dessus, ligne de joint avec la tole
VIS_COM = [(1.587, .53), (1.587, -.53), (2.79, .69), (2.79, -.69), (3.992, .53), (3.992, -.53)]
NEZ_COM = ([0, .121, .261, .414, .574, .736, .892, 1.039, 1.169], [.129, .177, .223, .266, .304, .335, .360, .376, .382])      # arete haute de la plaque : elle plonge vers le nez
PIED_COM = dict(v=[.314, .357, .402, .4465, .557, .680, .814, .956, 1.104, 1.256, 1.410, 1.563, 1.712, 1.856, 1.992, 2.118, 2.6], z=[.382, .389, .412, .4465, .557, .680, .814, .956, 1.104, 1.256, 1.410, 1.563, 1.712, 1.856, 1.992, 2.118, 2.6], h=[.767, .724, .685, .658, .597, .538, .484, .433, .386, .345, .309, .275, .239, .210, .185, .160, .10])      # pied evase vu de face : abscisse le long du profil, hauteur, demi-largeur (la lame prend le relais vers 1,9 po)
POCHES = [(1.587, [(-.278, .382), (-.281, .446), (-.276, .517), (-.266, .591), (-.249, .667), (-.227, .740), (-.200, .811), (-.169, .874), (-.135, .929), (-.095, .972), (-.05, .997), (0, 1.004)]), (2.7915, [(-.2745, .382), (-.2695, .429), (-.2595, .481), (-.2455, .536), (-.2275, .591), (-.2075, .646), (-.1845, .697), (-.1605, .744), (-.135, .784), (-.098, .825), (-.05, .852), (0, .859)])]; POCHES.append((3.992, POCHES[0][1]))      # bord des poches des vis vu de cote : moitie avant, symetrique


def contour_com(e=0.0, n=11):
    """semelle en goutte : nez pointu, arriere elliptique, a neuf milliemes du dessin."""
    l, w, m = COM["l"], COM["w"], COM["m"]; x = l * corde_goutte(m / l, n, n + 4); y = np.where(x < m, w * np.maximum(1 - np.maximum(1 - x / m, 0) ** 1.965, 0) ** .755, w * np.maximum(1 - (np.maximum(x - m, 0) / (l - m)) ** 2.563, 0) ** .487); y[[0, -1]] = 0; C = np.r_[np.stack([x, -y], 1), np.stack([x, y], 1)[::-1][1:-1]]
    return T.decale(C, -e) if e else C


def lame_com():
    """bords d'attaque (30 degres) et de fuite (20 degres), demi-epaisseur, en fonction de la hauteur. Tout en bas le bord d'attaque s'arrete un peu avant le nez de la plaque, le bord de fuite a quelques centiemes de son arriere."""
    def xa(z): a = (z - .129) * .57735; h = np.maximum(.09 - np.abs(a - .13), 0); return np.maximum(a, .13) + h * h / .36      # nez du pied emousse de .13 po : vu sur N14NX (.2) et N90KJ (.12), le dessin officiel le trace pointu
    xb = lambda z: 4.901 + (z - .129) * .36397 - .022 * np.clip((.7 - z) / .3, 0, 1) ** 2; t = lambda z: np.interp(z, [0, 2.118, 4.903, 9.727], [.269, .2387, .1987, .1301]); return xa, xb, t


def forme_com(s): return profil(s, .16, .62, .05)


def nez_com(x): x = np.asarray(x, float); return lisse1(*NEZ_COM, np.clip(x.ravel(), 0, 1.169)).reshape(x.shape)


_GOUTTE = {}


def evase(x, h):
    """demi-largeur en x de la goutte de la semelle, rentree jusqu'a n'avoir plus que la demi-largeur h au maitre-couple ; negative la ou elle n'existe plus."""
    if not _GOUTTE: X, Y = np.linspace(-.3, 5.4, 286), np.linspace(0, 1.03, 104); _GOUTTE.update(X=X, Y=Y, d=-FT._polygone(contour_com(n=90))(np.stack(np.meshgrid(X, Y, indexing="ij"), -1).reshape(-1, 2)).reshape(286, 104))
    X, Y, d = _GOUTTE["X"], _GOUTTE["Y"], _GOUTTE["d"]; x, h = np.broadcast_arrays(np.asarray(x, float), np.asarray(h, float)); e = COM["w"] - h.ravel(); u = np.clip((x.ravel() - X[0]) / (X[1] - X[0]), 0, len(X) - 1.001); i = u.astype(int); u = (u - i)[:, None]; c = d[i] * (1 - u) + d[i + 1] * u
    k = (c > e[:, None]).sum(1); j = np.clip(k - 1, 0, len(Y) - 2); a = np.arange(len(k)); y = Y[j] + (c[a, j] - e) / np.maximum(c[a, j] - c[a, j + 1], 1e-9) * (Y[1] - Y[0]); return np.where(k > 0, y, c[:, 0] - e).reshape(x.shape)


def pied_com(v):
    """le long du profil du pied : hauteur nominale, demi-largeur, part de la plongee vers le nez."""
    v = np.asarray(v, float); q = np.clip(v.ravel(), PIED_COM["v"][0], 2.6); z = np.where(v.ravel() > 2.6, v.ravel(), lisse1(PIED_COM["v"], PIED_COM["z"], q)); u = np.clip((z - COM["z1"]) / .52, 0, 1); return z.reshape(v.shape), lisse1(PIED_COM["v"], PIED_COM["h"], q).reshape(v.shape), ((1 - u) ** 2 * (1 + 2 * u)).reshape(v.shape)


def flanc_com(x, z, h):
    """demi-epaisseur en (x, z) : la lame, raccordee au pied dont la demi-largeur au maitre-couple vaut h."""
    xa, xb, t = lame_com(); a = t(z) * forme_com(np.clip((x - xa(z)) / (xb(z) - xa(z)), 0, 1)); b = evase(x, h); q = np.maximum(.10 - np.abs(a - b), 0); return np.maximum(a, b) + q * q / .40


def demi_com(x, z):
    """demi-epaisseur reelle de l'antenne en (x, z)."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); d = nez_com(x) - COM["z1"]; lo, hi = np.full(x.shape, PIED_COM["v"][0]), np.full(x.shape, 10.2)
    for _ in range(40): v = (lo + hi) / 2; n, _h, k = pied_com(v); q = n + d * k < z; lo, hi = np.where(q, v, lo), np.where(q, hi, v)
    return flanc_com(x, z, pied_com(lo)[1])


def vhf(nom, M):
    """lame, pied evase, six poches et plaque en maillage direct, normales exactes. Chaque flanc est une nappe reperee par f (0 au bord d'attaque, pi au bord de fuite) et v (le long du profil du pied, puis la hauteur) ; le bas suit l'arete haute de la plaque."""
    K = Coque(); xa, xb, _ = lame_com(); n = 18; ph = np.linspace(0, PI, n + 1); z1, v0 = COM["z1"], PIED_COM["v"][0]; A2 = lambda f, v: np.broadcast_arrays(np.asarray(f, float), np.asarray(v, float))

    def place(f, v):                                                            # x et z se tiennent : la plaque plonge avec x, les bords de la lame reculent avec z
        zn, h, k = pied_com(v); z = zn; s = (1 - np.cos(f)) / 2
        for _ in range(25): x = xa(z) + (xb(z) - xa(z)) * s; z = zn + (nez_com(x) - z1) * k
        return x, z, h

    def P(f, v, c): f, v = A2(f, v); x, z, h = place(f, v); return np.stack([x, c * np.where(np.sin(f) < -1e-9, -1, 1) * flanc_com(x, z, h), z], -1)

    def N(f, v, c): f, v = A2(f, v); e, g = 1e-3, np.where(v < v0 + .003, 0, 3e-3); q = -c * np.cross(P(f + e, v, c) - P(f - e, v, c), P(f, v + 3e-3, c) - P(f, v - g, c)); return q / np.linalg.norm(q, axis=-1, keepdims=True)
    ff = np.linspace(0, PI, 400); L0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P(ff, .8, 1), axis=0), axis=1))]; ech = lambda v: (xb(v) - xa(v)) / (xb(.8) - xa(.8)); f_x = lambda x, z: np.arccos(np.clip(1 - 2 * (x - xa(z)) / (xb(z) - xa(z)), -1, 1))

    def plan(f, v): f, v = A2(f, v); return np.stack([xa(v) + np.interp(f, ff, L0) * ech(v), v], -1)
    etire = lambda D: np.stack([D[:, 0], np.where(D[:, 1] < .4465, .4465 + (D[:, 1] - .4465) * 2.5, D[:, 1])], 1)      # le conge du pied est etire pour la triangulation
    Z = np.array([1.15, 1.32, 1.55, 1.85, 2.2, 2.65, 9.82]); VA, VF = np.array([.95, .78, .64, .52, .43, .37, v0]), np.array([.90, .65, .4465, v0]); BA, BF, NA, NF = K.pts(P(0, Z, 1)), K.pts(P(PI, Z, 1)), K.pts(P(0, VA, 1)), K.pts(P(PI, VF, 1)); haut = {}; pieds = {}
    for c in (1, -1):
        G = [[BA[r]] + K.pts(P(ph[1:-1], z, c)) + [BF[r]] for r, z in enumerate(Z)]; NG = [N(ph, z, c) for z in Z]; UG = [plan(ph, z) * (-c, 1) for z in Z]; haut[c] = G[-1]
        for r in range(len(Z) - 1):
            for j in range(n): q = [(r, j), (r, j + 1), (r + 1, j + 1), (r + 1, j)][::-c]; K.face([G[a][b] for a, b in q], [NG[a][b] for a, b in q], [UG[a][b] for a, b in q])
        # ---- bas de la nappe, du nez vers l'arriere, avec les trois poches : bord de la nappe et bord du sol de la plaque
        xj = place(ph[1:-1], np.full(n - 1, v0))[0]; bas, sol, fb, vb = [NA[-1]], [NA[-1]], [0.0], [v0]; po = []; vz = np.linspace(v0, .4465, 60); zz = pied_com(vz)[0]
        for xc, B in POCHES: B = np.array(B); B = np.r_[B, (B * (-1, 1))[::-1][1:]] + (xc, 0); B = np.c_[B, np.where(B[:, 1] < .4465, np.interp(B[:, 1], zz, vz), B[:, 1])]; t = np.gradient(B[:, [0, 2]], axis=0); g = np.stack([-t[:, 1], t[:, 0]], 1); g /= np.linalg.norm(g, axis=1, keepdims=True); g[0], g[-1] = (-1, 0), (1, 0); po.append((B, B[:, [0, 2]] + .011 * g))
        L = [(x, None) for x in xj if all(x < e[:, 0].min() - .05 or x > e[:, 0].max() + .05 for _, e in po)] + [(float(b[:, 0].mean()), k) for k, (b, _) in enumerate(po)]; L.sort(key=lambda q: q[0])
        for x, k in L:
            if k is None: f = float(f_x(x, nez_com(x))); i = K.pts(P([f], [v0], c)); bas += i; sol += i; fb.append(f); vb.append(v0); continue
            B, E = po[k]; m = len(B) - 1; fe = f_x(E[:, 0], pied_com(E[:, 1])[0]); io = K.pts(P(fe, E[:, 1], c)); no = N(fe, E[:, 1], c); fi = f_x(B[:, 0], B[:, 1]); X = P(fi, B[:, 2], c); t = np.gradient(X[:, :2], axis=0); g = np.c_[-t[:, 1], t[:, 0], 0 * t[:, 0]] * c; g /= np.linalg.norm(g, axis=1, keepdims=True); zh = np.maximum(X[:, 2] - .010, z1); zh[[0, -1]] = z1; h = K.pts(np.c_[X[:, :2], zh]); b = [h[0]] + K.pts(np.c_[X[:, :2], np.full(m + 1, z1)][1:-1]) + [h[-1]]
            bas += io; fb += list(fe); vb += list(E[:, 1]); sol += [io[0]] + b + [io[-1]]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X[:, :2], axis=0), axis=1))]; u0 = np.array([12 + 2 * k, 3 * c]); bz = np.full(m + 1, z1)
            for i in range(m):
                q = [(io, no, i, zh + .02), (io, no, i + 1, zh + .02), (h, g, i + 1, zh), (h, g, i, zh)][::c]; K.face([a[j] for a, _, j, _ in q], [w[j] for _, w, j, _ in q], [u0 + (-c * s[j], y[j]) for _, _, j, y in q])
                q = [(h, i, zh), (h, i + 1, zh), (b, i + 1, bz), (b, i, bz)][::c]; q = [r for j, r in enumerate(q) if r[0][r[1]] not in [x_[0][x_[1]] for x_ in q[:j]]]; K.face([a[j] for a, j, _ in q], [g[j] for _, j, _ in q], [u0 + (-c * s[j], y[j]) for _, j, y in q])
        pieds[c] = sol + [NF[-1]]; I_ = list(G[0]) + NF + bas[::-1] + NA[:-1][::-1]; f_ = np.r_[ph, [PI] * len(VF), fb[::-1], [0.0] * (len(VA) - 1)]; v_ = np.r_[np.full(n + 1, Z[0]), VF, vb[::-1], VA[:-1][::-1]]; bord = plan(f_, v_); Q = []
        for i, v in enumerate((.355, .400, .4465, .52, .61, .72, .86, 1.01)): a, b = xa(v), plan(PI, v)[0]; Q += [(a + .08, v), (a + .19, v), (b - .06, v), (b - .15, v)] + [(x, v) for x in np.arange(float(a) + .31 + .08 * (i % 2), b - .22, .17)]
        Q = np.array(Q, float); be = etire(bord); Q = Q[T.dedans(etire(Q), be)]; Q = Q[T.distance(etire(Q), be) > .055]; fq = np.interp((Q[:, 0] - xa(Q[:, 1])) / ech(Q[:, 1]), L0, ff); I_ += K.pts(P(fq, Q[:, 1], c)); D = np.r_[bord, Q]; K.dessus(etire(D) * (-c, 1), I_, N(np.r_[f_, fq], np.r_[v_, Q[:, 1]], c), [list(range(len(bord)))], D * (-c, 1))
    q = haut[1][::-1] + haut[-1][1:-1]; K.face(q, [K.UP] * (2 * n), [(20 + K.v[i][0], 12 + K.v[i][1]) for i in q])
    # ---- plaque : dessus perce de six trous fraises, arete cassee, ligne de joint avec la tole du dessous, flanc ; l'arriere suit le bord de fuite
    C0 = contour_com(); x = C0[:, 0]; w = np.clip((x - 2.9) / 2.013, 0, 1); w = w * w * (3 - 2 * w); recul = lambda z: np.c_[(z - .129) * .484 * w, 0 * x]; Ce = C0 + recul(z1); g = dehors(Ce); Ci = Ce - .025 * g; g3 = np.c_[g, 0 * x]; g0 = np.c_[dehors(C0), 0 * x]

    def nd(x): p = (nez_com(x + .005) - nez_com(x - .005)) / .01; q = np.stack([-p, 0 * p, 1 + 0 * p], 1); return q / np.linalg.norm(q, axis=1, keepdims=True)
    tr = [rond_de(v, .205, 16) for v in VIS_COM]; it = [K.pts(np.c_[q, np.full(16, z1)]) for q in tr]; dedans = pieds[1][::-1] + pieds[-1][1:-1]; ie = K.pts(np.c_[Ci, nez_com(Ci[:, 0])]); boucles = it + [dedans, ie]; I_ = sum(boucles, []); D = np.array([K.v[i][:2] for i in I_]); o, bords = 0, []
    for b in boucles: bords.append(list(range(o, o + len(b)))); o += len(b)
    K.dessus(D + (20, 8), I_, nd(D[:, 0]), bords); zc = nez_com(x) - .025; zs = np.minimum(.129, zc - .012); r1 = K.pts(np.c_[Ce, zc]); r2 = K.pts(np.c_[C0 - .010 * g0[:, :2], zs]); r3 = K.pts(np.c_[C0, zs]); r4 = K.pts(np.c_[C0, np.full(len(C0), -.12)]); up = np.tile(K.UP, (len(C0), 1))
    K.bande(ie, r1, nd(Ci[:, 0]), g3, (20, 5.6)); K.bande(r1, r2, g3, g0, (20, 5.2)); K.bande(r2, r3, up, up, (20, 5.0)); K.bande(r3, r4, g0, g0, (20, 4.6)); K.fond(r4, (40, 8))
    for k, v in enumerate(VIS_COM): K.chambrage(it[k], np.tile(K.UP, (16, 1)), v, .188, np.full(16, z1 - .017), .28, (32 + 3 * k, 0))
    return K.objet(nom, M)


def vhf_tube(M):
    """tube horizontal : bout avant coupe droit, arete cassee (N961PG), cylindre de 14,22 mm [O], cone long, bouchon arrondi au bout."""
    r, b = .280, .130; x0 = COM["x_tube"]; P = [(x0, 0), (x0, r - .042), (x0, r - .030), (x0 + .009, r - .009), (x0 + .030, r), (x0 + .045, r)] + [(8.892, r), (16.128, b), (16.190, b)] + [(16.190 + b * math.sin(a), b * math.cos(a)) for a in np.radians([25, 50, 72])] + [(16.190 + b, 0)]; return revolution(P, 20, BL, seuil=50).T(M @ repere((0, 0, COM["zt"]), (1, 0, 0), (0, 0, 1)))


def vhf_bande(M, e=.020):
    """bande de protection du bord d'attaque, en leger relief sur la lame et son pied : contour du dessin, .83 po de large, bas echancre, coin arrondi en haut."""
    xa = lame_com()[0]; R = []; zr, xr = [.412, .425, .457, .503, .563, .635, .718, .775, .821, .937], [.42, .492, .617, .738, .850, .950, 1.035, 1.094, 1.143, 1.295]
    for z in (.412, .425, .457, .503, .563, .635, .718, .82, .937, 1.15, 1.4, 1.75, 2.2, 3.0, 5.0, 7.5, 9.46, 9.57, 9.62, 9.645, 9.652):
        a = float(xa(z)); l = (np.interp(z, zr, xr) - a) if z < .937 else .829 - (.0 if z < 9.5 else .06 - math.sqrt(max(0, .0036 - max(0, z - 9.592) ** 2))); x = a + l * (1 - np.cos(np.linspace(0, PI / 2, 8))); xi = a + .05 + (x - a) * (l - .05) / l
        h = demi_com(np.r_[x, xi], z); h[0] = 0; H = np.stack([np.r_[a - 1.5 * e, x[1:]], h[:8] + e * np.r_[0, np.ones(7)], np.full(8, z)], 1); B = H * (1, -1, 1); i0 = np.stack([xi, np.r_[0, np.maximum(h[9:] - .02, .006)], np.full(8, z)], 1)[::-1]; i1 = i0 * (1, -1, 1); R.append(np.r_[B[::-1], H[1:], i0, i1[::-1][1:]])
    return lofte(np.array(R), BL).T(M)


# ------------------------------------------------------------------ balise de detresse : fouet Artex 110-338
ELT_AXE = (np.array([-7.35, 31.0, -277.97]), np.array([-10.21, 45.0, -290.52]))    # deux points de l'axe de la tige, ajustes sur six photos calees (reste .14 po au plus)


# semelle, cone et manchon tires de la photo du fabricant (camera calee a un sixieme de pixel) avec l'inclinaison de la tige mesuree sur avion ; echelle choisie d'apres la semelle et les trous de N90KJ
ELT = dict(x0=-.553, x1=3.665, w=1.156, h=.305, zg=3.93, r=.314)
VIS_ELT = [(.32, .77), (.32, -.77), (2.09, .77), (2.09, -.77)]
CONE_ELT = [(.290, -.280, .290, 3.630, .520), (.318, -.245, .318, 3.612, .497), (.350, -.200, .356, 3.585, .480), (.425, -.110, .705, 3.414, .463), (.855, .275, 1.255, 3.207, .450), (1.455, .749, 1.855, 3.080, .437), (2.105, 1.262, 2.405, 3.063, .396), (2.805, 1.815, 2.905, 3.112, .355)]      # bord avant (hauteur, x), bord arriere (hauteur, x), demi-largeur ; x compte depuis l'axe de la tige au ras de la peau


def forme_elt(s, m=.347): return np.where(s < m, (1 - np.clip(1 - s / m, 0, 1) ** 1.624) ** .439, np.maximum(1 - np.clip((s - m) / (1 - m), 0, 1) ** 1.987, 0) ** .70)


def contour_elt(r=.14):
    """semelle : grand arrondi devant, plus etroite derriere, bout arriere arrondi de rayon r."""
    e = ELT; l = e["x1"] - e["x0"]; x = l * corde(4000); y = e["w"] * forme_elt(x / l); a, b = l - .5, l
    for _ in range(40): c = (a + b) / 2; a, b = (c, b) if np.hypot(x - c, y).min() > r else (a, c)
    t, L = x[np.hypot(x - a, y).argmin()], a + r; f = lambda s: np.where(s * L > t, np.sqrt(np.maximum(r * r - (s * L - a) ** 2, 0)), np.interp(s * L, x, y)); return anneau((e["x0"], 0, 0), (e["x0"] + L, 0, 0), 1, f, s=tour(f, L, 28, .3))[:, :2]


def elt(nom):
    """semelle epaisse a bord rond et quatre vis noyees, cone a proue pointue et dos creux, manchon a levre ronde, tige effilee a embout. Rend l'objet et son repere (Z normale a la peau, X vers l'arriere, origine sur l'axe de la tige)."""
    A, B = ELT_AXE; t = (B - A) / np.linalg.norm(B - A); q = np.linspace(-1.5, 1.5, 61); P = A + q[:, None] * t; k = float(np.interp(0, P[:, 1] - S.toit(P[:, 0], P[:, 2])[:, 1], q)); O = A + k * t; X, N = sur_peau([O[0]], [O[2]]); M = repere(X[0], N[0], (0, 0, -1)); D = np.linalg.inv(M)[:3, :3] @ t; M = M @ rot("Z", math.degrees(math.atan2(D[1], D[0]))); iM = np.linalg.inv(M); D = iM[:3, :3] @ t; D = np.array([D[0] / D[2], 0, 1.0])      # tourne de 6 degres vers l'axe de l'avion : la tige mesuree reste dans le plan de symetrie de l'antenne
    K = Coque(); C = contour_elt(); g = dehors(C); n = len(C); h = ELT["h"]; pl = lambda c, z: np.c_[c, np.full(len(c), z)]; tr = [rond_de(v, .163) for v in VIS_ELT]; IT = [K.pts(pl(c, h)) for c in tr]; R = [pl(C - e * g, z) for e, z in ((.055, h), (.030, h - .007), (.011, h - .024), (0, h - .052), (0, -.12))]; E, _ = K.empile(R, g, (0, 4), np.c_[g, np.zeros(n)]); K.fond(E[-1], (14, 4)); F2 = tr + [R[0][:, :2]]; o, bords = 0, []
    for c in F2: bords.append(list(range(o, o + len(c)))); o += len(c)
    K.dessus(np.concatenate(F2), sum(IT, []) + E[0], np.tile(K.UP, (o, 1)), bords)
    for k, v in enumerate(VIS_ELT): K.chambrage(IT[k], np.tile(K.UP, (18, 1)), v, .145, np.full(18, h - .018), .13, (32 + 3 * k, 0))
    u = D / np.linalg.norm(D); G = D * ELT["zg"]; e1 = np.array([u[2], 0, -u[0]]); e1 /= np.linalg.norm(e1); e2 = np.cross(u, e1); r = ELT["r"]; bt = lambda s, r: (*(G + s * u - r * e1)[[2, 0]], *(G + s * u + r * e1)[[2, 0]], r)      # anneau rond du manchon a la distance s de son bout
    Q = lisse1(np.arange(9), np.array(CONE_ELT + [bt(-.05, r)]), np.r_[0, 1, np.linspace(2, 8, 13)]); Q = np.r_[Q, [bt(-.018, r - .010), bt(-.002, r - .036), bt(.004, r - .075)]]; k = np.clip(1 - np.linspace(-.12, 1.0, len(Q)), 0, 1)      # k : proue pointue au pied, section ronde en haut
    K.nappe([anneau((q[1], 0, q[0]), (q[3], 0, q[2]), q[4], lambda s, k=k_: ovale(s) ** np.where(s < .5, 1 + .32 * k, 1 + .12 * k), s=corde(12)) for q, k_ in zip(Q, k)], (24, 6))
    l = float(np.linalg.norm((iM @ np.r_[B, 1])[:3] - G)); w = np.arange(16) * PI / 8; K.nappe([G + s * u + r_ * (np.cos(w)[:, None] * e1 + np.sin(w)[:, None] * e2) for s, r_ in ((-.05, .2235), (.03, .2235), (l * .45, .1885), (l - .555, .154), (l - .545, .172), (l - .515, .200), (l - .46, .213), (l - .20, .217), (l - .10, .195), (l - .035, .135), (l - .004, .055))], (30, 6)); return K.objet(nom, M), M


# ------------------------------------------------------------------ antenne de marker (75 MHz) : bande blanche a nervure, flanc bas droit
# L'antenne des 940 et 960 (liste du 940 : 6216-82-00) n'est pas la DM N27-3 des 850 a 930 : sa nervure est en fleche, le bout arriere surplombe. Forme et place calees ensemble sur quatre photos : F-HAHF, N961PG, N4MD (960) et D-FBNV (940), reste .2 a .5 px soit .02 a .05 po
MARK_Y = (-20.83, -21.385)                                                        # hauteur de l'axe devant et derriere
MARK_A = (-74.65, -90.01)
MARK = dict(l=15.36, w=.82, hs=.112, h=1.37, bout=((.30, .43), (.33, .42)), flanc=(.365, .125, .15, .075), av=(-.179, .55, .11, .03), ar=(-.114, -.15, .09, .03))      # bout : demi-largeur au bout et longueur du pan coupe, devant puis derriere ; nervure : demi-largeur (ou retrait du bout, en negatif) a z .32, depouille, arrondi du haut, conge du pied
VIS_MARK = [(x, s * .635) for x in (1.36, 7.654, 13.948) for s in (1, -1)]


def contour_marker(e=0.0):
    """semelle a pans coupes arrondis, un peu plus effilee devant."""
    l, w, ((qa, fa), (qr, fr)) = MARK["l"], MARK["w"] - e, MARK["bout"]; k = .5 * e; return np.array(adouci([(e, -qa + k), (fa + k, -w), (l - fr - k, -w), (l - e, -qr + k), (l - e, qr - k), (l - fr - k, w), (fa + k, w), (e, qa - k)], [.16, .22, .20, .14, .14, .20, .22, .16], 20))


def nervure(n=11):
    """anneaux et normales de la nervure, du dessus au pied des conges : flancs en depouille, bouts ronds en plan."""
    h, hs, l = MARK["h"], MARK["hs"], MARK["l"]; t = np.linspace(-PI / 2, PI / 2, n); co, si = np.cos(t), np.sin(t); R, N = [], []

    def coupe(s0, k, ro, r):                                                    # (demi-largeur, hauteur, inclinaison de la normale)
        d = math.atan(k); c, s = math.cos(d), math.sin(d); p = s0 * c + .32 * s; zc, zp = h - ro, hs + r; a, b = np.linspace(PI / 2, d, 5), np.linspace(d, PI / 2, 4); return np.r_[np.stack([(p - ro - zc * s) / c + ro * np.cos(a), zc + ro * np.sin(a), a], 1), np.stack([(p + r - zp * s) / c - r * np.cos(b), zp - r * np.sin(b), b], 1)]
    for (y, z, f), (xa, za, fa), (xr, zr, fr) in zip(coupe(*MARK["flanc"]), coupe(*MARK["av"]), coupe(*MARK["ar"])):
        g_ = max(.36, y); r, m = [], []                                         # g_ : longueur de l'arrondi du bout en plan
        for x, zt, ft, e in ((-xr, zr, fr, 1), (-xa, za, fa, -1)):
            X = x + g_ - g_ * co; fi = f + (ft - f) * co * co; g = np.stack([co / g_, si / y], 1) * e; g /= np.linalg.norm(g, axis=1, keepdims=True); r.append(np.stack([l - X if e > 0 else X, e * y * si, z + (zt - z) * co * co], 1)); m.append(np.c_[g * np.cos(fi)[:, None], np.sin(fi)])
        R.append(np.concatenate(r)); N.append(np.concatenate(m))
    return R, N


def marker(nom):
    """repere : X vers l'arriere, Z normale a la peau. Semelle mince a pans coupes, nervure debout en fleche, six vis au fond de trous."""
    P, N = sur_flanc(MARK_Y, MARK_A, -1); X = P[1] - P[0]; N = N.mean(0); M = repere(P[0], N - (N @ X) * X / (X @ X), X); K = Coque(); hs = MARK["hs"]; an, nn = nervure(); A, _ = K.empile(an, nn[0][:, :2] + 1e-9, (0, 4), nor=nn); K.face(A[0], [K.UP] * len(A[0]), [(x, 6 + y) for x, y, _ in an[0]])
    Ci, Ce = contour_marker(.016), contour_marker(); gc = dehors(Ce); nc = len(Ce); tr = [rond_de(t, .150) for t in VIS_MARK]; pl = lambda C, z: np.c_[C, np.full(len(C), z)]; IT = [K.pts(pl(c, hs)) for c in tr]; IE = K.pts(pl(Ci, hs)); D = np.concatenate(tr + [an[-1][:, :2], Ci]); I_ = sum(IT, []) + A[-1] + IE
    o, bords = 0, []
    for c in tr + [an[-1], Ci]: bords.append(list(range(o, o + len(c)))); o += len(c)
    K.dessus(D, I_, np.tile(K.UP, (len(D), 1)), bords); B = K.pts(pl(Ce, hs - .03)); Bb = K.pts(pl(Ce, -.12)); G = np.c_[gc, np.zeros(nc)]; K.bande(IE, B, np.tile(K.UP, (nc, 1)), G, (0, 9)); K.bande(B, Bb, G, G, (0, 8.7)); K.fond(Bb, (16, 12))
    for k, t in enumerate(VIS_MARK): K.chambrage(IT[k], np.tile(K.UP, (18, 1)), t, .126, np.full(18, .084), .025, (20 + 3 * k, 0))
    return K.objet(nom, M), M


# ------------------------------------------------------------------ troisieme VHF : fouet coude, sur l'axe du ventre
VIS_COM3 = [(1.45, .55), (1.45, -.55), (3.30, .57), (3.30, -.57)]


def contour_com3():
    return anneau((0, 0, 0), (4.47, 0, 0), .86, lambda s: goutte(s, .55, 1.8, .8, 2.0), s=corde_goutte(.55, 9, 13))[:, :2]


def com3():
    """sections entre les deux bords releves sur F-HAHF (deux photos) et N330KT, d'accord a .1 po, tournees jusqu'au manchon horizontal, puis tige de 4,5 mm."""
    n0 = lambda a: float(sur_peau([0.0], [a], True)[0][0, 1]); f = lambda a, y: np.array([0.0, y, a]); y0 = n0(-103.3)
    # (bord d'attaque a, y), (bord de fuite a, y), demi-epaisseur, melange semelle -> lame
    L = [((-101.12, y0 - .06), (-105.20, y0 - .06), .42, 1), ((-101.14, y0 - .10), (-105.16, y0 - .10), .385, 1), ((-101.24, y0 - .16), (-105.02, y0 - .16), .335, .8), ((-101.42, y0 - .25), (-104.80, y0 - .25), .295, .5), ((-101.66, -26.62), (-104.71, -26.66), .27, .25), ((-102.12, -27.12), (-104.77, -27.12), .21, 0), ((-102.50, -27.62), (-104.90, -27.62), .185, 0), ((-103.29, -28.95), (-105.27, -28.95), .170, 0), ((-103.95, -30.1), (-105.59, -30.1), .160, 0), ((-104.90, -31.8), (-106.08, -31.75), .150, 0), ((-105.56, -32.93), (-106.40, -32.66), .148, 0), ((-105.82, -33.27), (-106.53, -32.98), .147, 0), ((-106.07, -33.49), (-106.65, -33.15), .146, 0), ((-106.34, -33.60), (-106.77, -33.25), .146, 0), ((-106.62, -33.64), (-106.90, -33.33), .146, 0), ((-107.0, -33.655), (-107.08, -33.355), .146, 0), ((-108.55, -33.70), (-108.55, -33.40), .146, 0), ((-108.62, -33.665), (-108.62, -33.44), .110, 0)]
    K = np.array([(*p, *q, w, m, min(1, max(0, (i - 8) / 3))) for i, (p, q, w, m) in enumerate(L)]); j = np.r_[0:4, np.linspace(3, 15, 25)[1:], 16, 17]; K = lisse1(np.arange(len(K)), K, j)
    R = [anneau(f(k[0], k[1]), f(k[2], k[3]), k[4], (lambda s, m=k[5], o=k[6]: m * goutte(s, .52, 1.8, .8, 2.0) + (1 - m) * ((1 - o) * profil(s, .32, .45, .06) + o * ovale(s))), (1, 0, 0), s=corde_goutte(.5, 6, 11)) for k in K]
    M = assise(0, -100.98, -105.45, True); c = contour_com3(); q = bloc(c, -.14, .115, .03, BL, trous=[cercle(x, y, .125, 14) for x, y in VIS_COM3]).T(M)
    t = balaye([(0, -33.55, -108.5), (0, -33.60, -110.5), (0, -33.70, -114.0), (0, -33.80, -117.38), (0, -33.803, -117.45)], [.09, .09, .089, .088, .06], 12, BL); return M, lofte(R, BL) + t + q


# ------------------------------------------------------------------ radioaltimetres Sensor Systems S67-2002 : plaque affleurante de 93 x 89 mm
VIS_RA = [(sx * 1.45, sy * 1.375) for sx in (1, -1) for sy in (1, -1)]


def radioalt(a):
    """repere au centre, X vers l'arriere."""
    M = assise(0, a + 1.825, a - 1.825, True) @ tra(1.825, 0, 0); return M, bloc(rect(3.65, 3.50, .24, pas=15), -.12, .15, .11, BL, trous=[cercle(x, y, .20, 16) for x, y in VIS_RA]).T(M)


# ------------------------------------------------------------------ ailette (strake) sous le flanc gauche : corniere en T collee, 188 x 46 mm
AIL = dict(a0=-108.68, a1=-115.80, y0=-22.64, y1=-22.89, w=1.81, v=(.93, .74))     # v : pied de la lame devant et derriere, compte depuis le bord haut [M] cinq photos


def ailette():
    """semelle collee sur la peau (lobe arriere) et lame de 2 mm perpendiculaire, blanches comme les antennes du ventre quelle que soit la livree (N330KT, F-HAHF, OE-EMH, N960DH) [M]. Rend la semelle (objet) et la lame (Piece)."""
    q = AIL; k = T.Carte(130.0); H = k.flanc([(q["a0"], q["y0"]), (q["a1"], q["y1"])], 1); e = H[1] - H[0]; l = float(np.linalg.norm(e)); e = e / l; n = np.array([e[1], -e[0]]); n = n if n[0] < 0 else -n      # n : vers le ventre
    C = adouci([(0, 0), (l + .26, 0), (l + .26, .66), (l, .92), (l, q["w"]), (0, q["w"])], [.31, .33, .30, .16, .31, .31], 18); C = np.array([H[0] + x * e + y * n for x, y in C])
    s = T.tole("EQ_AILETTE_SEMELLE", k, C, d0=-.03, d1=.07, maille=(.9, 2.2), biseau=.022, fin=BL, fin_dos=BL, bord=(.8, 1.8))
    P = np.array([H[0] + q["v"][0] * n, H[0] + (l - .10) * e + q["v"][1] * n]); X, N = k.point(P), k.normale(P).mean(0); L = X[1] - X[0]; lg = float(np.linalg.norm(L)); M = repere(X[0], np.cross(N - (N @ L) * L / lg ** 2, L), L); sg = float((M @ np.array([0, 1, 0, 0]))[:3] @ N); D = [(0, .0), (lg, .0), (lg - .04, 2.80), (.72, 2.20), (.42, 2.00)]
    D = adouci(D, [0, 0, .10, .22, .22], 20); p = bloc([(x, y * sg) for x, y in D], -.04, .04, .018, BL, bas=.018); g = []                      # petit conge de pliage de chaque cote de la lame
    for c in (1, -1): F_ = [(.015 * c, .055), (.015 * c, .20), (.036 * c, .20), (.055 * c, .125), (.13 * c, .074), (.13 * c, .055)]; g.append(extrusion([(y * 1.0, z) for z, y in F_], .03, lg - .03, fin=BL).T(M @ repere((0, 0, 0), (1, 0, 0), (0, sg, 0))))
    return s, p.T(M) + somme(g)


# ------------------------------------------------------------------ prises statiques : disque d'aluminium a deux trous
def prise(c):
    """disque affleurant biseaute, deux trous traversants, fond noir derriere la peau."""
    k = TR.carte_stat(c); a, y = TR.STATIQUE[c]; co = 1 if c == "g" else -1; M = T.reperes(k, k.flanc([(a, y)], co))[0]; h = -co; t = [(.025, .26 * h), (-.045, -.28 * h)]
    d_ = bloc(cercle(0, 0, .90, 48), -.035, .050, .035, "alu_poli_ext", trous=[cercle(p, q, .066, 12) for p, q in t], fin_haut="alu_brosse"); f = revolution([(-.30, 0), (-.30, .52), (-.065, .52), (-.065, 0)], 20, "interieur_noir"); return (d_ + f).T(M), M


# ------------------------------------------------------------------ trappe de la balise de detresse
def trappe_elt():
    """panneau affleurant, loquet en deux parties, feuillure et tole d'appui derriere."""
    k = TR.carte_elt(); q = lambda L_, R, e=0.0: T.decale(T.direct(T.arrondi(k.flanc(L_, -1), R, .05)), e); ar = [(-307.95, 17.80), (-306.93, 17.745), (-306.93, 18.395), (-307.95, 18.45)]; av = [(-306.87, 17.74), (-306.03, 17.69), (-306.03, 18.345), (-306.87, 18.39)]      # deux moities de meme hauteur sur les 960 (N14NX, N961PG, F-HAHF) ; en marche d'escalier sur les 900 et 940
    tr = [(-307.997, 17.763), (-305.985, 17.652), (-305.985, 18.383), (-307.997, 18.497)]
    o = T.tole("EQ_TRAPPE_ELT", k, TR.contour_elt(-TR.JEU), [q(tr, .21)], d0=-.05, d1=0.0, maille=(1.4, 1.8), biseau=.010, fin_chant="joint_noir", bord=(.8, .8)); C = TR.contour_elt()      # chants noirs : la fente est un trait fin et sombre sur F-HAHF
    f = T.moulure(k, C, [(-.42, -.115), (.50, -.115), (.50, -.063), (-.42, -.063)], "joint_noir", bord=(.9, .9)); L = []
    L.append(T.tole("EQ_LOQUET_AR", k, q(ar, [.17, .04, .04, .17]), d0=-.055, d1=.006, maille=(.6, .8), biseau=.014, fin="inox_poli", fin_dos="inox")); L.append(T.tole("EQ_LOQUET_AV", k, q(av, [.04, .17, .17, .04]), d0=-.055, d1=.010, maille=(.6, .8), biseau=.018, fin="inox_poli", fin_dos="inox"))
    b = T.tole("EQ_LOQUET_FOND", k, q([(-308.16, 17.62), (-305.83, 17.49), (-305.83, 18.54), (-308.16, 18.66)], .10), d0=-.30, d1=-.068, maille=(1.0, 1.4), biseau=.01, fin="interieur_noir", fin_dos="interieur_noir"); return o, f, L, b


# ------------------------------------------------------------------ grille du condenseur : plaque embouti a dix ouies ouvertes vers le nez
HAUTS = [(-280.1, -3.3), (-281.05, -3.1), (-282.0, -2.9), (-283.0, -2.7), (-283.95, -2.5), (-285.5, -2.2), (-286.4, -2.0), (-287.4, -1.8), (-288.4, -1.6), (-289.35, -1.4)]      # haut et bas de chaque fente, du nez vers la queue [M]
BASF = [(-280.4, -8.85), (-281.3, -8.6), (-282.3, -8.45), (-283.3, -8.25), (-284.3, -8.05), (-285.8, -7.8), (-286.8, -7.6), (-287.75, -7.35), (-288.8, -7.2), (-289.8, -7.0)]
VIS_GRILLE = [(-289.98, -1.10), (-288.87, -1.1), (-287.6, -1.32), (-286.4, -1.55), (-285.2, -1.8), (-284.0, -2.05), (-282.8, -2.25), (-281.6, -2.5), (-280.4, -2.75), (-290.54, -2.3), (-290.59, -3.5), (-290.70, -4.7), (-290.78, -5.95), (-290.50, -7.16), (-279.6, -3.45), (-279.6, -4.75), (-279.65, -6.1), (-279.73, -7.4), (-280.0, -8.65),
              (-289.7, -7.5), (-288.6, -7.7), (-287.4, -7.97), (-286.1, -8.2), (-284.9, -8.45), (-283.7, -8.65), (-282.45, -8.85), (-281.2, -9.07)]      # lues sur N90KJ, sauf le milieu et le bas des deux petits cotes [E]
OUIE = dict(h=.285, fente=.14, lip=.257, plat=.44, pied=.92, b0=1.42, b1=1.07)      # l'arete monte en S aux deux bouts : courbe suivie au dixieme de pixel sur neuf ouies de N14NX (reste .5 pixel, soit .015 po), bas lu sur N90KJ


def doux(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)


def grille(ep=.05, d1=.055):
    """plaque et ouies d'un seul tenant : domaine plat triangule autour de deux fenetres, grille reguliere dans les fenetres, meme peau decalee pour l'epaisseur, chants des fentes."""
    k = TR.carte_grille(); C = T.serre(T.propre(TR.contour_grille()), .8, .8); Ci = T.decale(C, -.022); c0 = Ci.mean(0); Ci = c0 + (Ci - c0) * (1 + 8e-6 * ((Ci - c0) ** 2).sum(1, keepdims=True)); U0, U1 = k.flanc(HAUTS, -1), k.flanc(BASF, -1); q = OUIE; G = []; LV = []
    for g in (slice(0, 5), slice(5, 10)):
        A, B = U0[g], U1[g]; E = np.polyfit(np.arange(5), A, 1)[0] / 2 + np.polyfit(np.arange(5), B, 1)[0] / 2; v = (B - A).mean(0); o = (A - np.arange(5)[:, None] * E).mean(0); l = np.linalg.norm(v); ev = v / l; es = np.array([ev[1], -ev[0]]); es = es * np.sign(es @ E)      # chaque ouie est un rectangle, decale le long de la fente
        pas = np.array([0, .15, .32, .5, .68, .85, 1]); lignes = np.r_[q["b0"] * pas, [(q["b0"] + l - q["b1"]) / 2], l - q["b1"] * pas[::-1]]; w = q["pied"] - q["plat"]; cols = q["plat"] + w * np.linspace(0, 1, 5)
        H = lambda s, z, w=w, l=l: q["h"] * (sum(np.maximum(doux(u), 1e-5) ** -5 for u in ((q["pied"] - s) / w, z / q["b0"], (l - z) / q["b1"])) - 2) ** -.2      # dos, bout haut, bout bas : raccords adoucis
        lip = q["fente"] + (q["lip"] - q["fente"]) * H(np.full(len(lignes), q["lip"]), lignes) / q["h"]; r = q["fente"] / 2; an = np.linspace(PI, 0, 7)[1:-1]
        for i in range(5):                                                      # fenetre de l'ouie dans la plaque, puis ses noeuds (lignes, colonnes)
            pt = lambda s, z, oi=o + i * E, es=es, ev=ev: oi + np.asarray(s, float)[..., None] * es + np.asarray(z, float)[..., None] * ev
            cz = lambda c, l=l: .0012 * 4 * (c - q["fente"]) * (q["pied"] - c) / (q["pied"] - q["fente"]) ** 2; cs = lambda z, l=l: .0012 * 4 * z * (l - z) / l ** 2      # cotes cintres d'un millieme vers la plaque : pas de triangle plat entre points alignes
            G.append(np.array([pt(0.0, 0.0)] + [pt(r + r * math.cos(x), -r * math.sin(x)) for x in an] + [pt(c, -cz(c)) for c in np.r_[q["fente"], cols]] + [pt(cols[-1] + cs(z), z) for z in lignes[1:-1]] + [pt(c, l + cz(c)) for c in np.r_[q["fente"], cols][::-1]] + [pt(r + r * math.cos(x), l + r * math.sin(x)) for x in an[::-1]] + [pt(-cs(z), z) for z in np.linspace(l, 0, 7)[:-1]]))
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


# ------------------------------------------------------------------ entree d'air de secours RAM AIR : trou rond ferme par une toile metallique, devant le pare-brise droit
def ram_air():
    """toile a mailles de 6,35 mm en fil noirci de 1,2 mm (armure toile), pincee sous le bord du trou, et conduit noir. Pas des mailles compte sur un TBM 850 ;
    teinte sombre : le disque est noir ou gris fonce sur les 900, 940, 960 et 980, meme vu a 10 degres du plan de la tole (un fil couleur de peau y paraitrait clair)."""
    k = TR.carte_ram(); M = T.reperes(k, k.dessus([(TR.RAM["x"], TR.RAM["a"])]))[0]; R = TR.RAM["R"]; pas, r, z0, Rm = .25, .0235, -.101, R + .085; w = np.radians(np.arange(6) * 60 + 30); c, s = r * np.cos(w), z0 + r * np.sin(w); L = []
    for i in range(-4, 5):
        l = math.sqrt(Rm * Rm - (i * pas) ** 2); m = int(l / pas - .3); j = np.arange(-m, m + 1); t = np.repeat(np.r_[-l, j * pas, l][:, None], 6, 1); h = r * np.r_[0, (-1.0) ** np.abs(i + j), 0][:, None]; y = np.broadcast_to(i * pas + c, t.shape)
        L += [lofte(np.stack([t, y, s + h], -1), "acier_phosphate", (False, False)), lofte(np.stack([y, t, s - h], -1), "acier_phosphate", (False, False))]
    return somme(L).T(M), revolution([(-1.7, 0), (-1.7, R + .13), (-.055, R + .13), (-.055, R + .05), (-1.64, R + .05), (-1.64, 0)], 48, "interieur_noir").T(M), len(L)


# ------------------------------------------------------------------ plaques rapportees
def rivet(r=.1165):
    """rivet aveugle de 3,2 mm : collerette de 5,9 mm a bord en biseau, couronne presque plate, bague puis trou de tige sombre [M] plaque de N14NX vue de pres."""
    return revolution([(-.012, r), (.009, r), (.031, r * .77), (.038, r * .515), (.031, r * .38), (.004, r * .34), (.004, 0)], 16, "alu_brosse", seuil=38, fins=["alu_brosse"] * 5 + ["fond_vis"])


def lisible(y, a, cote):
    """repere d'une plaque ou d'une etiquette de flanc : X dans le sens de lecture, Y vers le haut, Z sortante."""
    P, N = sur_flanc([y], [a], cote); return repere(P[0], N[0], (0, 0, -cote))


def plaque(nom, theta0, a, y, l, h, cote, r=.10, fin="plaque_alu", ep=.040, bx=.20, by=.19):
    """plaque mince rectangulaire posee sur la peau du flanc, bords horizontaux ; rivets a bx et by des bords. Rend l'objet et ses quatre rivets."""
    k = T.Carte(theta0); M = lisible(y, a, cote); q = lambda C: k.de_points(en_h(M, np.c_[C, np.zeros(len(C))])); p = T.tole(nom, k, T.direct(q(np.array(rect(l, h, r, pas=30)))), d0=-.022, d1=ep, maille=(1.2, 1.6), biseau=.012, fin=fin, fin_dos=fin, bord=(1.0, 1.4))
    return p, T.seme(rivet(), T.reperes(k, q(np.array([(sx * (l / 2 - bx), sy * (h / 2 - by)) for sx in (1, -1) for sy in (1, -1)])), ep))


PLAQUE_G = (-351.5, 14.6)      # centre (a, y) de la plaque du constructeur [M] : N14NX -351,9 ; 14,4, F-HAHF 39,5 po derriere la prise statique, OE-EMH plus en avant


# ------------------------------------------------------------------ etiquettes et marquages
def _etiquettes():
    """places calculees sur la peau. Sens de lecture : flanc gauche vers l'arriere, flanc droit vers le nez ; sous le ventre, nez en haut."""
    L = []; f = lambda n: [float(x) for x in n]
    for c in "dg":
        a, y = TR.STATIQUE[c]; co = 1 if c == "g" else -1; k = TR.carte_stat(c); o = k.flanc([(a + .06, y)], co) + (co * .985, 0); P, N = k.point(o)[0], k.normale(o)[0]
        L.append(dict(nom="keep_clean_" + c, sur="PEAU_AR_" + c.upper(), o=f(P), n=f(N), x=(0, 0, -co), l=2.86, h=1.10, libelle="KEEP CLEAN : ne pas boucher la prise statique " + ("gauche" if co > 0 else "droite"), ref="[P] N90KJ, N961PG"))
    P, N = sur_flanc([17.83], [-304.50], -1); L.append(dict(nom="elt_ici", sur="EQ_TRAPPE_ELT", o=f(P[0]), n=f(N[0]), x=(0, -.125, 1), l=2.86, h=2.06, libelle="Triangle rouge de la balise de détresse : ELT LOCATED HERE", ref="[O] manuel, plaquette n° 30 ; [M] N14NX, N961PG, F-HAHF"))
    P, N = sur_flanc([PLAQUE_G[1]], [PLAQUE_G[0]], 1); L.append(dict(nom="plaque_constructeur", sur="EQ_PLAQUE_CONSTRUCTEUR", o=f(P[0]), n=f(N[0]), x=(0, 0, -1), l=3.50, h=2.44, libelle="Plaque du constructeur : type et certificat, numéro de série laissé vide", ref="[M] N14NX, vue de près", rug=.4))
    P, N = sur_peau([0, 0], [-138.8, -162.6], True)
    for i in (0, 1): L.append(dict(nom="radioalt_%d" % (i + 1), sur="EQ_RADIOALT_%d" % (i + 1), o=f(P[i]), n=f(N[i]), x=(1, 0, 0), l=2.36, h=3.36, libelle="Radioaltimètre : flèche vers l'avant et consigne DO NOT PAINT", ref="[O] S67-2002"))
    P, N = sur_flanc([-19.95], [-75.02], 1); L.append(dict(nom="cric_avant", sur="PEAU_AV_V", o=f(P[0]), n=f(N[0]), x=(0, 0, -1), l=1.92, h=1.50, libelle="Repère jaune du point de levage avant", ref="[M] F-HAHF et N330KT"))
    for i, (co, a, y, s) in enumerate(((1, -74.15, 3.6, "PEAU_AV_G"), (-1, -74.15, 3.6, "PEAU_AV_D"), (1, -194.6, .74, "PEAU_MI_G"), (-1, -221.65, .05, "PEAU_MI_D"), (1, -362.6, 12.2, "PEAU_AR_V"), (-1, -362.6, 12.2, "PEAU_AR_V"))):
        P, N = sur_flanc([y], [a], co); L.append(dict(nom="point_jaune_%d" % (i + 1), sur=s, o=f(P[0]), n=f(N[0]), x=(0, 0, -co), l=.42, h=.72, libelle="Repère jaune en forme de flèche trapue, pointe en haut", ref="[M] N330KT, N961PG, N14NX, N90KJ"))
    for co, a, y, l, h, s in ((1, -351.35, 12.70, 2.70, .66, "PEAU_AR_G"), (-1, -351.10, 14.45, 2.05, .50, "PEAU_AR_D")):      # numero de serie peint sous chaque plaque : N14NX (hauteur .66, largeur 2,7, .33 po sous la plaque) et F-HAHF a gauche, F-HAHF et N961PG a droite, plus petit [M]
        P, N = sur_flanc([y], [a], co); L.append(dict(nom="numero_" + ("g" if co > 0 else "d"), sur=s, o=f(P[0]), n=f(N[0]), x=(0, 0, -co), l=l + .10, h=h + .10, libelle="Numéro de série peint sous la plaque (chiffres d'essai)", ref="[M] N14NX, F-HAHF et N961PG"))
    return L


# ------------------------------------------------------------------ assemblage
def pieces():
    L = []; d = lambda p, nom, lib, ref, ecl, **k: L.append(dict(dict(p=p, nom=nom, os_="FUSELAGE", libelle=lib, ref=ref, eclate=ecl, atlas="Q", densite=1.25), **k))
    # ---- toit
    xp = transpondeur(); sx = semelle_xpdr(); H = (0, 12, 0); B = (0, -12, 0); M = assise(0, -148.42, -152.62); d(xp.T(M) + cordon(M, sx), "EQ_XPDR_TOIT", "Antenne du transpondeur, sur le toit : lame blanche collée au mastic", "[M] quatre photos calées, [O] Comant CI 105", H)
    V = []; GP = []
    for nom, x, h, lib in (("EQ_GPS_G", 1.77, .85, "Antenne GPS de gauche (GPS et météo par satellite)"), ("EQ_GPS_D", -1.77, .80, "Antenne GPS de droite")):
        M = assise(x, -159.65, -164.35) @ tra(2.35, 0, 0); d(gps(nom, M, h), nom, lib, "[M] [O] GA 36 et GA 37", H); GP.append(cordon(M, contour_gps())); V.append(T.seme(vis(.34), [M @ tra(a, b, h - .40) @ rot("Z", 25 * i) for i, (a, b) in enumerate(VIS_GPS)]))
    MJ = assise(0, -185.25, -190.88); M1 = MJ @ tra(0, 0, .07); otas = tas("EQ_TAS_TOIT", M1); d(otas, "EQ_TAS_TOIT", "Antenne de détection du trafic, sur le toit : deux lames parallèles", "[M] sept photos, [O] GA 58", H); GP.append(joint_plat(MJ, contour_tas(), .07)); V.append(T.seme(vis(.30), [M1 @ tra(a, b, .335) @ rot("Z", 31 * i) for i, (a, b) in enumerate(VIS_TAS)]))
    M = assise(0, -211.53, -215.07) @ tra(1.77, 0, 0); d(iridium("EQ_IRIDIUM", M), "EQ_IRIDIUM", "Antenne du téléphone par satellite Iridium : pastille ronde", "[M] [O] CI 490-490", H); GP.append(cordon(M, cercle(0, 0, 1.77, 40))); V.append(T.seme(vis(.36), [M @ tra(a, b, .405) @ rot("Z", 57 * i) for i, (a, b) in enumerate(VIS_IRI)]))
    MC = assise(0, -224.6, -229.5); o2 = vhf("EQ_COM2_LAME", MC); d(o2, "EQ_COM2_LAME", "Antenne VHF n° 2, sur le toit : lame inclinée vers l'arrière et pied à six vis", "[M] six photos, [O] Chelton 16-21", (0, 16, 0)); d(vhf_tube(MC) + vhf_bande(MC), "EQ_COM2_TUBE", "Antenne VHF n° 2 : tube horizontal en bout de lame et bande de bord d'attaque", "[M] [O] Chelton 16-21", (0, 22, 0)); GP.append(cordon(MC, contour_com())); V.append(T.seme(vis(.33), [MC @ tra(a, b, .380) @ rot("Z", 41 * i) for i, (a, b) in enumerate(VIS_COM)]))
    # ---- balise de detresse
    oelt, ME = elt("EQ_ELT_ANTENNE"); d(oelt, "EQ_ELT_ANTENNE", "Antenne de la balise de détresse : fouet blanc sur pied conique, à droite du toit", "[M] six photos calées, [O] Artex 110-338", (-6, 14, 0)); GP.append(cordon(ME, contour_elt(), .10, .055, "joint_noir")); V.append(T.seme(vis(.27), [ME @ tra(a, b, .245) @ rot("Z", 37 * i) for i, (a, b) in enumerate(VIS_ELT)]))
    # ---- ventre
    V2 = []; GV = []
    for nom, x, a0, lib in (("EQ_XPDR_VENTRE_G", 11.6, -109.77, "Antenne de transpondeur sous le ventre, côté gauche"), ("EQ_XPDR_VENTRE_D", -11.6, -109.77, "Antenne de transpondeur sous le ventre, côté droit"), ("EQ_DME", 0.0, -192.3, "Antenne du mesureur de distance (DME), sous le ventre")):
        M = assise(x, a0, a0 - 4.20, True); d(xp.T(M) + cordon(M, sx, fin="joint_noir"), nom, lib, "[M] sept photos, [O] Comant CI 105" if x else "[M] N90KJ, [O] Comant CI 105", B)
    M3, c3 = com3(); GV.append(cordon(M3, contour_com3(), fin="joint_noir")); V2.append(T.seme(vis(.23), [M3 @ tra(a, b, .112) @ rot("Z", 23 * i) for i, (a, b) in enumerate(VIS_COM3)])); d(c3, "EQ_COM3", "Antenne VHF n° 3, sous le ventre : lame coudée et fouet vers l'arrière", "[M] F-HAHF (deux photos) et N330KT ; [E] vis", B)
    MJ = assise(0, -213.75, -219.38, True); M2 = MJ @ tra(0, 0, .07); d(copie(otas, "EQ_TAS_VENTRE", M1, M2), "EQ_TAS_VENTRE", "Antenne de détection du trafic, sous le ventre", "[M] [O] GA 58", B); GV.append(joint_plat(MJ, contour_tas(), .07)); V2.append(T.seme(vis(.30), [M2 @ tra(a, b, .335) @ rot("Z", 31 * i) for i, (a, b) in enumerate(VIS_TAS)]))
    MD = assise(0, -233.5, -238.4, True); d(copie(o2, "EQ_COM1_LAME", MC, MD), "EQ_COM1_LAME", "Antenne VHF n° 1, sous le ventre : lame inclinée vers l'arrière et pied à six vis", "[M] [O] Chelton 16-21", (0, -16, 0)); d(vhf_tube(MD) + vhf_bande(MD), "EQ_COM1_TUBE", "Antenne VHF n° 1 : tube horizontal en bout de lame et bande de bord d'attaque", "[M] [O] Chelton 16-21", (0, -22, 0)); GV.append(cordon(MD, contour_com(), fin="joint_noir")); V2.append(T.seme(vis(.33), [MD @ tra(a, b, .380) @ rot("Z", 41 * i) for i, (a, b) in enumerate(VIS_COM)]))
    o, MM = marker("EQ_MARKER"); d(o, "EQ_MARKER", "Antenne de radiobornes (marker) : bande blanche à nervure en flèche, bas du flanc droit", "[M] F-HAHF, N961PG, N4MD et D-FBNV, [O] liste du 940 : 6216-82-00", (-8, -8, 0)); GV.append(cordon(MM, contour_marker(), .20, .055, "joint_noir")); V2.append(T.seme(vis(.235), [MM @ tra(a, b, .064) @ rot("Z", 43 * i) for i, (a, b) in enumerate(VIS_MARK)]))
    for i, a in enumerate((-138.8, -162.6)):
        M, p = radioalt(a); n = "EQ_RADIOALT_%d" % (i + 1); d(p, n, "Antenne %s du radioaltimètre : plaque blanche affleurante sous le ventre" % ("avant", "arrière")[i], "[M] [O] S67-2002", B); GV.append(cordon(M, rect(3.65, 3.50, .24, pas=15), .06, .05, "joint_noir")); V2.append(T.seme(vis(.375), [M @ tra(x, y, .146) @ rot("Z", 29 * j) for j, (x, y) in enumerate(VIS_RA)]))
    s, l = ailette(); d(s, "EQ_AILETTE_SEMELLE", "Ailette sous le flanc gauche : semelle collée sur la peau", "[M] [O] MT-Propeller SB 28", (8, -8, 0)); d(l, "EQ_AILETTE_LAME", "Ailette : lame de 2 mm qui redresse l'écoulement de l'hélice à cinq pales", "[M] [O] MT-Propeller SB 28", (12, -12, 0))
    # ---- flancs
    for c, n, x in (("g", "gauche", 8), ("d", "droite", -8)): p, _ = prise(c); d(p, "EQ_STATIQUE_" + c.upper(), "Prise de pression statique %s : disque d'aluminium à deux trous" % n, "[M] N90KJ, N961PG", (x, 0, 0))
    o_, f, Lq, b = trappe_elt(); d(o_, "EQ_TRAPPE_ELT", "Trappe de la balise de détresse, à droite : panneau affleurant", "[M] N90KJ", (-12, 0, 0), densite=1.0); d(f, "EQ_TRAPPE_FEUILLURE", "Feuillure de la trappe de la balise", "[E]", (-4, 0, 0), densite=.7, niv=3)
    d(Lq[0], "EQ_LOQUET_AR", "Loquet affleurant de la trappe : palette", "[M] N90KJ", (-15, 0, 0)); d(Lq[1], "EQ_LOQUET_AV", "Loquet affleurant de la trappe : bouton", "[M] N90KJ", (-15, 0, 0)); d(b, "EQ_LOQUET_FOND", "Boîtier du loquet", "[E]", (-8, 0, 0), densite=.6, niv=2)
    o_, k = grille(); d(o_, "EQ_GRILLE", "Grille du condenseur de climatisation : plaque polie à dix ouïes", "[M] N90KJ, N961PG", (-10, -3, 0)); d(T.seme(vis(.26), [m @ rot("Z", 33 * i) for i, m in enumerate(T.reperes(k, k.flanc(VIS_GRILLE, -1), .055))]), "EQ_GRILLE_VIS", "Vis de la grille du condenseur", "[M] ; [E] côtés", (-13, -4, 0), niv=1, ouvert=1)
    p, b = caisson_grille(); d(p, "EQ_GRILLE_CAISSON", "Caisson derrière la grille du condenseur", "[E]", (-4, -1, 0), densite=.4, niv=3); d(b, "EQ_GRILLE_FOND", "Fond du caisson de la grille", "[E]", (-2, -1, 0), densite=.4, niv=3)
    o_, rv = plaque("EQ_PLAQUE_CONSTRUCTEUR", 80, *PLAQUE_G, 3.54, 2.48, 1, r=.03, bx=.118, by=.118); d(o_, "EQ_PLAQUE_CONSTRUCTEUR", "Plaque du constructeur, à gauche sous le plan horizontal", "[M] N14NX (vue de près), F-HAHF, OE-EMH", (8, 0, 0)); o_, rw = plaque("EQ_PLAQUE_IMMAT", -80, -351.6, 16.1, 4.1, 1.95, -1, fin="inox_poli"); d(o_, "EQ_PLAQUE_IMMAT", "Plaque d'inox gravée de l'immatriculation, laissée vierge", "[M] N90KJ, N961PG", (-8, 0, 0)); d(rv + rw, "EQ_PLAQUES_RIVETS", "Rivets aveugles des deux plaques", "[P]", (0, 0, -6), niv=1, ouvert=1)
    k = T.Carte(130.0); o_ = T.tole("EQ_PLAQUE_ECHELLE", k, T.direct(T.arrondi(k.flanc([(-118.58, -18.08), (-122.70, -18.18), (-122.70, -19.36), (-118.58, -19.26)], 1), .26, .07)), d0=-.022, d1=.050, maille=(.8, 1.4), biseau=.030, fin="alu_poli_ext", fin_dos="alu_poli_ext", bord=(.9, 1.2)); d(o_, "EQ_PLAQUE_ECHELLE", "Plaque d'appui de l'échelle, en métal poli, bas du flanc gauche", "[M] F-HAHF et N330KT", (8, -6, 0))
    # ---- nez
    p, c, n = ram_air(); d(p, "EQ_RAM_AIR", "Entrée d'air de secours RAM AIR : toile métallique devant le pare-brise droit", "[M] place, diamètre et teinte sombre sur un 960 et un 980 vus de l'avant ; mailles comptées sur un 850 ; [E] fil", (0, 8, 0), ouvert=1); d(c, "EQ_RAM_AIR_CONDUIT", "Conduit de l'entrée d'air de secours", "[E]", (0, 3, 0), densite=.5, niv=3)
    d(somme(GP), "EQ_JOINTS_TOIT", "Filets de mastic blanc au pied des antennes du toit ; joints sombres sous le détecteur de trafic et la balise", "[P]", (0, 5, 0), niv=2); d(somme(GV), "EQ_JOINTS_VENTRE", "Filets de mastic sombre au pied des antennes du ventre", "[P] N90KJ", (0, -5, 0), niv=2)
    d(somme(V), "EQ_VIS_TOIT", "Vis à empreinte cruciforme des antennes du toit", "[O] [P]", (0, 20, 0), niv=1, ouvert=1); d(somme(V2), "EQ_VIS_VENTRE", "Vis à empreinte cruciforme des antennes du ventre", "[O] [P]", (0, -20, 0), niv=1, ouvert=1)
    return L


DECORS = _etiquettes()

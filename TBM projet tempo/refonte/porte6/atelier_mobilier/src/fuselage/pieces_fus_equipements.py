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


import surface_lisse as SL, maille_peau as MP, bandes_lisses as PL, pieces_fus_empennage as QE


# ------------------------------------------------------------------ outils
def sur_peau(x, a, dessous=False):
    """points et normales de la peau, toit ou ventre : la surface lisse sur laquelle la tôle est réellement maillée."""
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); t = S.theta_x(x, a, dessous); return MP.surface(t, a), SL.normale(t, a)


def sur_flanc(y, a, cote):
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); t = S.theta_y(y, a, cote); return MP.surface(t, a), SL.normale(t, a)


def assise(x, a0, a1, dessous=False, penche=0.0):
    """repere d'une semelle posee sur la peau, nez en (x, a0), queue en (x, a1). penche : degres ajoutes autour de l'axe X (bout vers l'exterieur)."""
    P, N = sur_peau([x, x], [a0, a1], dessous); X = P[1] - P[0]; N = N.mean(0); M = repere(P[0], N - (N @ X) * X / (X @ X), X)
    return M @ rot("X", penche) if penche else M


def en_h(M, P):
    """points du repere local -> repere H."""
    P = np.asarray(P, float); return P @ M[:3, :3].T + M[:3, 3]


def carte_de(M, C):
    """contour (x, y) d'une semelle -> carte locale de la peau et contour (u, a) direct."""
    C = np.asarray(C, float); P = en_h(M, np.c_[C, np.zeros(len(C))]); c = P.mean(0); k = PL.Carte(math.degrees(math.atan2(c[0], c[1] - float(S.YC(c[2]))))); return k, T.direct(k.de_points(P))


def pied(M, C, bande="mastic_peint", e=.075, k=1.5, leve=.008):
    """joint au pied d'une semelle de contour C (repère local) : bande de tôlerie posée sur la peau, son milieu à e du bord. Le mastic peint n'a que du relief : sa couleur est celle de la peau, quelle que soit la livrée."""
    c, Q = carte_de(M, C); return autour(c, Q, bande, e, k, leve)


def autour(c, Q, bande="mastic_peint", e=.075, k=1.5, leve=.008):
    """la même autour d'un contour (u, a) de la carte c."""
    Q = T.decale(T.direct(Q), e); return QE.filet((c.point(Q), c.normale(Q)), bande, k, True, leve)


def noir(M, C, e=.035, k=.62): return pied(M, C, "joint_noir", e, k)                  # trait de mastic sombre de 2,5 mm [P N90KJ]


def semis(P, N, d, tour=0.0, bande="vis_peinte_8"):
    """têtes de vis de diamètre d aux points P de normales N : décalcomanies de deux triangles, posées à plat. Relief seul (lettre H) : tête, cerne et croix gardent la couleur de la matière dessous, antenne peinte ou métal du puits."""
    s, QE._PEAU[0] = QE._PEAU[0], None
    try: return QE.tetes((P, N), bande, d, .004, tour)
    finally: QE._PEAU[0] = s


def tetes(M, P, d, z=0.0, tour=0.0): P = np.asarray(P, float); return semis(en_h(M, np.c_[P, np.full(len(P), z)]), np.tile(M[:3, 2], (len(P), 1)), d, tour)      # les mêmes aux points (x, y) du repère M, à la hauteur z


def serre3(s, k=3):
    """abscisses d'un demi-contour k fois plus serrées : une sur k est d'origine. Les normales se calculent sur la pile serrée, la maille ne garde que l'origine."""
    f = np.arccos(1 - 2 * np.clip(s, 0, 1)); f = np.interp(np.arange(k * (len(f) - 1) + 1) / k, np.arange(len(f)), f); return (1 - np.cos(f)) / 2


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


def copie(o, nom, M1, M2):
    """meme piece moulee posee ailleurs : sommets et normales sont transportes."""
    m = o.data.copy(); D = W_BL @ M2 @ np.linalg.inv(M1) @ np.linalg.inv(W_BL); n = len(m.vertices); V = np.empty(3 * n); m.vertices.foreach_get("co", V); N = np.empty(3 * len(m.loops)); m.corner_normals.foreach_get("vector", N)
    m.vertices.foreach_set("co", (V.reshape(-1, 3) @ D[:3, :3].T + D[:3, 3]).ravel()); m.update(); m.normals_split_custom_set((N.reshape(-1, 3) @ D[:3, :3].T).tolist()); m.update(); r = bpy.data.objects.new(nom, m); bpy.context.scene.collection.objects.link(r); r["normales"] = "champ"; return r


class Coque:
    """maillage direct à normales exactes, dans le repère local d'une pièce : anneaux cousus, plats, puits de vis, révolutions."""
    UP = np.array([0, 0, 1.0])

    def __init__(self, fin=BL): self.v, self.f, self.n, self.u, self.m, self.fin = [], [], [], [], [], fin
    def pts(self, P): i = len(self.v); self.v += [np.asarray(p, float) for p in P]; return list(range(i, len(self.v)))
    def face(self, I_, N, U): self.f.append(tuple(int(i) for i in I_)); self.n.extend(N); self.u.extend(U); self.m.append(self.fin)

    def bande(self, A, B, Na, Nb, u0=(0, 0)):
        """quadrilatères entre l'anneau A et l'anneau B placé dessous ou dehors, tous deux dans le sens direct vu du dessus."""
        n = len(A); V = self.v; s = np.r_[0, np.cumsum([np.linalg.norm(V[B[(i + 1) % n]] - V[B[i]]) for i in range(n)])]; t = np.mean([np.linalg.norm(V[a] - V[b]) for a, b in zip(A, B)])
        for i in range(n): j = (i + 1) % n; self.face((A[i], B[i], B[j], A[j]), (Na[i], Nb[i], Nb[j], Na[j]), [(u0[0] + s[i], u0[1] + t), (u0[0] + s[i], u0[1]), (u0[0] + s[i + 1], u0[1]), (u0[0] + s[i + 1], u0[1] + t)])

    def dessus(self, D, I_, N, bords, U=None):
        """nappe triangulée : D positions dans le plan déroulé, I_ sommets, N normales, bords : boucles d'indices dans D, le contour extérieur en dernier ; l'intérieur des autres reste vide. U : positions pour l'image, D par défaut."""
        from mathutils.geometry import delaunay_2d_cdt
        E = [(b[i], b[(i + 1) % len(b)]) for b in bords for i in range(len(b))]; D = np.asarray(D, float); V2, _, F2, ov, _, _ = delaunay_2d_cdt([tuple(x) for x in D.tolist()], E, [], 1, 1e-6)
        if len(V2) != len(D) or not all(ov): raise RuntimeError("nappe : %d points pour %d, bord croise en %s" % (len(V2), len(D), [tuple(round(x, 4) for x in v) for v, o in zip(V2, ov) if not o][:4]))
        ix = [o[0] for o in ov]; F2 = [[ix[i] for i in t] for t in F2]; m = D[np.array(F2)].mean(1); vide = np.zeros(len(F2), bool)
        for b in bords[:-1]: vide |= T.dedans(m, D[b])
        for t, v in zip(F2, vide):
            if v: continue
            if np.cross(D[t[1]] - D[t[0]], D[t[2]] - D[t[0]]) < 0: t = t[::-1]
            self.face([I_[i] for i in t], [N[i] for i in t], [(D if U is None else U)[i] for i in t])

    def puits(self, A, c, r, zf, u0, paroi=BL, fond=BL):
        """trou borgne sous l'anneau A : paroi de métal nu (l'insert, vu sur l'AT575-126) et fond sombre où se pose la tête de vis."""
        m = len(A); an = np.array([math.atan2(self.v[i][1] - c[1], self.v[i][0] - c[0]) for i in A]); co = np.stack([np.cos(an), np.sin(an), 0 * an], 1); C = self.pts(np.array([c[0], c[1], zf]) + r * co); q = 2 * PI * r / m; z = max(self.v[i][2] for i in A); f = self.fin; self.fin = paroi
        for i in range(m): j = (i + 1) % m; self.face((A[i], A[j], C[j], C[i]), (-co[i], -co[j], -co[j], -co[i]), [(u0[0] - i * q, u0[1] + z), (u0[0] - (i + 1) * q, u0[1] + z), (u0[0] - (i + 1) * q, u0[1] + zf), (u0[0] - i * q, u0[1] + zf)])
        self.fin = fond; self.face(C, [self.UP] * m, [(u0[0] + x, u0[1] + 1.6 + y) for x, y in r * co[:, :2]]); self.fin = f

    def empile(self, R, g, u0, bas=None, nor=None):
        """anneaux R (n, 3) cousus du haut vers le bas ; g : direction sortante en plan ; normales d'après la pente entre anneaux voisins, celle du dernier peut être imposée, ou toutes (nor). Rend les sommets et les normales."""
        A = [self.pts(r) for r in R]; t = np.c_[-g[:, 1], g[:, 0], np.zeros(len(g))]; N = []; n = len(g); s = np.r_[0, np.cumsum(np.linalg.norm(np.roll(R[-1], -1, 0) - R[-1], axis=1))]; y = u0[1]
        for i in range(len(R)): q = np.cross(R[min(i + 1, len(R) - 1)] - R[max(i - 1, 0)], t); N.append(q / np.linalg.norm(q, axis=1, keepdims=True))
        N[0] = np.tile(self.UP, (n, 1))
        if bas is not None: N[-1] = np.tile(np.asarray(bas, float), (n, 1)) if np.ndim(bas) == 1 else bas
        if nor is not None: N = nor
        for i in range(len(R) - 1):
            d = float(np.mean(np.linalg.norm(R[i + 1] - R[i], axis=1))); y -= d
            for j in range(n): k = (j + 1) % n; self.face((A[i][j], A[i + 1][j], A[i + 1][k], A[i][k]), (N[i][j], N[i + 1][j], N[i + 1][k], N[i][k]), [(u0[0] + s[j], y + d), (u0[0] + s[j], y), (u0[0] + s[j + 1], y), (u0[0] + s[j + 1], y + d)])
        return A, N

    def nappe(self, R, u0, bouts=(True, True), rangs=None, pas=1, ferme=True):
        """anneaux quelconques (m, n, 3) empilés du bas vers le haut, sens direct vu du dessus : normales par différences centrées sur la pile serrée, dont la maille ne garde que les rangs donnés et une colonne sur pas (ou celles de la liste pas) ; bouts fermés par un plat. ferme = False : nappe ouverte, les colonnes ne font pas le tour."""
        R = np.asarray(R, float); W = np.roll(R, -1, 1) - np.roll(R, 1, 1)
        if not ferme: W[:, 0], W[:, -1] = R[:, 1] - R[:, 0], R[:, -1] - R[:, -2]
        N = np.cross(W, np.concatenate([R[1:2] - R[:1], R[2:] - R[:-2], R[-1:] - R[-2:-1]])); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12); g = np.arange(len(R)) if rangs is None else np.asarray(rangs); p_ = np.arange(R.shape[1])[::pas] if np.ndim(pas) == 0 else np.asarray(pas); R, N = R[g][:, p_], N[g][:, p_]; m, n = R.shape[:2]; I_ = [self.pts(r) for r in R]; nc = n if ferme else n - 1
        s = np.concatenate([np.zeros((m, 1)), np.cumsum(np.linalg.norm(np.diff(np.concatenate([R, R[:, :1]], 1), axis=1), axis=2), 1)], 1); s = s - s[:, n // 2:n // 2 + 1]; y = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=2).mean(1))]
        for i in range(m - 1):
            for j in range(nc): k = (j + 1) % n; self.face((I_[i][j], I_[i][k], I_[i + 1][k], I_[i + 1][j]), (N[i][j], N[i][k], N[i + 1][k], N[i + 1][j]), [(u0[0] + s[i][j], u0[1] + y[i]), (u0[0] + s[i][j + 1], u0[1] + y[i]), (u0[0] + s[i + 1][j + 1], u0[1] + y[i + 1]), (u0[0] + s[i + 1][j], u0[1] + y[i + 1])])
        for i, c in ((0, -1), (m - 1, 1)):
            if bouts[0 if c < 0 else 1]:
                Q = R[i] - R[i].mean(0); z = np.cross(Q, np.roll(Q, -1, 0)).sum(0); z /= np.linalg.norm(z); e = Q[0] / np.linalg.norm(Q[0]); w = np.cross(z, e); q = list(range(n))[::c]; self.face([I_[i][j] for j in q], [z * c] * n, [(u0[0] + c * float(Q[j] @ e), u0[1] + (y[-1] + 2 if c > 0 else -2) + float(Q[j] @ w)) for j in q])
        return I_

    def tourne(self, prof, n, u0, dedans=False, fins=None, lisse=False):
        """révolution autour de Z : prof = [(rayon, hauteur), ...] du bas vers le haut ou de l'axe vers le bord ; dedans : on la voit de l'intérieur. Chaque segment garde sa normale (arêtes vives), sauf lisse. Un rayon nul ferme par un plat."""
        a = np.arange(n) * 2 * PI / n; cs = np.stack([np.cos(a), np.sin(a), 0 * a], 1); pr = np.asarray(prof, float); d = np.diff(pr, axis=0); no = np.stack([d[:, 1], -d[:, 0]], 1); no /= np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-12); no = -no if dedans else no; y = np.r_[0, np.cumsum(np.linalg.norm(d, axis=1))]; I_ = [None if r < 1e-9 else self.pts(r * cs + (0, 0, z)) for r, z in pr]; f = self.fin
        nq = np.r_[no[:1], no[1:] + no[:-1], no[-1:]]; nq /= np.maximum(np.linalg.norm(nq, axis=1, keepdims=True), 1e-12); vec = lambda q: q[0] * cs + (0, 0, q[1])
        for i in range(len(d)):
            self.fin = fins[i] if fins else f; A, B = I_[i], I_[i + 1]; Na, Nb = (vec(nq[i]), vec(nq[i + 1])) if lisse else (vec(no[i]),) * 2; r = max(pr[i, 0], pr[i + 1, 0])
            if A is None or B is None:
                q, z = (B, Nb) if A is None else (A, Na); up = no[i, 1] > 0; o = range(n) if up else range(n - 1, -1, -1); self.face([q[j] for j in o], [np.array([0, 0, 1.0 if up else -1.0])] * n, [(u0[0] + 20 + (1 if up else -1) * r * cs[j, 0], u0[1] + y[i] + r * cs[j, 1]) for j in o]); continue
            for j in range(n):
                k = (j + 1) % n; q = [(A[j], Na[j], j, y[i]), (A[k], Na[k], j + 1, y[i]), (B[k], Nb[k], j + 1, y[i + 1]), (B[j], Nb[j], j, y[i + 1])]; q = q[::-1] if dedans else q; self.face([w[0] for w in q], [w[1] for w in q], [(u0[0] + (-1 if dedans else 1) * 2 * PI * r * w[2] / n, u0[1] + w[3]) for w in q])
        self.fin = f; return I_

    def fond(self, A, u0): self.face(A[::-1], [-self.UP] * len(A), [(u0[0] - self.v[i][0], u0[1] + self.v[i][1]) for i in A[::-1]])

    def avec(self, K, M=None, du=0.0):
        """ajoute une autre coque, posée par le repère M."""
        o = len(self.v); M = np.eye(4) if M is None else M; self.v += list(en_h(M, np.array(K.v))); self.f += [tuple(i + o for i in f) for f in K.f]; self.n += list(np.array(K.n, float) @ M[:3, :3].T); self.u += [(u + du, v) for u, v in K.u]; self.m += K.m; return self

    def borne(self, amax=66.0):
        """une normale de coin ne s'écarte pas de plus de amax degrés de sa face : aux pointes, la dérivée du profil dégénère et ferait une tache noire."""
        i = 0; c, s = math.cos(math.radians(amax)), math.sin(math.radians(amax)); V = np.array(self.v, float)
        for f in self.f:
            q = V[list(f)]; g = np.cross(q, np.roll(q, -1, 0)).sum(0); l = np.linalg.norm(g)
            for j in range(i, i + len(f)):
                n = np.asarray(self.n[j], float)
                if l > 1e-12 and n @ g < c * l: t = n - (n @ g) / l ** 2 * g; m = np.linalg.norm(t); self.n[j] = g / l if m < 1e-9 else c * g / l + s * t / m
            i += len(f)

    def objet(self, nom, M=None): self.borne(); M = np.eye(4) if M is None else M; return T._objet(nom, en_h(M, np.array(self.v)), self.f, np.array(self.n, float) @ M[:3, :3].T, np.array(self.u, float), self.m)


def dehors(C):
    """normales sortantes d'un contour direct, ponderees par la longueur des cotes : un long cote droit garde sa normale."""
    d = np.roll(C, -1, 0) - C; no = np.stack([d[:, 1], -d[:, 0]], 1); g = no + np.roll(no, 1, 0); return g / np.linalg.norm(g, axis=1, keepdims=True)


def rond_de(c, r, m=18): a = np.arange(m) * 2 * PI / m; return np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1)


def pastille(C0, h, re, trous=(), rt=0.0, zf=0.0, rond=None, zb=-.05, pas=3, m=16, haut=None, bout=0.0, fin=BL):
    """pastille moulée, dessous ouvert : dessus plat, arrondi elliptique large de re (plus bout aux deux extrémités) et haut de haut (re par défaut), flanc droit, puits de vis qui peuvent entamer l'arrondi. C0 : contour direct ; rond : rayon du contour s'il est circulaire."""
    C0 = np.asarray(C0, float); n = len(C0); g = dehors(C0); K = Coque(fin); hz = haut or re; large = lambda u: re + bout * u[:, :1] ** 2

    def pose(P):                                                                # points (x, y) -> domaine deroule, point 3D, normale
        if rond is None:                                                        # distance au contour, normale interpolee le long du cote le plus proche
            B = np.roll(C0, -1, 0) - C0; t = np.clip(((P[:, None] - C0) * B).sum(2) / (B * B).sum(1), 0, 1); d = np.linalg.norm(P[:, None] - C0 - t[..., None] * B, axis=2); i = d.argmin(1); a = np.arange(len(P)); t = t[a, i][:, None]; u = g[i] * (1 - t) + g[(i + 1) % n] * t; u /= np.linalg.norm(u, axis=1, keepdims=True); r = -d[a, i]; q = 0.0
        else: r = np.linalg.norm(P, axis=1); u = P / np.maximum(r, 1e-9)[:, None]; q = rond
        e = large(u); k = np.clip((r[:, None] - q + e) / e, 0, 1); f = np.arcsin(k); N = np.c_[u * k / e, np.cos(f) / hz]; return P + u * (e * (f - k)), np.c_[P, h - hz * (1 - np.cos(f))], N / np.linalg.norm(N, axis=1, keepdims=True)
    L = [pose(rond_de(t, rt, m)) for t in trous]; nt = m * len(trous); e = large(g)
    for f in np.linspace(0, PI / 2, pas + 1): N = np.c_[g * math.sin(f) / e, np.full(n, math.cos(f) / hz)]; L.append((C0 - e * g + e * f * g, np.c_[C0 - e * (1 - math.sin(f)) * g, np.full(n, h - hz * (1 - math.cos(f)))], N / np.linalg.norm(N, axis=1, keepdims=True)))
    D, X, N = (np.concatenate([q[i] for q in L]) for i in range(3)); garde = np.ones(len(D), bool)
    for t in trous: garde[nt:] &= np.linalg.norm(X[nt:, :2] - np.asarray(t), axis=1) > rt + .05
    garde[-n:] = True; D, X, N = D[garde], X[garde], N[garde]; I_ = K.pts(X); e = len(D) - n; bords = [list(range(k * m, k * m + m)) for k in range(len(trous))] + [list(range(e, e + n))]; K.dessus(D, I_, N, bords); G = np.c_[g, np.zeros(n)]; K.bande(I_[e:], K.pts(np.c_[C0, np.full(n, zb)]), G, G, (0, 8))
    for k, t in enumerate(trous): K.puits([I_[i] for i in bords[k]], t, rt, zf, (32 + 3 * k, 0))
    return K


# ------------------------------------------------------------------ transpondeurs et DME : lame Comant CI 105, 82 mm de haut, fixee par deux goujons sans vis visibles
# forme tiree de la photo du fabricant par calage d'une camera (hauteur officielle, reste un cinquieme de pixel, soit .004 po) ; places et aplombs mesures sur N330KT, N960DH, OE-EMH et N961PG
XPDR = dict(x0=.12, x1=4.23, w=.554, h=3.23)


def goutte_x(s): return goutte(s, .466, 1.5, .482, 1.755)                             # bord inferieur de la photo reprojete sur le plan de pose : reste .007 po


S_SEM, S_LAM = (serre3(q) for q in (tour(lambda s: .554 * goutte_x(s), 4.11, 8, .15, .6), tour(lambda s: .19 * profil(s), 2.4, 8)))      # abscisses de la semelle et de la lame, trois fois plus serrées que la maille


def semelle_xpdr(e=0.0):
    """contour (x, y) de la semelle, retreci de e."""
    q = XPDR; return anneau((q["x0"] + e, 0, 0), (q["x1"] - e, 0, 0), q["w"] - e, goutte_x, s=S_SEM)[:, :2]


def transpondeur():
    """semelle en barque à bord rond, congé court devant et derrière, large sur les côtés, lame trapézoïdale : bord de fuite d'aplomb, bord d'attaque incliné de 32 degrés, coins du haut très arrondis."""
    q, h = XPDR, XPDR["h"]; x0, x1, w = q["x0"], q["x1"], q["w"]; R = [anneau((x0 + e, 0, z), (x1 - e, 0, z), w - e, goutte_x, s=S_SEM) for z, e in ((-.06, 0), (.112, 0), (.171, .017), (.220, .055), (.256, .115))]
    xa = lambda z: .741 + .622 * (z - .88); xb = lambda z: 3.673 - .003 * (z - .88); t = lambda z: np.interp(z, [.3, .9, 3.23], [.251, .196, .156]); e = .145; z0 = .2674; rond = lambda q, p: (1 - min(1, max(0, q))) ** p
    for z in (.2674, .285, .311, .344, .391, .462, .565, .719):
        g, k = rond((z - z0) / .2125, 2.2), rond((z - z0) / .513, 1.9); f = lambda s, k=k, z=z: k * (w - e) * goutte_x(s) + (1 - k) * t(z) * profil(s); R.append(anneau((xa(z) * (1 - g) + (x0 + e) * g, 0, z), (xb(z) * (1 - g) + (x1 - e) * g, 0, z), 1, f, s=k * S_SEM + (1 - k) * S_LAM))
    rz, r0, r1 = .302, .412, .432; R.append(anneau((xa(1.8), 0, 1.8), (xb(1.8), 0, 1.8), t(1.8), profil, s=S_LAM))
    for an in (0, 15, 29, 42, 54, 66, 78, 90):
        c, s_ = math.cos(math.radians(an)), math.sin(math.radians(an)); z = h - rz * (1 - s_); k = max(.22, math.sqrt(max(0, 1 - (max(0, z - (h - .13)) / .13) ** 2))); R.append(anneau((xa(z) + r0 * (1 - c), 0, z), (xb(z) - r1 * (1 - c), 0, z), t(z) * k, profil, s=S_LAM))
    K = Coque(); K.nappe(R, (0, 0), (False, True), [0, 1, 3, 4, 6, 8, 10, 12, 14, 16, 18, 20, 21], 3); return K


# ------------------------------------------------------------------ GPS : GA 36 et GA 37, 119 x 76 mm, quatre vis au fond de chambrages
def contour_gps(e=0.0, pas=11):
    """longs côtés droits, bouts bombés à coins ronds."""
    l, w = 2.355 - e, 1.5 - e; R = 3.0; y = np.array([-.42, 0, .42]); x = l - R + np.sqrt(R * R - y * y); xc = l - R + math.sqrt(R * R - w * w); D = [(-xc, -w), (xc, -w)] + list(zip(x, y)) + [(xc, w), (-xc, w)] + [(-a, b) for a, b in zip(x[::-1], y[::-1])]
    r = [.95, .95] + [0] * 3 + [.95, .95] + [0] * 3; return np.array(adouci(D, r, pas))


VIS_GPS = [(sx * 1.74, sy * .84) for sx in (1, -1) for sy in (1, -1)]              # mesure sur la photo d'une AT575-126


def gps(nom, M, h):
    """galette d'épaisseur h, arête supérieure très arrondie : .42 po sur les flancs (photo d'une AT575-126 vue de dessus), .58 po aux bouts (profil de N90KJ, F-HAHF et N960DH)."""
    return pastille(contour_gps(), h, .42, VIS_GPS, .205, h - .40, haut=.52, bout=.16).objet(nom, M)


# ------------------------------------------------------------------ detecteurs de trafic GA 58 : deux lames sur une embase, 143 x 102 x 75 mm
# cotes hors tout du fabricant ; ecartement, bords des lames, bombe des bouts, rayons et vis tires de sa photo par calage d'une camera (reste .3 a .5 pixel, soit .006 po)
TAS = dict(l=5.63, w=4.03, h=2.97, y=1.335)
VIS_TAS = [(.56, .87), (.56, -.87), (5.07, .87), (5.07, -.87)]


def contour_tas(pas=20):
    """côtés droits, bouts bombés, coins très ronds ; nez en x = 0."""
    l, w, f = TAS["l"], TAS["w"] / 2, .47; y = np.array([-1.05, 0, 1.05]); b = f * (1 - (y / w) ** 2); D = [(f, -w), (l - f, -w)] + list(zip(l - f + b, y)) + [(l - f, w), (f, w)] + list(zip((f - b)[::-1], y[::-1])); return np.array(adouci(D, ([.785] * 2 + [0] * 3) * 2, pas))


def tas(nom, M):
    """embase à lisière mince et bord très rond, deux lames en trapèze à congés ; les quatre vis sont posées par pieces()."""
    K = Coque(); C0 = contour_tas(); g = dehors(C0); n = len(C0); h, hp, hw, r = TAS["h"], .39, .118, .165; aq = np.radians([0, 45, 90]); co, si = np.r_[np.cos(aq), -np.sin(aq), -np.cos(aq), np.sin(aq)], np.r_[np.sin(aq), np.cos(aq), -np.sin(aq), -np.cos(aq)]; gl = np.stack([co, si], 1); sx, sy = np.repeat([1, -1, -1, 1], 3), np.repeat([1, 1, -1, -1], 3)

    def section(z, dx, dy, y0):                                                 # rectangle à coins ronds : bords inclinés de 9 degrés, retrait dx en long et dy en large
        xa = .728 + (z - .55) * .1574 + dx; b = hw - dy; c = max(.095 - dy, .012); return np.stack([np.where(sx > 0, TAS["l"] - xa - c, xa + c) + c * co, y0 + sy * (b - c) + c * si, np.full(12, z)], 1)
    ro = lambda z, q: q - math.sqrt(max(0, q * q - max(0, z - h + q) ** 2)); bords, D, I_ = [], [], []; o = 0
    for s in (1, -1):
        R = [section(z, ro(z, .115), ro(z, .075), s * TAS["y"]) for z in (h, h - .018, h - .060, h - .115)] + [section(hp + r * (1 - math.cos(f)), -r * (1 - math.sin(f)), -r * (1 - math.sin(f)), s * TAS["y"]) for f in np.radians([90, 45, 0])]
        A, _ = K.empile(R, gl, (0 if s > 0 else 14, -8), K.UP); K.face(A[0], [K.UP] * 12, [(x, y * 1.0 - 12 * s) for x, y, _ in R[0]]); I_ += A[-1]; D.append(R[-1][:, :2]); bords.append(list(range(o, o + 12))); o += 12
    P = [(.245 - .190 * math.sin(f), hp - .22 * (1 - math.cos(f))) for f in np.radians([0, 38, 90])] + [(.050, .105), (.015, .080), (0, .052), (0, -.12)]; R = [np.c_[C0 - e * g, np.full(n, z)] for e, z in P]; A, _ = K.empile(R, g, (0, -2), np.c_[g, np.zeros(n)]); D.append(R[0][:, :2]); I_ += A[0]; bords.append(list(range(o, o + n))); D = np.concatenate(D); K.dessus(D, I_, np.tile(K.UP, (len(D), 1)), bords)
    return K.objet(nom, M)


# ------------------------------------------------------------------ Iridium CI 490-490 : pastille de 90 mm
VIS_IRI = [(1.36 * math.cos(w), 1.36 * math.sin(w)) for w in np.radians([39, 129, 219, 309])]      # reperes tournes de 6 degres : encoches vues sur N90KJ et F-HAHF


def iridium(nom, M, h=.87, R=1.77):
    """dessus plat et très grand arrondi (.60 po) entamé par les quatre puits : profil lu sur N90KJ ; hauteur hors tout .91 po avec le dessus du toit bombé, soit 23 mm (fiche du fabricant : 20 à 23) [O]."""
    return pastille(cercle(0, 0, R, 26), h, .60, VIS_IRI, .222, .35, rond=R).objet(nom, M)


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
    """lame, pied évasé, six poches, plaque et bande de bord d'attaque, normales exactes. Chaque flanc est une nappe repérée par f (0 au bord d'attaque, pi au bord de fuite) et v (le long du profil du pied, puis la hauteur) ; le bas suit l'arête haute de la plaque."""
    K = Coque(); xa, xb, _ = lame_com(); n = 10; ph = np.linspace(0, PI, n + 1); z1, v0 = COM["z1"], PIED_COM["v"][0]; A2 = lambda f, v: np.broadcast_arrays(np.asarray(f, float), np.asarray(v, float))

    def place(f, v):                                                            # x et z se tiennent : la plaque plonge avec x, les bords de la lame reculent avec z
        zn, h, k = pied_com(v); z = zn; s = (1 - np.cos(f)) / 2
        for _ in range(25): x = xa(z) + (xb(z) - xa(z)) * s; z = zn + (nez_com(x) - z1) * k
        return x, z, h

    def P(f, v, c): f, v = A2(f, v); x, z, h = place(f, v); return np.stack([x, c * np.where(np.sin(f) < -1e-9, -1, 1) * flanc_com(x, z, h), z], -1)

    def N(f, v, c): f, v = A2(np.minimum(f, .955 * PI), v); e, g = 1e-3, np.where(v < v0 + .003, 0, 3e-3); q = -c * np.cross(P(f + e, v, c) - P(f - e, v, c), P(f, v + 3e-3, c) - P(f, v - g, c)); return q / np.linalg.norm(q, axis=-1, keepdims=True)
    ff = np.linspace(0, PI, 400); L0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P(ff, .8, 1), axis=0), axis=1))]; ech = lambda v: (xb(v) - xa(v)) / (xb(.8) - xa(.8)); f_x = lambda x, z: np.arccos(np.clip(1 - 2 * (x - xa(z)) / (xb(z) - xa(z)), -1, 1))

    def plan(f, v): f, v = A2(f, v); return np.stack([xa(v) + np.interp(f, ff, L0) * ech(v), v], -1)
    etire = lambda D: np.stack([D[:, 0], np.where(D[:, 1] < .4465, .4465 + (D[:, 1] - .4465) * 2.5, D[:, 1])], 1)      # le conge du pied est etire pour la triangulation
    Z = np.array([1.15, 1.45, 1.9, 2.65, 9.82]); VA, VF = np.array([.80, .57, .42, v0]), np.array([.72, .4465, v0]); BA, BF, NA, NF = K.pts(P(0, Z, 1)), K.pts(P(PI, Z, 1)), K.pts(P(0, VA, 1)), K.pts(P(PI, VF, 1)); haut = {}; pieds = {}
    for c in (1, -1):
        G = [[BA[r]] + K.pts(P(ph[1:-1], z, c)) + [BF[r]] for r, z in enumerate(Z)]; NG = [N(ph, z, c) for z in Z]; UG = [plan(ph, z) * (-c, 1) for z in Z]; haut[c] = G[-1]
        for r in range(len(Z) - 1):
            for j in range(n): q = [(r, j), (r, j + 1), (r + 1, j + 1), (r + 1, j)][::-c]; K.face([G[a][b] for a, b in q], [NG[a][b] for a, b in q], [UG[a][b] for a, b in q])
        # ---- bas de la nappe, du nez vers l'arriere, avec les trois poches : bord de la nappe et bord du sol de la plaque
        xj = place(ph[1:-1], np.full(n - 1, v0))[0]; bas, sol, fb, vb = [NA[-1]], [NA[-1]], [0.0], [v0]; po = []; vz = np.linspace(v0, .4465, 60); zz = pied_com(vz)[0]
        for xc, B in POCHES: B = np.array(B)[[0, 2, 5, 7, 9, 11]]; B = np.r_[B, (B * (-1, 1))[::-1][1:]] + (xc, 0); po.append(np.c_[B[:, 0], np.where(B[:, 1] < .4465, np.interp(B[:, 1], zz, vz), B[:, 1])])
        L = [(x, None) for x in xj if all(x < e[:, 0].min() - .12 or x > e[:, 0].max() + .12 for e in po)] + [(float(b[:, 0].mean()), k) for k, b in enumerate(po)]; L.sort(key=lambda q: q[0])
        for x, k in L:
            if k is None: f = float(f_x(x, nez_com(x))); i = K.pts(P([f], [v0], c)); bas += i; sol += i; fb.append(f); vb.append(v0); continue
            B = po[k]; m = len(B) - 1; fe = f_x(B[:, 0], pied_com(B[:, 1])[0]); X = P(fe, B[:, 1], c); io = K.pts(X); t = np.gradient(X[:, :2], axis=0); g = np.c_[-t[:, 1], t[:, 0], 0 * t[:, 0]] * c; g /= np.linalg.norm(g, axis=1, keepdims=True); b = [io[0]] + K.pts(np.c_[X[:, :2], np.full(m + 1, z1)][1:-1]) + [io[-1]]
            bas += io; fb += list(fe); vb += list(B[:, 1]); sol += b; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X[:, :2], axis=0), axis=1))]; u0 = np.array([12 + 2 * k, 3 * c])
            for i in range(m): q = [(io, i, X[i, 2]), (io, i + 1, X[i + 1, 2]), (b, i + 1, z1), (b, i, z1)][::c]; w = [a[j] for a, j, _ in q]; q = [r for j, r in enumerate(q) if w[j] not in w[:j]]; K.face([a[j] for a, j, _ in q], [g[j] for _, j, _ in q], [u0 + (-c * s[j], y) for _, j, y in q])
        pieds[c] = sol + [NF[-1]]; I_ = list(G[0]) + NF + bas[::-1] + NA[:-1][::-1]; f_ = np.r_[ph, [PI] * len(VF), fb[::-1], [0.0] * (len(VA) - 1)]; v_ = np.r_[np.full(n + 1, Z[0]), VF, vb[::-1], VA[:-1][::-1]]; bord = plan(f_, v_); Q = []
        for i, v in enumerate((.36, .4465, .62, .87)): a, b = float(xa(v)), float(plan(PI, v)[0]); Q += [(a + .11, v), (b - .09, v)] + [(x, v) for x in np.arange(a + .38 + .17 * (i % 2), b - .28, .36)]
        Q = np.array(Q, float); be = etire(bord); Q = Q[T.dedans(etire(Q), be)]; Q = Q[T.distance(etire(Q), be) > .09]; fq = np.interp((Q[:, 0] - xa(Q[:, 1])) / ech(Q[:, 1]), L0, ff); I_ += K.pts(P(fq, Q[:, 1], c)); D = np.r_[bord, Q]; K.dessus(etire(D) * (-c, 1), I_, N(np.r_[f_, fq], np.r_[v_, Q[:, 1]], c), [list(range(len(bord)))], D * (-c, 1))
    q = haut[1][::-1] + haut[-1][1:-1]; K.face(q, [K.UP] * (2 * n), [(20 + K.v[i][0], 12 + K.v[i][1]) for i in q])
    # ---- plaque : dessus, arete cassee, flanc ; l'arriere suit le bord de fuite
    C0 = contour_com(n=5); x = C0[:, 0]; w = np.clip((x - 2.9) / 2.013, 0, 1); w = w * w * (3 - 2 * w); recul = lambda z: np.c_[(z - .129) * .484 * w, 0 * x]; Ce = C0 + recul(z1); g = dehors(Ce); Ci = Ce - .025 * g; g3 = np.c_[g, 0 * x]

    def nd(x): p = (nez_com(x + .005) - nez_com(x - .005)) / .01; q = np.stack([-p, 0 * p, 1 + 0 * p], 1); return q / np.linalg.norm(q, axis=1, keepdims=True)
    dedans = pieds[1][::-1] + pieds[-1][1:-1]; ie = K.pts(np.c_[Ci, nez_com(Ci[:, 0])]); I_ = dedans + ie; D = np.array([K.v[i][:2] for i in I_]); a, b = len(dedans), len(I_); K.dessus(D + (20, 8), I_, nd(D[:, 0]), [list(range(a)), list(range(a, b))]); r1 = K.pts(np.c_[Ce, nez_com(x) - .025]); r2 = K.pts(np.c_[C0 + recul(-.06), np.full(len(C0), -.06)]); K.bande(ie, r1, nd(Ci[:, 0]), g3, (20, 5.6)); K.bande(r1, r2, g3, g3, (20, 5.2))
    vhf_bande(K); return K.objet(nom, M)


def vhf_tube(M):
    """tube horizontal : bout avant coupé droit, arête cassée (N961PG), cylindre de 14,22 mm [O], cône long, bouchon arrondi au bout."""
    r, b = .280, .130; x0 = COM["x_tube"]; K = Coque(); K.tourne([(0, 0), (r - .028, 0)], 14, (0, -4)); K.tourne([(r - .028, 0), (r, .028)], 14, (0, 0)); K.tourne([(r, .028), (r, 8.892 - x0), (b, 16.16 - x0)] + [(b * math.cos(t), 16.19 - x0 + b * math.sin(t)) for t in np.radians([35, 65])] + [(0, 16.19 - x0 + b)], 14, (0, 1), lisse=True)
    q = Coque(); q.avec(K, repere((x0, 0, COM["zt"]), (1, 0, 0), (0, 0, 1))); return q


def vhf_bande(K, e=.020):
    """bande de protection du bord d'attaque, en léger relief sur la lame et son pied : contour du dessin, .83 po de large, bas échancré, coin arrondi en haut ; ses bords plongent dans la lame."""
    xa = lame_com()[0]; R = []; zr, xr = [.412, .425, .457, .503, .563, .635, .718, .775, .821, .937], [.42, .492, .617, .738, .850, .950, 1.035, 1.094, 1.143, 1.295]; Z = (.412, .425, .470, .563, .718, .937, 1.4, 2.2, 5.0, 9.40, 9.56, 9.63, 9.652)
    for i, z in enumerate(Z):
        a = float(xa(z)); l = (np.interp(z, zr, xr) - a) if z < .937 else .829 - (.0 if z < 9.5 else .06 - math.sqrt(max(0, .0036 - max(0, z - 9.592) ** 2))); t = np.r_[1 - np.cos(np.linspace(0, PI / 2, 13)) * 1.0, 1.0]; x = a + np.r_[(l - .035) * t[:-1], l]; h = demi_com(x, z); h[0] = 0; u = -.004 if i in (0, len(Z) - 1) else e; H = np.stack([np.r_[a - 1.5 * u, x[1:]], h + np.r_[0, np.full(12, u), -.004], np.full(14, z)], 1); R.append(np.r_[H[::-1], (H * (1, -1, 1))[1:]])
    K.nappe(R, (48, 0), (False, False), [0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 12], [0, 1, 5, 9, 13, 17, 21, 25, 26], ferme=False)


# ------------------------------------------------------------------ balise de detresse : fouet Artex 110-338
ELT_AXE = (np.array([-7.35, 31.0, -277.97]), np.array([-10.21, 45.0, -290.52]))    # deux points de l'axe de la tige, ajustes sur six photos calees (reste .14 po au plus)


# semelle, cone et manchon tires de la photo du fabricant (camera calee a un sixieme de pixel) avec l'inclinaison de la tige mesuree sur avion ; echelle choisie d'apres la semelle et les trous de N90KJ
ELT = dict(x0=-.553, x1=3.665, w=1.156, h=.305, zg=3.93, r=.314)
VIS_ELT = [(.32, .77), (.32, -.77), (2.09, .77), (2.09, -.77)]
CONE_ELT = [(.290, -.280, .290, 3.630, .520), (.318, -.245, .318, 3.612, .497), (.350, -.200, .356, 3.585, .480), (.425, -.110, .705, 3.414, .463), (.855, .275, 1.255, 3.207, .450), (1.455, .749, 1.855, 3.080, .437), (2.105, 1.262, 2.405, 3.063, .396), (2.805, 1.815, 2.905, 3.112, .355)]      # bord avant (hauteur, x), bord arriere (hauteur, x), demi-largeur ; x compte depuis l'axe de la tige au ras de la peau


def forme_elt(s, m=.347): return np.where(s < m, (1 - np.clip(1 - s / m, 0, 1) ** 1.624) ** .439, np.maximum(1 - np.clip((s - m) / (1 - m), 0, 1) ** 1.987, 0) ** .70)


def contour_elt(r=.14, n=12):
    """semelle : grand arrondi devant, plus étroite derrière, bout arrière arrondi de rayon r."""
    e = ELT; l = e["x1"] - e["x0"]; x = l * corde(4000); y = e["w"] * forme_elt(x / l); a, b = l - .5, l
    for _ in range(40): c = (a + b) / 2; a, b = (c, b) if np.hypot(x - c, y).min() > r else (a, c)
    t, L = x[np.hypot(x - a, y).argmin()], a + r; f = lambda s: np.where(s * L > t, np.sqrt(np.maximum(r * r - (s * L - a) ** 2, 0)), np.interp(s * L, x, y)); return anneau((e["x0"], 0, 0), (e["x0"] + L, 0, 0), 1, f, s=tour(f, L, n, .3))[:, :2]


def elt(nom):
    """semelle épaisse à bord rond, cône à proue pointue et dos creux, manchon à lèvre ronde, tige effilée à embout. Rend l'objet et son repère (Z normale à la peau, X vers l'arrière, origine sur l'axe de la tige)."""
    A, B = ELT_AXE; t = (B - A) / np.linalg.norm(B - A); q = np.linspace(-1.5, 1.5, 61); P = A + q[:, None] * t; k = float(np.interp(0, P[:, 1] - S.toit(P[:, 0], P[:, 2])[:, 1], q)); O = A + k * t; X, N = sur_peau([O[0]], [O[2]]); M = repere(X[0], N[0], (0, 0, -1)); D = np.linalg.inv(M)[:3, :3] @ t; M = M @ rot("Z", math.degrees(math.atan2(D[1], D[0]))); iM = np.linalg.inv(M); D = iM[:3, :3] @ t; D = np.array([D[0] / D[2], 0, 1.0])      # tourne de 6 degres vers l'axe de l'avion : la tige mesuree reste dans le plan de symetrie de l'antenne
    K = Coque(); C = contour_elt(); g = dehors(C); n = len(C); h = ELT["h"]; pl = lambda c, z: np.c_[c, np.full(len(c), z)]; R = [pl(C - e * g, z) for e, z in ((.055, h), (.014, h - .020), (0, h - .056), (0, -.06))]; E, _ = K.empile(R, g, (0, 4), np.c_[g, np.zeros(n)]); K.face(E[0], [K.UP] * n, [(x, 9 + y) for x, y, _ in R[0]])
    u = D / np.linalg.norm(D); G = D * ELT["zg"]; e1 = np.array([u[2], 0, -u[0]]); e1 /= np.linalg.norm(e1); e2 = np.cross(u, e1); r = ELT["r"]; bt = lambda s, r: (*(G + s * u - r * e1)[[2, 0]], *(G + s * u + r * e1)[[2, 0]], r)      # anneau rond du manchon a la distance s de son bout
    Q = lisse1(np.arange(9), np.array(CONE_ELT + [bt(-.05, r)]), np.r_[0, 1, np.linspace(2, 8, 13)]); Q = np.r_[Q, [bt(-.018, r - .010), bt(-.002, r - .036), bt(.004, r - .075)]]; k = np.clip(1 - np.linspace(-.12, 1.0, len(Q)), 0, 1)      # k : proue pointue au pied, section ronde en haut
    K.nappe([anneau((q[1], 0, q[0]), (q[3], 0, q[2]), q[4], lambda s, k=k_: ovale(s) ** np.where(s < .5, 1 + .32 * k, 1 + .12 * k), s=corde(24)) for q, k_ in zip(Q, k)], (24, 6), (False, True), [0, 1, 3, 5, 8, 11, 14, 16, 17], 3)
    l = float(np.linalg.norm((iM @ np.r_[B, 1])[:3] - G)); w = np.arange(30) * PI / 15; K.nappe([G + s * u + r_ * (np.cos(w)[:, None] * e1 + np.sin(w)[:, None] * e2) for s, r_ in ((-.05, .2235), (.03, .2235), (l * .45, .1885), (l - .555, .154), (l - .545, .172), (l - .515, .200), (l - .46, .213), (l - .20, .217), (l - .10, .195), (l - .035, .135), (l - .004, .055))], (30, 6), (False, True), [0, 2, 3, 5, 7, 8, 9, 10], 3); return K.objet(nom, M), M


# ------------------------------------------------------------------ antenne de marker (75 MHz) : bande blanche a nervure, flanc bas droit
# L'antenne des 940 et 960 (liste du 940 : 6216-82-00) n'est pas la DM N27-3 des 850 a 930 : sa nervure est en fleche, le bout arriere surplombe. Forme et place calees ensemble sur quatre photos : F-HAHF, N961PG, N4MD (960) et D-FBNV (940), reste .2 a .5 px soit .02 a .05 po
MARK_Y = (-20.83, -21.385)                                                        # hauteur de l'axe devant et derriere
MARK_A = (-74.65, -90.01)
MARK = dict(l=15.36, w=.82, hs=.112, h=1.37, bout=((.30, .43), (.33, .42)), flanc=(.365, .125, .15, .075), av=(-.179, .55, .11, .03), ar=(-.114, -.15, .09, .03))      # bout : demi-largeur au bout et longueur du pan coupe, devant puis derriere ; nervure : demi-largeur (ou retrait du bout, en negatif) a z .32, depouille, arrondi du haut, conge du pied
VIS_MARK = [(x, s * .635) for x in (1.36, 7.654, 13.948) for s in (1, -1)]


def contour_marker(e=0.0, pas=30):
    """semelle à pans coupés arrondis, un peu plus effilée devant."""
    l, w, ((qa, fa), (qr, fr)) = MARK["l"], MARK["w"] - e, MARK["bout"]; k = .5 * e; return np.array(adouci([(e, -qa + k), (fa + k, -w), (l - fr - k, -w), (l - e, -qr + k), (l - e, qr - k), (l - fr - k, w), (fa + k, w), (e, qa - k)], [.16, .22, .20, .14, .14, .20, .22, .16], pas))


def nervure(n=6, na=3, nb=3):
    """anneaux et normales de la nervure, du dessus au pied des congés : flancs en dépouille, bouts ronds en plan."""
    h, hs, l = MARK["h"], MARK["hs"], MARK["l"]; t = np.linspace(-PI / 2, PI / 2, n); co, si = np.cos(t), np.sin(t); R, N = [], []

    def coupe(s0, k, ro, r):                                                    # (demi-largeur, hauteur, inclinaison de la normale)
        d = math.atan(k); c, s = math.cos(d), math.sin(d); p = s0 * c + .32 * s; zc, zp = h - ro, hs + r; a, b = np.linspace(PI / 2, d, na), np.linspace(d, PI / 2, nb); return np.r_[np.stack([(p - ro - zc * s) / c + ro * np.cos(a), zc + ro * np.sin(a), a], 1), np.stack([(p + r - zp * s) / c - r * np.cos(b), zp - r * np.sin(b), b], 1)]
    for (y, z, f), (xa, za, fa), (xr, zr, fr) in zip(coupe(*MARK["flanc"]), coupe(*MARK["av"]), coupe(*MARK["ar"])):
        g_ = max(.36, y); r, m = [], []                                         # g_ : longueur de l'arrondi du bout en plan
        for x, zt, ft, e in ((-xr, zr, fr, 1), (-xa, za, fa, -1)):
            X = x + g_ - g_ * co; fi = f + (ft - f) * co * co; g = np.stack([co / g_, si / y], 1) * e; g /= np.linalg.norm(g, axis=1, keepdims=True); r.append(np.stack([l - X if e > 0 else X, e * y * si, z + (zt - z) * co * co], 1)); m.append(np.c_[g * np.cos(fi)[:, None], np.sin(fi)])
        R.append(np.concatenate(r)); N.append(np.concatenate(m))
    return R, N


def marker(nom):
    """repère : X vers l'arrière, Z normale à la peau. Semelle mince à pans coupés, nervure debout en flèche."""
    P, N = sur_flanc(MARK_Y, MARK_A, -1); X = P[1] - P[0]; N = N.mean(0); M = repere(P[0], N - (N @ X) * X / (X @ X), X); K = Coque(); hs = MARK["hs"]; an, nn = nervure(); A, _ = K.empile(an, nn[0][:, :2] + 1e-9, (0, 4), nor=nn); K.face(A[0], [K.UP] * len(A[0]), [(x, 6 + y) for x, y, _ in an[0]])
    Ci, Ce = contour_marker(.016), contour_marker(); gc = dehors(Ce); nc = len(Ce); pl = lambda C, z: np.c_[C, np.full(len(C), z)]; IE = K.pts(pl(Ci, hs)); D = np.concatenate([an[-1][:, :2], Ci]); na = len(an[-1]); K.dessus(D, A[-1] + IE, np.tile(K.UP, (len(D), 1)), [list(range(na)), list(range(na, len(D)))])
    B = K.pts(pl(Ce, hs - .03)); Bb = K.pts(pl(Ce, -.08)); G = np.c_[gc, np.zeros(nc)]; K.bande(IE, B, np.tile(K.UP, (nc, 1)), G, (0, 9)); K.bande(B, Bb, G, G, (0, 8.7)); return K.objet(nom, M), M


# ------------------------------------------------------------------ troisieme VHF : fouet coude, sur l'axe du ventre
VIS_COM3 = [(1.45, .55), (1.45, -.55), (3.30, .57), (3.30, -.57)]


def contour_com3(n1=4, n2=6):
    return anneau((0, 0, 0), (4.47, 0, 0), .86, lambda s: goutte(s, .55, 1.8, .8, 2.0), s=corde_goutte(.55, n1, n2))[:, :2]


def com3(nom):
    """sections entre les deux bords relevés sur F-HAHF (deux photos) et N330KT, d'accord à .1 po, tournées jusqu'au manchon horizontal, puis tige de 4,5 mm. Rend le repère de la semelle et l'objet."""
    n0 = lambda a: float(sur_peau([0.0], [a], True)[0][0, 1]); f = lambda a, y: np.array([0.0, y, a]); y0 = n0(-103.3)
    # (bord d'attaque a, y), (bord de fuite a, y), demi-epaisseur, melange semelle -> lame
    L = [((-101.12, y0 - .06), (-105.20, y0 - .06), .42, 1), ((-101.14, y0 - .10), (-105.16, y0 - .10), .385, 1), ((-101.24, y0 - .16), (-105.02, y0 - .16), .335, .8), ((-101.42, y0 - .25), (-104.80, y0 - .25), .295, .5), ((-101.66, -26.62), (-104.71, -26.66), .27, .25), ((-102.12, -27.12), (-104.77, -27.12), .21, 0), ((-102.50, -27.62), (-104.90, -27.62), .185, 0), ((-103.29, -28.95), (-105.27, -28.95), .170, 0), ((-103.95, -30.1), (-105.59, -30.1), .160, 0), ((-104.90, -31.8), (-106.08, -31.75), .150, 0), ((-105.56, -32.93), (-106.40, -32.66), .148, 0), ((-105.82, -33.27), (-106.53, -32.98), .147, 0), ((-106.07, -33.49), (-106.65, -33.15), .146, 0), ((-106.34, -33.60), (-106.77, -33.25), .146, 0), ((-106.62, -33.64), (-106.90, -33.33), .146, 0), ((-107.0, -33.655), (-107.08, -33.355), .146, 0), ((-108.55, -33.70), (-108.55, -33.40), .146, 0), ((-108.62, -33.665), (-108.62, -33.44), .110, 0)]
    q = np.array([(*p, *q, w, m, min(1, max(0, (i - 8) / 3))) for i, (p, q, w, m) in enumerate(L)]); j = np.r_[0:4, np.linspace(3, 15, 25)[1:], 16, 17]; q = lisse1(np.arange(len(q)), q, j)
    R = [anneau(f(k[0], k[1]), f(k[2], k[3]), k[4], (lambda s, m=k[5], o=k[6]: m * goutte(s, .52, 1.8, .8, 2.0) + (1 - m) * ((1 - o) * profil(s, .32, .45, .06) + o * ovale(s))), (1, 0, 0), s=serre3(corde_goutte(.42, 4, 5))) for k in q]
    K = Coque(); K.nappe(R, (0, 0), (False, True), [0, 1, 2, 3, 5, 7, 10, 17, 19, 21, 23, 25, 27, 28, 29], 3); M = assise(0, -100.98, -105.45, True); K.avec(pastille(contour_com3(), .115, .03, pas=1), M, 20); w = -np.arange(8) * PI / 4; c = np.stack([np.cos(w), np.sin(w), 0 * w], 1)
    K.nappe([np.array([0, y, a]) + r * c for y, a, r in ((-33.55, -108.5, .09), (-33.60, -110.5, .09), (-33.70, -114.0, .089), (-33.80, -117.40, .088), (-33.80, -117.45, .06))], (30, 0), (False, True), [0, 1, 3, 4]); return M, K.objet(nom)


# ------------------------------------------------------------------ radioaltimetres Sensor Systems S67-2002 : plaque affleurante de 93 x 89 mm
VIS_RA = [(sx * 1.45, sy * 1.375) for sx in (1, -1) for sy in (1, -1)]


def radioalt(a, nom):
    """repère au centre, X vers l'arrière ; plaque à bord rond, vis à fleur."""
    M = assise(0, a + 1.825, a - 1.825, True) @ tra(1.825, 0, 0); return M, pastille(np.array(rect(3.65, 3.50, .24, pas=30)), .15, .11, pas=2).objet(nom, M)


# ------------------------------------------------------------------ ailette (strake) sous le flanc gauche : corniere en T collee, 188 x 46 mm
AIL = dict(a0=-108.68, a1=-115.80, y0=-22.64, y1=-22.89, w=1.81, v=(.93, .74))     # v : pied de la lame devant et derriere, compte depuis le bord haut [M] cinq photos


def ailette():
    """semelle collée sur la peau (lobe arrière) et lame de 2 mm perpendiculaire, blanches comme les antennes du ventre quelle que soit la livrée (N330KT, F-HAHF, OE-EMH, N960DH) [M]. Rend la semelle (objet), la lame (Piece), et le contour de la semelle avec sa carte."""
    q = AIL; k = PL.Carte(130.0); H = k.flanc([(q["a0"], q["y0"]), (q["a1"], q["y1"])], 1); e = H[1] - H[0]; l = float(np.linalg.norm(e)); e = e / l; n = np.array([e[1], -e[0]]); n = n if n[0] < 0 else -n      # n : vers le ventre
    C = adouci([(0, 0), (l + .26, 0), (l + .26, .66), (l, .92), (l, q["w"]), (0, q["w"])], [.31, .33, .30, .16, .31, .31], 30); C = np.array([H[0] + x * e + y * n for x, y in C])
    s = T.tole("EQ_AILETTE_SEMELLE", k, C, d0=-.03, d1=.07, maille=(1.1, 3.0), biseau=.022, fin=BL, dos=False, bord=(.9, 2.6)); PL.recale(s)
    P = np.array([H[0] + q["v"][0] * n, H[0] + (l - .10) * e + q["v"][1] * n]); X, N = k.point(P), k.normale(P).mean(0); L = X[1] - X[0]; lg = float(np.linalg.norm(L)); M = repere(X[0], np.cross(N - (N @ L) * L / lg ** 2, L), L); sg = float((M @ np.array([0, 1, 0, 0]))[:3] @ N); D = [(0, .0), (lg, .0), (lg - .04, 2.80), (.72, 2.20), (.42, 2.00)]
    D = adouci(D, [0, 0, .10, .22, .22], 30); p = bloc([(x, y * sg) for x, y in D], -.04, .04, .018, BL, bas=.018); g = []                      # petit conge de pliage de chaque cote de la lame
    for c in (1, -1): F_ = [(.015 * c, .055), (.015 * c, .20), (.036 * c, .20), (.055 * c, .125), (.13 * c, .074), (.13 * c, .055)]; g.append(extrusion([(y * 1.0, z) for z, y in F_], .03, lg - .03, fin=BL).T(M @ repere((0, 0, 0), (1, 0, 0), (0, sg, 0))))
    return s, p.T(M) + somme(g), k, C


# ------------------------------------------------------------------ prises statiques : disque d'aluminium a deux trous
def prise(c):
    """disque affleurant : face brossée à peine bombée, bord poli arrondi, deux trous percés de travers [P N14NX]."""
    k = PL.lisse(TR.carte_stat(c)); a, y = TR.STATIQUE[c]; co = 1 if c == "g" else -1; M = T.reperes(k, k.flanc([(a, y)], co))[0]; h = -co; t = [(.025, .26 * h), (-.045, -.28 * h)]; n, R, r, z = 64, .90, .60, .060
    K = Coque("alu_brosse"); L = [rond_de(q, .062, 10) for q in t] + [rond_de((0, 0), r, n)]; D = np.concatenate(L); I_ = K.pts(np.c_[D, np.full(len(D), z)]); K.dessus(D, I_, np.tile(K.UP, (len(D), 1)), [list(range(10)), list(range(10, 20)), list(range(20, 20 + n))])
    for i, q in enumerate(t): K.puits(I_[10 * i:10 * i + 10], q, .062, -.09, (4 + 2 * i, 0), fond="interieur_noir")
    K.tourne([(.812, .046), (.72, .055), (r, z)], n, (0, 8), lisse=True); K.fin = "alu_poli_ext"; K.tourne([(R, -.045), (R, .010)], n, (0, 4)); K.tourne([(R, .010), (.885, .026), (.858, .039), (.812, .046)], n, (0, 5), lisse=True); return K.objet("EQ_STATIQUE_" + c.upper(), M), M


# ------------------------------------------------------------------ trappe de la balise de detresse
def trappe_elt():
    """panneau affleurant, loquet en deux parties, fond sombre de la fente et du loquet ; aucun dos : personne ne le voit."""
    k = TR.carte_elt(); q = lambda L_, R, e=0.0: T.decale(T.direct(T.arrondi(k.flanc(L_, -1), R, .08)), e); ar = [(-307.95, 17.80), (-306.93, 17.745), (-306.93, 18.395), (-307.95, 18.45)]; av = [(-306.87, 17.74), (-306.03, 17.69), (-306.03, 18.345), (-306.87, 18.39)]      # deux moities de meme hauteur sur les 960 (N14NX, N961PG, F-HAHF) ; en marche d'escalier sur les 900 et 940
    tr = [(-307.997, 17.763), (-305.985, 17.652), (-305.985, 18.383), (-307.997, 18.497)]
    o = T.tole("EQ_TRAPPE_ELT", k, TR.contour_elt(-TR.JEU), [q(tr, .21)], d0=-.06, d1=0.0, maille=(2.6, 3.2), biseau=.010, fin_chant="joint_noir", dos=False, bord=(1.6, 1.8)); f = T.moulure(k, TR.contour_elt(), [(-.12, -.055), (.16, -.055)], "joint_noir", boucle=False, bord=(1.6, 1.8)); f.sens = True; L = []      # chants noirs : la fente est un trait fin et sombre sur F-HAHF
    L.append(T.tole("EQ_LOQUET_AR", k, q(ar, [.17, .04, .04, .17]), d0=-.055, d1=.006, maille=(1.2, 1.4), biseau=.014, fin="inox_poli", dos=False)); L.append(T.tole("EQ_LOQUET_AV", k, q(av, [.04, .17, .17, .04]), d0=-.055, d1=.010, maille=(1.2, 1.4), biseau=.018, fin="inox_poli", dos=False))
    b = T.tole("EQ_LOQUET_FOND", k, q([(-308.16, 17.62), (-305.83, 17.49), (-305.83, 18.54), (-308.16, 18.66)], .10), d0=-.10, d1=-.058, maille=(3.0, 3.0), biseau=.01, fin="interieur_noir", dos=False); return o, f, L, b


# ------------------------------------------------------------------ grille du condenseur : plaque embouti a dix ouies ouvertes vers le nez
HAUTS = [(-280.1, -3.3), (-281.05, -3.1), (-282.0, -2.9), (-283.0, -2.7), (-283.95, -2.5), (-285.5, -2.2), (-286.4, -2.0), (-287.4, -1.8), (-288.4, -1.6), (-289.35, -1.4)]      # haut et bas de chaque fente, du nez vers la queue [M]
BASF = [(-280.4, -8.85), (-281.3, -8.6), (-282.3, -8.45), (-283.3, -8.25), (-284.3, -8.05), (-285.8, -7.8), (-286.8, -7.6), (-287.75, -7.35), (-288.8, -7.2), (-289.8, -7.0)]
VIS_GRILLE = [(-289.98, -1.10), (-288.87, -1.1), (-287.6, -1.32), (-286.4, -1.55), (-285.2, -1.8), (-284.0, -2.05), (-282.8, -2.25), (-281.6, -2.5), (-280.4, -2.75), (-290.54, -2.3), (-290.59, -3.5), (-290.70, -4.7), (-290.78, -5.95), (-290.50, -7.16), (-279.6, -3.45), (-279.6, -4.75), (-279.65, -6.1), (-279.73, -7.4), (-280.0, -8.65),
              (-289.7, -7.5), (-288.6, -7.7), (-287.4, -7.97), (-286.1, -8.2), (-284.9, -8.45), (-283.7, -8.65), (-282.45, -8.85), (-281.2, -9.07)]      # lues sur N90KJ, sauf le milieu et le bas des deux petits cotes [E]
OUIE = dict(h=.285, fente=.14, lip=.257, plat=.44, pied=.92, b0=1.42, b1=1.07)      # l'arete monte en S aux deux bouts : courbe suivie au dixieme de pixel sur neuf ouies de N14NX (reste .5 pixel, soit .015 po), bas lu sur N90KJ


def doux(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)


def bord_grille(e=0.0, pas=.42):
    """contour de la plaque à ouïes : celui du trou de la peau, moins serré."""
    return T.decale(T.direct(T.arrondi(TR.carte_grille().flanc(TR.GRILLE, -1), TR.R_GRILLE, pas)), e)


def grille(ep=.05, d1=.055):
    """plaque et dix ouïes d'un seul tenant : domaine plat triangulé autour de dix fenêtres, petite grille régulière dans chaque fenêtre, tranche de la tôle le long des fentes et du bord. Pas de dos, sauf un voile noir sous chaque ouïe : on l'aperçoit en regardant par la fente."""
    k = PL.lisse(TR.carte_grille()); C = T.serre(T.propre(bord_grille()), 2.4, 2.4); Ci = T.decale(C, -.022); c0 = Ci.mean(0); Ci = c0 + (Ci - c0) * (1 + 8e-6 * ((Ci - c0) ** 2).sum(1, keepdims=True)); U0, U1 = k.flanc(HAUTS, -1), k.flanc(BASF, -1); q = OUIE; G = []; LV = []
    for g in (slice(0, 5), slice(5, 10)):
        A, B = U0[g], U1[g]; E = np.polyfit(np.arange(5), A, 1)[0] / 2 + np.polyfit(np.arange(5), B, 1)[0] / 2; v = (B - A).mean(0); o = (A - np.arange(5)[:, None] * E).mean(0); l = np.linalg.norm(v); ev = v / l; es = np.array([ev[1], -ev[0]]); es = es * np.sign(es @ E)      # chaque ouie est un rectangle, decale le long de la fente
        pas = np.array([0, .28, .60, 1]); lignes = np.r_[q["b0"] * pas, [(q["b0"] + l - q["b1"]) / 2], l - q["b1"] * pas[::-1]]; w = q["pied"] - q["plat"]; cols = q["plat"] + w * np.array([0, .36, .68, 1])
        H = lambda s, z, w=w, l=l: q["h"] * (sum(np.maximum(doux(u), 1e-5) ** -5 for u in ((q["pied"] - s) / w, z / q["b0"], (l - z) / q["b1"])) - 2) ** -.2      # dos, bout haut, bout bas : raccords adoucis
        lip = q["fente"] + (q["lip"] - q["fente"]) * H(np.full(len(lignes), q["lip"]), lignes) / q["h"]; r = q["fente"] / 2; an = np.linspace(PI, 0, 5)[1:-1]
        for i in range(5):                                                      # fenetre de l'ouie dans la plaque, puis ses noeuds (lignes, colonnes)
            pt = lambda s, z, oi=o + i * E, es=es, ev=ev: oi + np.asarray(s, float)[..., None] * es + np.asarray(z, float)[..., None] * ev
            cz = lambda c, l=l: .0012 * 4 * (c - q["fente"]) * (q["pied"] - c) / (q["pied"] - q["fente"]) ** 2; cs = lambda z, l=l: .0012 * 4 * z * (l - z) / l ** 2      # cotes cintres d'un millieme vers la plaque : pas de triangle plat entre points alignes
            G.append(np.array([pt(0.0, 0.0)] + [pt(r + r * math.cos(x), -r * math.sin(x)) for x in an] + [pt(c, -cz(c)) for c in np.r_[q["fente"], cols]] + [pt(cols[-1] + cs(z), z) for z in lignes[1:-1]] + [pt(c, l + cz(c)) for c in np.r_[q["fente"], cols][::-1]] + [pt(r + r * math.cos(x), l + r * math.sin(x)) for x in an[::-1]] + [pt(-cs(z), z) for z in np.linspace(l, 0, 4)[:-1]]))
            S_ = np.c_[lip, np.tile(cols, (len(lignes), 1))]; Z = np.tile(lignes[:, None], (1, S_.shape[1])); h = H(S_, Z); h[0] = h[-1] = 0; h[:, -1] = 0; e = 1e-3; dn = [(H(S_ + e, Z) - H(S_ - e, Z)) / (2 * e), (H(S_, Z + e) - H(S_, Z - e)) / (2 * e)]; LV.append((pt(S_, Z), h, dn, es, ev))
    V2, Tr, bo, _ = T.triangule(Ci - c0, [w_ - c0 for w_ in G], (3.0, 3.6)); V2 = V2 + c0; UV2 = np.zeros((len(V2) + 2000, 2)) + 1e6; UV2[:len(V2)] = V2; nu = len(V2); hh = [0.0] * len(V2); FA = [tuple(int(i) for i in f) for f in Tr]; ND = {}; VO = []      # ND : pente (u, a) au noeud, par face d'ouie
    for P, h, (hs, hz), es, ev in LV:
        det = es[0] * ev[1] - es[1] * ev[0]; I = np.empty(h.shape, int); n0, n1 = h.shape
        for i in range(n0):
            for j in range(n1):
                e_ = np.abs(UV2[:nu] - P[i, j]).max(1); x = int(np.argmin(e_))                 # couture par proximite : la triangulation rend des points en simple precision
                if e_[x] > .004: x = nu; UV2[nu] = P[i, j]; nu += 1; hh.append(float(h[i, j]))
                I[i, j] = x; gu = (hs[i, j] * ev[1] - hz[i, j] * es[1]) / det, (-hs[i, j] * ev[0] + hz[i, j] * es[0]) / det; ND[x] = gu
        VO.append((I, det))
        for i in range(n0 - 1):
            for j in range(n1 - 1):
                a, b, c, d_ = I[i, j], I[i, j + 1], I[i + 1, j + 1], I[i + 1, j]; m = [(a, b, c), (a, c, d_)] if i >= n0 // 2 else [(a, b, d_), (b, c, d_)]
                if det < 0: m = [x[::-1] for x in m]
                FA += [tuple(int(z) for z in x) for x in m]
    UV2 = UV2[:nu]; hh = np.array(hh); X0, N0 = k.point(UV2), k.normale(UV2); eu = k.point(UV2 + (.02, 0)) - X0; ea = k.point(UV2 + (0, .02)) - X0; eu /= np.linalg.norm(eu, axis=1, keepdims=True); ea /= np.linalg.norm(ea, axis=1, keepdims=True); NL = N0.copy()
    for i, (gu, ga) in ND.items(): NL[i] = N0[i] - gu * eu[i] - ga * ea[i]
    NL /= np.linalg.norm(NL, axis=1, keepdims=True); plat = len(Tr); n = nu; haut = X0 + (d1 + hh)[:, None] * N0; b0 = [int(i) for i in bo[0]]; K = Coque("alu_poli_ext"); K.pts(haut)
    for t_, f in enumerate(FA): K.face(f, [N0[i] if t_ < plat else NL[i] for i in f], [UV2[i] + (20, 300) for i in f])
    # ---- tranche : le long du bord, arete cassee puis flanc ; le long des fentes, epaisseur de la tole
    cote = {}
    for f in FA:
        for i in range(3): cote[(f[i], f[(i + 1) % 3])] = cote.get((f[i], f[(i + 1) % 3]), 0) + 1
    libre = [(a, b) for (a, b) in cote if (b, a) not in cote]; suiv = dict(libre)
    if len(suiv) != len(libre) or max(cote.values()) > 1: raise RuntimeError("grille : couture ratee (%d aretes libres, %d departs, %d aretes doublees)" % (len(libre), len(suiv), sum(v > 1 for v in cote.values())))
    ext = np.array(T.decale(UV2[b0], .022)); Xe, Ne = k.point(ext), k.normale(ext); ie = {b: i for i, b in enumerate(b0)}; e1, e2 = K.pts(Xe + (d1 - .022) * Ne), K.pts(Xe - .012 * Ne); W = np.array(haut) - ep * NL; bas = {}; vus = set(); dec = 60.0
    for d0 in list(suiv):
        if d0 in vus: continue
        L_ = [d0]; vus.add(d0)
        while suiv[L_[-1]] != d0: L_.append(suiv[L_[-1]]); vus.add(L_[-1])
        s = 0.0; ex = L_[0] in ie
        if not ex:
            for a in L_: bas[a] = K.pts([W[a]])[0]
        for a, b in zip(L_, L_[1:] + L_[:1]):
            lg = float(np.linalg.norm(haut[b] - haut[a])); B_ = [((a, b), (e1[ie[a]], e1[ie[b]])), ((e1[ie[a]], e1[ie[b]]), (e2[ie[a]], e2[ie[b]]))] if ex else [((a, b), (bas[a], bas[b]))]
            for r_, ((i, j), (i2, j2)) in enumerate(B_):
                no = np.cross(K.v[i] - K.v[j], K.v[i2] - K.v[i]); no = no / max(np.linalg.norm(no), 1e-9); K.face((j, i, i2, j2), [no] * 4, [(20 + s + lg, 300 + dec + .05 * r_), (20 + s, 300 + dec + .05 * r_), (20 + s, 300 + dec + .05 * r_ + .05), (20 + s + lg, 300 + dec + .05 * r_ + .05)])
            s += lg
        dec += .2
    # ---- voile noir sous les ouies, tourne vers la fente
    K.fin = "interieur_noir"
    for q_, (I, det) in enumerate(VO):
        g = I[np.ix_(range(9), [0, 2, 4])]; J = [K.pts(np.array(haut)[r] - .92 * ep * NL[r]) for r in g]
        for i in range(8):
            for j in range(2): f = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; f = f[::-1] if det < 0 else f; K.face([J[a][b] for a, b in f], [-NL[g[a, b]] for a, b in f], [UV2[g[a, b]] * (-1, 1) + (80 + 2 * q_, 300) for a, b in f])
    return K.objet("EQ_GRILLE"), k


def caisson_grille():
    """caisson noir derrière la grille : parois et fond, vus de l'intérieur."""
    k = TR.carte_grille(); p = T.moulure(k, bord_grille(-.36, .6), [(0, -1.60), (0, -.03)], "interieur_noir", boucle=False, bord=(2.5, 2.5)); p.sens = True; return p, T.tole("EQ_GRILLE_FOND", k, bord_grille(-.35, .6), d0=-1.64, d1=-1.60, maille=(5, 5), biseau=.01, fin="interieur_noir", dos=False, bord=(3, 3))


# ------------------------------------------------------------------ entree d'air de secours RAM AIR : trou rond ferme par une toile metallique, devant le pare-brise droit
def ram_air():
    """toile à mailles de 6,35 mm en fil noirci de 1,2 mm, tendue sous le bord du trou, et conduit noir. Pas des mailles compté sur un TBM 850 ;
    teinte sombre : le disque est noir ou gris foncé sur les 900, 940, 960 et 980, même vu à 10 degrés du plan de la tôle (un fil couleur de peau y paraîtrait clair). Fils droits à dessus rond : la vague du tissage (0,6 mm) ne se voit pas."""
    k = PL.lisse(TR.carte_ram()); M = T.reperes(k, k.dessus([(TR.RAM["x"], TR.RAM["a"])]))[0]; R = TR.RAM["R"]; pas, r, z0, Rm = .25, .0235, -.085, R + .035; w = np.radians([-84, -28, 28, 84]); s, c = np.sin(w), np.cos(w); K = Coque("acier_phosphate")
    for d in (0, 1):
        for i in range(-4, 5):
            l = math.sqrt(Rm * Rm - (i * pas) ** 2); e = lambda x, y, z: (x, y, z) if d == 0 else (-y, x, z); L = [K.pts([e(x, i * pas + r * a, z0 + (r if d == 0 else -r) + r * b) for a, b in zip(s, c)]) for x in (-l, l)]; n = [np.array(e(0, a, b)) for a, b in zip(s, c)]
            for j in range(3): K.face((L[0][j], L[1][j], L[1][j + 1], L[0][j + 1]), (n[j], n[j], n[j + 1], n[j + 1]), [(-l + 6 * d, i + .02 * j), (l + 6 * d, i + .02 * j), (l + 6 * d, i + .02 * j + .02), (-l + 6 * d, i + .02 * j + .02)])
    q = Coque("interieur_noir"); q.tourne([(0, -1.3), (R + .04, -1.3), (R + .04, -.02)], 28, (0, 0), dedans=True); return K.objet("EQ_RAM_AIR", M), q.objet("EQ_RAM_AIR_CONDUIT", M)


# ------------------------------------------------------------------ plaques rapportees
def rivet(r=.1165):
    """rivet aveugle de 3,2 mm : collerette bombée de 5,9 mm, trou de tige sombre [M] plaque de N14NX vue de près."""
    K = Coque("alu_brosse"); K.tourne([(r, 0), (r * .77, .030), (r * .40, .037)], 10, (0, 0), lisse=True); K.fin = "fond_vis"; K.tourne([(r * .40, .037), (0, .037)], 10, (0, 1)); return K


def lisible(y, a, cote):
    """repere d'une plaque ou d'une etiquette de flanc : X dans le sens de lecture, Y vers le haut, Z sortante."""
    P, N = sur_flanc([y], [a], cote); return repere(P[0], N[0], (0, 0, -cote))


def plaque(nom, theta0, a, y, l, h, cote, r=.10, fin="plaque_alu", ep=.040, bx=.20, by=.19):
    """plaque mince rectangulaire posée sur la peau du flanc, bords horizontaux ; rivets à bx et by des bords. Rend l'objet et les repères de ses quatre rivets."""
    k = PL.Carte(theta0); M = lisible(y, a, cote); q = lambda C: k.de_points(en_h(M, np.c_[C, np.zeros(len(C))])); p = T.tole(nom, k, T.direct(q(np.array(rect(l, h, r, pas=30)))), d0=-.022, d1=ep, maille=(1.8, 2.4), biseau=.012, fin=fin, dos=False, bord=(1.4, 2.2)); PL.recale(p)
    return p, list(T.reperes(k, q(np.array([(sx * (l / 2 - bx), sy * (h / 2 - by)) for sx in (1, -1) for sy in (1, -1)])), ep))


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
    L = []; HT, HV, NT, NV, UT, UV = [], [], [], [], [], []                       # bandes et pastilles : relief (H), joint noir (N), têtes de vis (U), pour le toit et les flancs (T), pour le ventre (V)

    def d(p, nom, lib, ref, ecl, **k): L.append(dict(dict(p=QE.droit(p) if hasattr(p, "data") and k.get("atlas", "Q") == "Q" else p, nom=nom, os_="FUSELAGE", libelle=lib, ref=ref, eclate=ecl, atlas="Q", densite=1.25, ouvert=1), **k))
    # ---- toit
    xp = transpondeur(); sx = semelle_xpdr()[::2]; H = (0, 12, 0); B = (0, -12, 0); M = assise(0, -148.42, -152.62); d(xp.objet("EQ_XPDR_TOIT", M), "EQ_XPDR_TOIT", "Antenne du transpondeur, sur le toit : lame blanche collée au mastic", "[M] quatre photos calées, [O] Comant CI 105", H); HT.append(pied(M, sx))
    for nom, x, h, lib in (("EQ_GPS_G", 1.77, .85, "Antenne GPS de gauche (GPS et météo par satellite)"), ("EQ_GPS_D", -1.77, .80, "Antenne GPS de droite")): M = assise(x, -159.65, -164.35) @ tra(2.35, 0, 0); d(gps(nom, M, h), nom, lib, "[M] [O] GA 36 et GA 37", H); HT.append(pied(M, contour_gps())); UT.append(tetes(M, VIS_GPS, .33, h - .40, 25))
    MJ = assise(0, -185.25, -190.88); M1 = MJ @ tra(0, 0, .07); otas = tas("EQ_TAS_TOIT", M1); d(otas, "EQ_TAS_TOIT", "Antenne de détection du trafic, sur le toit : deux lames parallèles", "[M] sept photos, [O] GA 58", H); NT.append(noir(MJ, contour_tas())); UT.append(tetes(M1, VIS_TAS, .30, .39, 31))
    M = assise(0, -211.53, -215.07) @ tra(1.77, 0, 0); d(iridium("EQ_IRIDIUM", M), "EQ_IRIDIUM", "Antenne du téléphone par satellite Iridium : pastille ronde", "[M] [O] CI 490-490", H); HT.append(pied(M, cercle(0, 0, 1.77, 26))); UT.append(tetes(M, VIS_IRI, .36, .35, 57))
    MC = assise(0, -224.6, -229.5); o2 = vhf("EQ_COM2_LAME", MC); d(o2, "EQ_COM2_LAME", "Antenne VHF n° 2, sur le toit : lame inclinée vers l'arrière, bande de bord d'attaque et pied à six vis", "[M] six photos, [O] Chelton 16-21", (0, 16, 0)); d(vhf_tube(MC).objet("EQ_COM2_TUBE", MC), "EQ_COM2_TUBE", "Antenne VHF n° 2 : tube horizontal en bout de lame", "[M] [O] Chelton 16-21", (0, 22, 0)); HT.append(pied(MC, contour_com(n=5))); UT.append(tetes(MC, VIS_COM, .33, COM["z1"], 41))
    oelt, ME = elt("EQ_ELT_ANTENNE"); d(oelt, "EQ_ELT_ANTENNE", "Antenne de la balise de détresse : fouet blanc sur pied conique, à droite du toit", "[M] six photos calées, [O] Artex 110-338", (-6, 14, 0)); NT.append(noir(ME, contour_elt())); UT.append(tetes(ME, VIS_ELT, .27, ELT["h"], 37))
    # ---- ventre ; les trois petites lames sont la même pièce posée ailleurs, et partagent leur place sur la planche
    for nom, x, a0, lib, j in (("EQ_XPDR_VENTRE_G", 11.6, -109.77, "Antenne de transpondeur sous le ventre, côté gauche", {}), ("EQ_XPDR_VENTRE_D", -11.6, -109.77, "Antenne de transpondeur sous le ventre, côté droit", dict(jumeau="EQ_XPDR_VENTRE_G")), ("EQ_DME", 0.0, -192.3, "Antenne du mesureur de distance (DME), sous le ventre", dict(jumeau="EQ_XPDR_VENTRE_G"))): M = assise(x, a0, a0 - 4.20, True); d(xp.objet(nom, M), nom, lib, "[M] sept photos, [O] Comant CI 105" if x else "[M] N90KJ, [O] Comant CI 105", B, **j); NV.append(noir(M, sx))
    M3, c3 = com3("EQ_COM3"); d(c3, "EQ_COM3", "Antenne VHF n° 3, sous le ventre : lame coudée et fouet vers l'arrière", "[M] F-HAHF (deux photos) et N330KT ; [E] vis", B); NV.append(noir(M3, contour_com3())); UV.append(tetes(M3, VIS_COM3, .23, .115, 23))
    MJ = assise(0, -213.75, -219.38, True); M2 = MJ @ tra(0, 0, .07); d(copie(otas, "EQ_TAS_VENTRE", M1, M2), "EQ_TAS_VENTRE", "Antenne de détection du trafic, sous le ventre", "[M] [O] GA 58", B); NV.append(noir(MJ, contour_tas())); UV.append(tetes(M2, VIS_TAS, .30, .39, 31))
    MD = assise(0, -233.5, -238.4, True); d(copie(o2, "EQ_COM1_LAME", MC, MD), "EQ_COM1_LAME", "Antenne VHF n° 1, sous le ventre : lame inclinée vers l'arrière, bande de bord d'attaque et pied à six vis", "[M] [O] Chelton 16-21", (0, -16, 0)); d(vhf_tube(MD).objet("EQ_COM1_TUBE", MD), "EQ_COM1_TUBE", "Antenne VHF n° 1 : tube horizontal en bout de lame", "[M] [O] Chelton 16-21", (0, -22, 0)); NV.append(noir(MD, contour_com(n=5))); UV.append(tetes(MD, VIS_COM, .33, COM["z1"], 41))
    o, MM = marker("EQ_MARKER"); d(o, "EQ_MARKER", "Antenne de radiobornes (marker) : bande blanche à nervure en flèche, bas du flanc droit", "[M] F-HAHF, N961PG, N4MD et D-FBNV, [O] liste du 940 : 6216-82-00", (-8, -8, 0)); NV.append(noir(MM, contour_marker())); UV.append(tetes(MM, VIS_MARK, .235, MARK["hs"], 43))
    for i, a in enumerate((-138.8, -162.6)): n = "EQ_RADIOALT_%d" % (i + 1); M, p = radioalt(a, n); d(p, n, "Antenne %s du radioaltimètre : plaque blanche affleurante sous le ventre" % ("avant", "arrière")[i], "[M] [O] S67-2002", B, **(dict(jumeau="EQ_RADIOALT_1") if i else {})); NV.append(noir(M, rect(3.65, 3.50, .24, pas=30))); UV.append(tetes(M, VIS_RA, .375, .15, 29))
    s, l, k, C = ailette(); d(s, "EQ_AILETTE_SEMELLE", "Ailette sous le flanc gauche : semelle collée sur la peau", "[M] [O] MT-Propeller SB 28", (8, -8, 0)); d(l, "EQ_AILETTE_LAME", "Ailette : lame de 2 mm qui redresse l'écoulement de l'hélice à cinq pales", "[M] [O] MT-Propeller SB 28", (12, -12, 0)); HV.append(autour(k, C, "mastic_peint", .05, 1.0))
    # ---- flancs
    for c, n, x in (("g", "gauche", 8), ("d", "droite", -8)): p, m_ = prise(c); HT.append(pied(m_, rond_de((0, 0), .90, 48), "joint_tole", .03, .6)); d(p, "EQ_STATIQUE_" + c.upper(), "Prise de pression statique %s : disque d'aluminium à deux trous" % n, "[M] N90KJ, N961PG, N14NX", (x, 0, 0))
    o_, f, Lq, b = trappe_elt(); d(o_, "EQ_TRAPPE_ELT", "Trappe de la balise de détresse, à droite : panneau affleurant", "[M] N90KJ", (-12, 0, 0), densite=1.0); d(f, "EQ_TRAPPE_FEUILLURE", "Fond sombre de la fente de la trappe", "[E]", (-4, 0, 0), densite=.7, niv=3)
    d(Lq[0], "EQ_LOQUET_AR", "Loquet affleurant de la trappe : palette", "[M] N90KJ", (-15, 0, 0)); d(Lq[1], "EQ_LOQUET_AV", "Loquet affleurant de la trappe : bouton", "[M] N90KJ", (-15, 0, 0)); d(b, "EQ_LOQUET_FOND", "Fond du loquet", "[E]", (-8, 0, 0), densite=.6, niv=2)
    o_, k = grille(); q = k.flanc(VIS_GRILLE, -1); d(o_, "EQ_GRILLE", "Grille du condenseur de climatisation : plaque polie à dix ouïes", "[M] N90KJ, N961PG", (-10, -3, 0)); d(semis(k.point(q, .055), k.normale(q), .24, 33), "EQ_GRILLE_VIS", "Vis de la grille du condenseur", "[M] ; [E] côtés", (-13, -4, 0), niv=2, atlas="H"); HT.append(autour(k, bord_grille(), "mastic_peint", .05, 1.0))
    p, b = caisson_grille(); d(p, "EQ_GRILLE_CAISSON", "Caisson derrière la grille du condenseur", "[E]", (-4, -1, 0), densite=.4, niv=3); d(b, "EQ_GRILLE_FOND", "Fond du caisson de la grille", "[E]", (-2, -1, 0), densite=.4, niv=3)
    o_, m1 = plaque("EQ_PLAQUE_CONSTRUCTEUR", 80, *PLAQUE_G, 3.54, 2.48, 1, r=.03, bx=.118, by=.118); d(o_, "EQ_PLAQUE_CONSTRUCTEUR", "Plaque du constructeur, à gauche sous le plan horizontal", "[M] N14NX (vue de près), F-HAHF, OE-EMH", (8, 0, 0)); o_, m2 = plaque("EQ_PLAQUE_IMMAT", -80, -351.6, 16.1, 4.1, 1.95, -1, fin="inox_poli"); d(o_, "EQ_PLAQUE_IMMAT", "Plaque d'inox gravée de l'immatriculation, laissée vierge", "[M] N90KJ, N961PG", (-8, 0, 0))
    K = Coque()
    for m in m1 + m2: K.avec(rivet(), m)
    d(K.objet("EQ_PLAQUES_RIVETS"), "EQ_PLAQUES_RIVETS", "Rivets aveugles des deux plaques", "[P]", (0, 0, -6), niv=1); k = PL.Carte(130.0); o_ = T.tole("EQ_PLAQUE_ECHELLE", k, T.direct(T.arrondi(k.flanc([(-118.58, -18.08), (-122.70, -18.18), (-122.70, -19.36), (-118.58, -19.26)], 1), .26, .14)), d0=-.022, d1=.050, maille=(1.2, 2.2), biseau=.030, fin="alu_poli_ext", dos=False, bord=(1.2, 2.0)); PL.recale(o_); d(o_, "EQ_PLAQUE_ECHELLE", "Plaque d'appui de l'échelle, en métal poli, bas du flanc gauche", "[M] F-HAHF et N330KT", (8, -6, 0))
    # ---- nez
    p, c = ram_air(); d(p, "EQ_RAM_AIR", "Entrée d'air de secours RAM AIR : toile métallique devant le pare-brise droit", "[M] place, diamètre et teinte sombre sur un 960 et un 980 vus de l'avant ; mailles comptées sur un 850 ; [E] fil", (0, 8, 0)); d(c, "EQ_RAM_AIR_CONDUIT", "Conduit de l'entrée d'air de secours", "[E]", (0, 3, 0), densite=.5, niv=3)
    # ---- bandes et pastilles
    for q, nom, l, lib, ecl in ((HT, "EQ_JOINTS_TOIT", "H", "Mastic peint au pied des antennes du toit et autour de la grille du condenseur : la couleur est celle de la peau", (0, 5, 0)), (HV, "EQ_JOINTS_VENTRE", "H", "Mastic peint autour de la semelle de l'ailette", (0, -5, 0)), (NT, "EQ_JOINTS_TOIT_NOIRS", "N", "Joints sombres sous le détecteur de trafic du toit et la balise", (0, 5, 0)), (NV, "EQ_JOINTS_VENTRE_NOIRS", "N", "Joints sombres au pied des antennes du ventre", (0, -5, 0)), (UT, "EQ_VIS_TOIT", "H", "Vis à empreinte cruciforme des antennes du toit", (0, 20, 0)), (UV, "EQ_VIS_VENTRE", "H", "Vis à empreinte cruciforme des antennes du ventre", (0, -20, 0))): d(QE.decal(*q), nom, lib, "[P] N90KJ" if l == "N" else "[O] [P]", ecl, niv=2, atlas=l)
    return L


DECORS = _etiquettes()

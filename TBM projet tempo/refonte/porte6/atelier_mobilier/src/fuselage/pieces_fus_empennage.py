# -*- coding: utf-8 -*-
"""Empennage du TBM 960 : dérive et arête dorsale, direction, plan horizontal, profondeurs, tabs, cône de queue, quilles ventrales, antennes NAV, feu.

Repère H (x gauche, y haut, a vers le nez, pouces). Les lois de surface et les axes sont dans mouv_fus_empennage.py ; les pièces sont tressées en nappes (grilles de points) qui partagent
exactement leurs bords : chaque coque est fermée, chaque nappe porte ses UV en pouces. La moitié droite est le miroir de la gauche."""
import math
import numpy as np
import cotes_fuselage as F
import surface_fuselage as S
import tolerie as T
from mouv_fus_empennage import *
from geo import *
from formes import repere
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

EXT, NOIR, FOND = "fuselage_ext", "interieur_noir", "fuselage_ext"; MIR = np.array([-1.0, 1, 1]); OBL = math.sqrt(1 + .6764 ** 2)      # OBL : allongement des sections horizontales de la direction (axe penché)
cs, sn = (lambda d: np.cos(np.radians(d))), (lambda d: np.sin(np.radians(d)))


# ================================================================== nappes
def _profil_net():
    """demi-épaisseur du profil de la dérive, débarrassée d'une ondulation : la loi mesurée gonfle le flanc à partir de 35 % de la corde, et sa pente y remonte de près d'un degré avant de redescendre, ce qui tord un reflet long sur une peinture noire. La pente est lissée de 10 à 61 % de la corde ; la forme bouge de .04 po au plus."""
    s = np.linspace(0, SC, 2441); h = s[1] - s[0]; z = E63D(s); p = np.gradient(z, s); q = p.copy()
    for i, t in enumerate(s):
        w = .05 * min(1, max(0, (t - .10) / .15)) * min(1, max(0, (SC - t) / .12))
        if w > h: k = np.exp(-.5 * ((s - t) / w) ** 2); q[i] = (k * p).sum() / k.sum()
    d = np.r_[0, np.cumsum((q[1:] + q[:-1] - p[1:] - p[:-1]) / 2) * h]; return s, d - d[-1] * np.clip((s - .10) / (SC - .10), 0, 1)


_PN = _profil_net()


def _E63N(s):
    s = np.asarray(s, float); return E63D(s) + np.interp(s, *_PN, right=0.0)


def x_derive(y, a):
    """demi-épaisseur de la dérive et de la direction, comme mouv_fus_empennage.x_derive, sur le profil sans ondulation."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); l = ba_derive(y); c = l - bf_derive(y); s = np.clip((l - a) / c, 0, 1); return np.hypot(KX * c * _E63N(s), BF_DIR(y, a) * s)


def _cambre_nette():
    """ligne moyenne du plan horizontal sans le coude de son profil à 80 % de la corde : il faisait onduler d'un demi-degré le dessus des profondeurs. Écart : .02 po au plus."""
    s = np.linspace(0, 1, 2001); h = s[1]; z = M64(s); p = np.gradient(z, s); q = p.copy()
    for i, t in enumerate(s):
        w = .07 * min(1, max(0, (t - .52) / .15)) * min(1, max(0, (1 - t) / .10))
        if w > h: k = np.exp(-.5 * ((s - t) / w) ** 2); q[i] = (k * p).sum() / k.sum()
    d = np.r_[0, np.cumsum((q[1:] + q[:-1] - p[1:] - p[:-1]) / 2) * h]; return s, d - d[-1] * np.clip((s - .52) / .48, 0, 1)


_MN = _cambre_nette()


_y_plan0 = y_plan


def y_plan(x, a, cote, tab=False):
    """hauteur de la face du dessus (cote = 1) ou du dessous (-1) du plan horizontal, comme mouv_fus_empennage.y_plan, sur la ligne moyenne sans coude."""
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); l = ba_plan(x); c = l - bf_plan(x); return _y_plan0(x, a, cote, tab) - CAMBRE(x) * c * np.interp(np.clip((l - a) / c, 0, 1), *_MN)


def milieu_plan(x, a): return .5 * (y_plan(x, a, 1) + y_plan(x, a, -1))


_DEC = [0]


# ================================================================== normales exactes
_NOR = []


def note(P, N):
    """retient la normale exacte de la surface aux points P : elle remplacera celle des facettes (voir champ)."""
    P = np.asarray(P, float); N = np.broadcast_to(np.asarray(N, float), P.shape).reshape(-1, 3); k = np.isfinite(N).all(1) & (np.linalg.norm(N, axis=1) > 1e-9); _NOR.append((P.reshape(-1, 3)[k], N[k] / np.linalg.norm(N[k], axis=1)[:, None])); return P


def nor_x2(P, X, e=2e-3):
    """normale de la surface x = ±X(y, a) aux points P : gradient de x² - X², régulier au bord d'attaque comme sur une arête arrondie ; les pas rentrent dans la matière."""
    P = np.asarray(P, float); x, y, a = P[..., 0], P[..., 1], P[..., 2]; f = lambda y, a: X(y, a) ** 2; f0 = f(y, a); g = np.stack([2 * x, (f(y - e, a) - f0) / e, (f(y, a - e) - f0) / e], -1); return g / np.maximum(np.linalg.norm(g, axis=-1), 1e-12)[..., None]


def nor_y2(P, M=None, D=None, e=2e-3):
    """la même pour une voilure : gradient de (y - M)² - D², M milieu et D demi-épaisseur."""
    M, D = M or milieu_plan, D or demi_plan; P = np.asarray(P, float); x, y, a = P[..., 0], P[..., 1], P[..., 2]; f = lambda x, a: (y - M(x, a)) ** 2 - D(x, a) ** 2; f0 = f(x, a); g = np.stack([(f0 - f(x - e, a)) / e, 2 * (y - M(x, a)), (f0 - f(x, a - e)) / e], -1); return g / np.maximum(np.linalg.norm(g, axis=-1), 1e-12)[..., None]


def nor_s(S, u, v, hu, hv, vers):
    """normale d'une surface donnée par ses paramètres, S(u, v), tournée du côté de vers (points -> directions)."""
    n = np.cross(S(u + hu, v) - S(u - hu, v), S(u, v + hv) - S(u, v - hv)); l = np.linalg.norm(n, axis=-1)[..., None]; n = np.where(l > 1e-12, n / np.maximum(l, 1e-12), np.nan); return np.where((n * vers).sum(-1)[..., None] < 0, -n, n)


def champ(p, nom, reg, angle=35.0, ecart=16.0, tol=2e-3):
    """objet Blender aux normales exactes : en chaque coin, une face de peau prend celle de sa surface ; les autres gardent la moyenne pondérée. Les reflets passent ainsi d'une facette et d'une pièce à l'autre sans cassure. Une coque ouverte que la remise à l'endroit automatique a tournée vers l'intérieur est retournée."""
    import atlas as AT, bmesh
    from mathutils.kdtree import KDTree
    o = objet(p, nom, angle=angle); bm = bmesh.new(); bm.from_mesh(o.data); seuls = [v for v in bm.verts if not v.link_faces]
    if seuls: bmesh.ops.delete(bm, geom=seuls, context="VERTS"); bm.to_mesh(o.data)
    bm.free()
    if not reg: AT.normales_ponderees(o); return o
    me = o.data; P, R = (np.concatenate([r[i] for r in reg]) for i in (0, 1)); t = KDTree(len(P)); nv, nl, nf = len(me.vertices), len(me.loops), len(me.polygons); X, vi, tot = np.empty(3 * nv), np.empty(nl, np.int32), np.empty(nf, np.int32); h = lambda q: np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1)
    for i, q in enumerate(P): t.insert(q, i)
    t.balance(); me.vertices.foreach_get("co", X); X = h(X.reshape(-1, 3)) / IN; pres = [[r[1] for r in t.find_range(q, tol)] for q in X]; m = math.cos(math.radians(ecart)); me.loops.foreach_get("vertex_index", vi); me.polygons.foreach_get("loop_total", tot); f = np.repeat(np.arange(nf), tot)
    N = np.empty(3 * nf); me.polygons.foreach_get("normal", N); N = h(N.reshape(-1, 3)); w = np.zeros(nf)      # voix de chaque face : + si elle est tournée comme la surface
    for l in range(nl):
        k = pres[vi[l]]
        if k: d = R[k] @ N[f[l]]; w[f[l]] += d[int(np.argmax(np.abs(d)))]
    g = np.arange(nv)                                                              # îlots de faces cousues
    def tete(i):
        while g[i] != i: g[i] = g[g[i]]; i = g[i]
        return i
    s = np.r_[0, np.cumsum(tot)][:-1]
    for i, n in zip(s, tot):
        for k in vi[i + 1:i + n]: g[tete(k)] = tete(vi[i])
    c = np.array([tete(vi[i]) for i in s]); tort = [i for i in range(nf) if w[c == c[i]].sum() < -1e-6] if np.any(np.bincount(c, w, nv) < -1e-6) else []
    if tort: bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in tort]); bm.to_mesh(me); bm.free(); print("retourne", nom, len(tort))
    AT.normales_ponderees(o); me = o.data; C, N = np.empty(3 * nl), np.empty(3 * nf); me.corner_normals.foreach_get("vector", C); me.loops.foreach_get("vertex_index", vi); me.polygons.foreach_get("normal", N); C, N, n = h(C.reshape(-1, 3)), h(N.reshape(-1, 3)), 0
    aire = np.empty(nf); me.polygons.foreach_get("area", aire); pris = np.zeros(nl, bool); autour = {}
    for l in range(nl):
        k = pres[vi[l]]; autour.setdefault(int(vi[l]), []).append(l)
        if k: d = R[k] @ N[f[l]]; j = int(np.argmax(d)); C[l], pris[l] = (R[k[j]], True) if d[j] > m else (C[l], False)
    for L in autour.values():                                                      # une face un peu trop tournée suit sa voisine presque plane : sinon leur arête commune ferait un pli dans le reflet
        reste = [l for l in L if not pris[l]]; bons = [l for l in L if pris[l]]
        while reste and bons:
            s_, l, b = max((float(N[f[l]] @ N[f[b]]), l, b) for l in reste for b in bons)
            if s_ < .966 or C[b] @ N[f[l]] < .82: break
            C[l] = C[b]; pris[l] = True; reste.remove(l); bons.append(l)
    n = int(pris.sum())
    for L in autour.values():                                                      # deux morceaux de surface presque tangents (arc du nez et flanc) : une seule normale, le reflet passe sans arête
        c = [l for l in L if pris[l]]; cl = []
        for l in c:
            for q in cl:
                if any(C[l] @ C[b] > .9999 for b in q[:1]): q.append(l); break
            else: cl.append([l])
        if len(cl) < 2: continue
        i = 0
        while i < len(cl):
            j = next((j for j in range(i + 1, len(cl)) if C[cl[i][0]] @ C[cl[j][0]] > .9744 and max(float(N[f[u]] @ N[f[v]]) for u in cl[i] for v in cl[j]) > .966), None)
            if j is None: i += 1; continue
            v = sum(aire[f[l]] * C[l] for l in cl[i] + cl[j]); v = v / np.linalg.norm(v); cl[i] += cl.pop(j)
            for l in cl[i]: C[l] = v
    if nom == "QUEUE_DERIVE":                                                      # aiguille de .04 po au coin du joint du saumon : normales des tôles qui la bordent, sinon un fil gris
        Y = [(1.323, 95.6, -365.3), (1.541, 94.876, -366.31), (1.785, 93.7, -367.889)]; X = np.empty(3 * nv); me.vertices.foreach_get("co", X); X = h(X.reshape(-1, 3)) / IN; k = 0
        for i, n_ in zip(np.r_[0, np.cumsum(tot)][:-1], tot):
            q = np.abs(X[vi[i:i + n_]]) * [1, 1, -1]
            if n_ == 3 and all(np.linalg.norm(q - y, axis=1).min() < .02 for y in Y):
                k += 1
                for l in range(i, i + 3): e = [u for u in autour[int(vi[l])] if abs(N[f[u]][0]) > .9 and N[f[u]][0] * X[vi[l]][0] > 0]; C[l] = C[max(e, key=lambda u: aire[f[u]])]
        assert k == 2, "aiguilles du joint du saumon : %d au lieu de 2" % k
    me.normals_split_custom_set(np.stack([C[:, 0], -C[:, 2], C[:, 1]], 1).tolist()); me.update(); o["normales"] = "champ"; o["coins_exacts"] = round(n / nl, 3); return o


def tri(p):
    """coupe chaque quadrangle par la diagonale qui laisse les deux triangles les moins effilés, la même à gauche et à droite : les vis et les bandes posées ensuite s'appuient sur les triangles mêmes que le jeu montrera."""
    V = np.asarray(p.v, float); F, U, M = [], [], []

    def forme(q): e = [q[1] - q[0], q[2] - q[1], q[0] - q[2]]; return np.linalg.norm(np.cross(e[0], e[1])) / max(max(float(x @ x) for x in e), 1e-12)
    for f, u, m in zip(p.f, p.uv, p.m):
        if len(f) == 4:
            q = V[list(f)]; a, b = min(forme(q[[0, 1, 2]]), forme(q[[0, 2, 3]])), min(forme(q[[0, 1, 3]]), forme(q[[1, 2, 3]])); c = [tuple(np.round(x[1:], 4)) for x in q]; k = 0 if a > 1.01 * b else 1 if b > 1.01 * a else 0 if min(c[0], c[2]) <= min(c[1], c[3]) else 1
            ref = np.cross(q[2] - q[0], q[3] - q[1]); pli = [sum(max(0.0, -float(np.cross(q[t[1]] - q[t[0]], q[t[2]] - q[t[0]]) @ ref)) for t in z) for z in (((0, 1, 2), (0, 2, 3)), ((0, 1, 3), (1, 2, 3)))]
            if abs(pli[0] - pli[1]) > 1e-3 * float(ref @ ref): k = int(pli[1] < pli[0])                             # quadrangle à coin rentrant : l'autre coupe replierait un triangle par-dessus son voisin
            plan = [abs(x[0]) < 1e-5 for x in q]; k = 1 if plan[0] and plan[2] else 0 if plan[1] and plan[3] else k      # jamais une coupe dans le plan de symétrie : l'autre flanc y aurait la même arête
            for t in ((0, 1, 2), (0, 2, 3)) if k == 0 else ((0, 1, 3), (1, 2, 3)): F.append(tuple(f[i] for i in t)); U.append([u[i] for i in t]); M.append(m)
        elif 4 < len(f) <= 14:                                                       # polygone à plus de quatre coins : la coupe qui ne replie rien, puis la moins effilée (sinon Blender choisit)
            q = V[list(f)]; n = len(f); ref = sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, n - 1)); R = float(ref @ ref); X = [abs(x[0]) < 1e-5 for x in q]; C = {(i, i + 1): (0.0, None) for i in range(n - 1)}

            def cout(i, j, l):
                t = np.cross(q[j] - q[i], q[l] - q[i]); return 1e4 * max(0.0, -float(t @ ref)) / max(R, 1e-12) + 1 / max(forme(q[[i, j, l]]), 1e-4) * 1e-2 + sum(1e3 for x, y in ((i, j), (j, l), (i, l)) if (y - x) % n not in (1, n - 1) and X[x] and X[y])
            for d in range(2, n):
                for i in range(n - d): C[i, i + d] = min((C[i, j][0] + C[j, i + d][0] + cout(i, j, i + d), j) for j in range(i + 1, i + d))
            pile = [(0, n - 1)]
            while pile:
                i, l = pile.pop(); j = C[i, l][1]
                if j is not None: F.append((f[i], f[j], f[l])); U.append([u[i], u[j], u[l]]); M.append(m); pile += [(i, j), (j, l)]
        else: F.append(tuple(f)); U.append(list(u)); M.append(m)
    p.f, p.uv, p.m = F, U, M; return p


def droit(o, amin=2.0, gain=.97):
    """tourne chaque grand îlot de planche dans sa plus petite boîte : les tôles en flèche se rangent alors bord à bord au lieu de laisser des coins vides. Même calcul des deux côtés de l'avion : les pièces partagées restent superposées."""
    import atlas as AT
    me = o.data; C = AT.coins(me); uv = C["uv"].copy(); g = AT.ilots(C); lc = g[C["fl"]]; A = np.bincount(g, C["au"]); od = np.argsort(lc, kind="stable"); bo = np.searchsorted(lc[od], np.arange(g.max() + 2)); boite = lambda q, t: np.prod(np.ptp(q @ np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]), axis=0))
    for i in np.nonzero(A > amin)[0]:
        l = od[bo[i]:bo[i + 1]]; q = uv[l]; m = np.floor(q.min(0)); q = q - q.mean(0); q0 = np.unique(np.round(q, 4), axis=0); T_ = np.radians(np.arange(0, 90, .5)); s = [boite(q0, t) for t in T_]; t = T_[int(np.argmin(s))]
        for h in (.1, .02): u = t + np.radians(h * np.arange(-5, 6)); t = float(u[int(np.argmin([boite(q0, x) for x in u]))])
        if boite(q0, t) > gain * boite(q0, 0): continue
        q = q @ np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]); uv[l] = q - q.min(0) + m + .25
    AT.ecrit_uv(me, uv); return o


def serre(S, ang=5.5, pas=1.5, t0=0.0, t1=1.0, q=2.0, n=None, k=1600):
    """valeurs de t, de t0 à t1, telles que d'une à la suivante la ligne S(t) tourne d'au plus ang degrés et avance d'au plus pas pouces ; q > 1 affine l'échantillon près de t0 (bord d'attaque)."""
    t = t0 + (t1 - t0) * np.linspace(0, 1, k + 1) ** q; d = np.diff(np.asarray(S(t), float), axis=0); l = np.linalg.norm(d, axis=1); u = d / np.maximum(l, 1e-12)[:, None]; w = np.degrees(np.arccos(np.clip((u[1:] * u[:-1]).sum(1), -1, 1))); C = np.r_[0, np.cumsum(np.hypot(.5 * (np.r_[w[0], w] + np.r_[w, w[-1]]) / ang, l / pas))]; n = n or max(1, int(np.ceil(C[-1] - 1e-6))); return np.interp(np.linspace(0, C[-1], n + 1), C, t)


def flancs(P, X=None, fin=None, **k):
    """nappe d'une surface x = X(y, a) et son miroir droit, normales exactes."""
    N = nor_x2(P, X or x_derive); note(P, N); note(np.asarray(P) * MIR, N * MIR); return paire(P, fin or EXT, **k)


def dec():
    """décalage d'UV propre à chaque nappe."""
    _DEC[0] += 1; return np.array([400.0 * (_DEC[0] % 200), 400.0 * (_DEC[0] // 200)])


def arc(P, axe=1):
    d = np.linalg.norm(np.diff(P, axis=axe), axis=-1); z = np.zeros_like(np.take(d, [0], axis=axe)); return np.concatenate([z, np.cumsum(d, axis=axe)], axis=axe)


def nappe(P, fin, UV=None, ref=0, U0=None, V=None):
    """grille (n, m, 3) -> Piece. UV par défaut : longueur d'arc le long de chaque rang, comptée depuis la colonne ref (d'abscisse U0), et V par rang."""
    P = np.asarray(P, float); n, m = P.shape[:2]
    if UV is None:
        L = arc(P, 1); u = L - L[:, ref:ref + 1] + (0 if U0 is None else np.asarray(U0, float).reshape(-1, 1)); v = arc(P[:, ref:ref + 1], 0)[:, :1] if V is None else np.asarray(V, float).reshape(n, -1); UV = np.stack(np.broadcast_arrays(u, v), -1)
    UV = UV + dec(); X = P.reshape(-1, 3); W = UV.reshape(-1, 2); Fa, U = [], []
    for i in range(n - 1):
        for j in range(m - 1):
            q = (i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1); r = [q[k] for k in range(4) if np.abs(X[q[k]] - X[q[k - 1]]).max() > 2e-5]
            if len(r) < 3 or (len(r) == 4 and np.linalg.norm(np.cross(X[r[2]] - X[r[0]], X[r[3]] - X[r[1]])) < 1e-9) or (len(r) == 3 and np.linalg.norm(np.cross(X[r[1]] - X[r[0]], X[r[2]] - X[r[0]])) < 1e-9): continue
            Fa.append(tuple(r)); U.append([W[k] for k in r])
    return Piece().ajoute(X, Fa, U, fin)


def paire(P, fin, **k):
    """nappe et son miroir droit, UV distinctes (la décoration n'est pas symétrique)."""
    return nappe(P, fin, **k) + nappe(np.asarray(P) * MIR, fin, **k)


def echelle(A, B, fin):
    """bande entre deux lignes de même nombre de points."""
    return nappe(np.stack([np.asarray(A, float), np.asarray(B, float)]), fin)


def tresse(P, UV, R, fin, avant=None, bande=None):
    """grille de points (n, m, 3) dont chaque colonne j ne garde que ses rangs R[j] : deux colonnes de pas différents sont reliées par des triangles, sans sommet orphelin.
    avant : (points, UV) d'une ligne d'un autre pas, cousue au premier rang ; bande : (rang, rang suivant, finition) d'un trait dans la surface."""
    n, m = P.shape[:2]; X = P.reshape(-1, 3); D = dec(); W = (UV + D).reshape(-1, 2); Fa = []
    for j in range(m - 1):
        A, B = [i * m + j for i in R[j]], [i * m + j + 1 for i in R[j + 1]]; i = k = 0
        while i < len(A) - 1 or k < len(B) - 1:
            a, b = i < len(A) - 1, k < len(B) - 1
            if a and b and A[i] + 1 == B[k] and A[i + 1] + 1 == B[k + 1]: f = (A[i], A[i + 1], B[k + 1], B[k]); i += 1; k += 1
            elif a and (not b or np.linalg.norm(X[A[i + 1]] - X[B[k]]) < np.linalg.norm(X[A[i]] - X[B[k + 1]])): f = (A[i], A[i + 1], B[k]); i += 1
            else: f = (A[i], B[k + 1], B[k]); k += 1
            if np.linalg.norm(np.cross(X[f[1]] - X[f[0]], X[f[2]] - X[f[0]])) > 1e-9 or len(f) == 4: Fa.append(f)
    Mt = [bande[2] if bande and all(v // m in bande[:2] for v in f) else fin for f in Fa]
    if avant is not None:
        A, B = [len(X) + i for i in range(len(avant[0]))], [int(R[j][0]) * m + j for j in range(m)]; X, W = np.vstack([X, avant[0]]), np.vstack([W, avant[1] + D]); i = k = 0
        while i < len(A) - 1 or k < len(B) - 1:
            if k == len(B) - 1 or (i < len(A) - 1 and np.linalg.norm(X[A[i + 1]] - X[B[k]]) < np.linalg.norm(X[A[i]] - X[B[k + 1]])): Fa.append((A[i], B[k], A[i + 1])); i += 1
            else: Fa.append((A[i], B[k], B[k + 1])); k += 1
        Mt += [fin] * (len(Fa) - len(Mt))
    u = np.unique(np.concatenate([np.array(f) for f in Fa])); r = {int(v): i for i, v in enumerate(u)}; return Piece().ajoute(X[u], [tuple(r[int(v)] for v in f) for f in Fa], [[W[v] for v in f] for f in Fa], Mt)


def bouche(P, fin):
    """remplit un contour fermé presque plan (sommets existants seulement)."""
    P = np.asarray(P, float); g = np.linalg.norm(P - np.roll(P, 1, 0), axis=1) > 2e-5; P = P[g]; c = P - P.mean(0); _, _, v = np.linalg.svd(c, full_matrices=False); q = c @ v[:2].T; t = tessellate_polygon([[Vector((float(a), float(b), 0)) for a, b in q]]); d = dec(); Fa = []
    for f in t:
        a, b, e = (q[i] for i in f)
        if abs((b[0] - a[0]) * (e[1] - a[1]) - (b[1] - a[1]) * (e[0] - a[0])) > 1e-9: Fa.append(tuple(f))
    return Piece().ajoute(P, Fa, [[q[i] + d for i in f] for f in Fa], fin)


def lie(*t): return np.concatenate([np.atleast_1d(np.asarray(x, float)) for x in t])


# ================================================================== dérive
A_JD = lambda y: -302.1 - .9453 * (np.asarray(y, float) - 30.5)                    # joint de l'arête dorsale [M]
BOUDIN_AR = lambda y: -314.2 - .9659 * (np.asarray(y, float) - 43.3)               # bord arrière du boudin de dérive [M]
BOUT_BAS = np.array([(43.3, -314.2), (45.25, .5 * (-314.2 + float(ba_derive(47.2)))), (47.2, float(ba_derive(47.2)))])      # bout inférieur du boudin (y, a), droit [M N14NX]
JEU_NEZ = .17                                                                      # jeu entre le nez de la direction et le creux de la dérive
A_SAUMON = lambda y: -369.25 - .5854 * (np.asarray(y, float) - 95.5)               # face arrière du saumon [M]
Y_TOIT3 = S.pchip(*np.array([(a, y) for a, y in zip(np.linspace(-372, -238, 45), S.toit(np.full(45, 3.0), np.linspace(-372, -238, 45))[:, 1])]).T)      # toit à |x| = 3
_SOM = S.pchip(*np.array([(-400.25, 103.65), (-392, 103.86), (-384, 103.95), (-375.5, 103.88), (-374.05, 103.72), (-372, 103.65), (-370.6, 103.45), (-369.7, 103.2), (-368.8, 102.8), (-368.35, 102.45)]).T)      # sommet (a, y) [M]
Y_SOMMET = lambda a: np.where(np.asarray(a, float) > -368.35, 102.45 - (np.asarray(a, float) + 368.35) / 1.0626, _SOM(a))


# ================================================================== rangs du dessus arrondi, pose des bandes sur les vraies faces, cône, emplanture, feu
def Y_HAUT(a): a = np.asarray(a, float); return np.where(a > -368.3333, 53.2 - (a + 316) / 1.0626, Y_SOMMET(a) + .0163 * np.clip((a + 370) / 1.6667, 0, 1))      # sommet, raccordé sans marche au bord d'attaque droit


def r_haut(a): a = np.asarray(a, float); return x_derive(Y_HAUT(a), a)      # rayon du dessus : la demi-épaisseur au sommet ; nulle au bord d'attaque, dont le nez est déjà rond


def x_haut(y, a):
    """demi-épaisseur avec le dessus arrondi en demi-cercle (saumon et haut de la direction) : le flanc y entre sans pli."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); t, R = Y_HAUT(a), r_haut(a); k = np.clip((y - (t - R)) / np.maximum(R, 1e-6), 0, 1); return x_derive(np.minimum(y, t), a) * np.where(R < 1e-3, 1, np.sqrt(np.maximum(1 - k * k, 0)))


def y_rond(a, s, r0=.42):
    """hauteur du rang s de la corne de direction : de 0 à 1, à plat, du dessous au départ exact de l'arrondi ; de 1 à 2, sur l'arrondi, à angles égaux."""
    a = np.asarray(a, float); b, t = Y_CORNE(a), Y_SOMMET(a); R = np.maximum(r_haut(a), r0); return np.where(np.asarray(s) <= 1, b + (t - R - b) * s, t - R * (1 - sn(90 * (np.clip(s, 1, 2) - 1))))


def nez_dir(y):
    """rayon du nez de la direction autour de son axe, et angle (deg) dont le flanc fuit vers l'arrière."""
    a = axe_dir(y); e = .05; p = (x_derive(y, a + e) - x_derive(y, a - e)) / (2 * e); w = np.arctan(p / 1.0); return x_derive(y, a) * np.cos(w), np.degrees(w)


def rangs_derive():
    """rangs (y au départ, y à la lèvre arrière) du pied au-dessous du saumon."""
    return [(30.5, 28.2), (32.4, 29.3), (34.5, 30.4), (37.0, 33.6), (40.0, 37.2), (43.3, 41.0), (45.6, 43.6), (47.2, 45.8), (49.4, 48.2), (55.5, 55.2), (61.7, 61.6), (68.0, 68.0), (74.5, 74.5), (81.0, 81.0), (87.4, 87.4), (93.7, 93.7)]


def depart(y):
    """bord avant de la dérive : joint dorsal, bout du boudin, puis bord d'attaque. Rend a."""
    return np.where(y <= 43.3, A_JD(y), np.where(y < 47.2, np.interp(y, BOUT_BAS[:, 0], BOUT_BAS[:, 1]), ba_derive(y)))


Y_JS = lambda a: np.interp(-np.asarray(a, float), [365.3, 366.25, 368.62], [95.6, 94.88, 94.71])      # joint du saumon, en ligne brisée [M N14NX]


RECOUVRE = .45                                                                     # la tôle s'arrête sous le boudin, à cette distance de son bord arrière ; dessous, le nez est caché


HAUT_S = lie(0, .36, .70, 1, 1 + np.linspace(0, 1, 15)[1:])                         # rangs du saumon et de la corne : trois à plat, puis le dessus, en demi-cercle, de 6,4° en 6,4° (voir y_rond)


def derive():
    """partie fixe : peau gauche et droite, du bord arrière du boudin à la lèvre, creux gris (la peau, dans l'ombre) autour du nez de la direction, étagère sous la corne."""
    L = []; H = []; a0, a1 = float(BOUDIN_AR(70)), float(fente(70)); kf = serre(lambda t: np.stack([x_derive(70.0, a0 + (a1 - a0) * t), 0 * t, a0 + (a1 - a0) * t], 1), 3.4, 4.6, q=1.0); m = len(kf)
    for y0, y1 in rangs_derive():
        s = np.array([y0, float(depart(y0))]); r = np.array([y1, float(fente(y1))]); d = r - s; k0 = 0.0
        if y0 > 43.3:                                                               # rencontre du rang avec le bord arrière du boudin
            g = lambda k: (s[1] + k * d[1]) - BOUDIN_AR(s[0] + k * d[0]); k1 = .6
            for _ in range(50):
                c = (k0 + k1) / 2; (k0, k1) = (c, k1) if g(c) > 0 else (k0, c)
        k = np.r_[max(0, k0 - RECOUVRE / abs(d[1])), k0 + (1 - k0) * kf]; q = s + k[:, None] * d; L.append(np.c_[x_derive(q[:, 0], q[:, 1]), q]); H.append(y1)
    b = L[0].copy(); b[:, 2] += .6 - 1.5 * (b[:, 2] - b[0, 2]) / (b[-1, 2] - b[0, 2]); b[:, 1] = Y_TOIT3(b[:, 2]) - .55; b[:, 0] = x_derive(b[:, 1], b[:, 2]); L.insert(0, b); H.insert(0, b[-1, 1])      # rang noyé sous la peau
    a = np.r_[-362.15, -363.45, -364.55, -365.3, -366.31, -368.62, np.linspace(-369.0, -384.9, m - 5)]; y = np.where(a > -368.7, Y_JS(a), 95.08 - (-369.0 - a) * .030); L.append(np.c_[x_derive(y, a), y, a]); H.append(y[-1])
    P = np.array(L); q = flancs(P, ref=m, U0=-P[:, m, 2], V=P[:, :, 1])
    # lèvres et creux : anneau de treize points par rang, de la lèvre gauche à la lèvre droite
    A = []; fi = np.linspace(46, -46, 9)
    for p in P:                                                                     # sous 28 : le fond du creux, plat, juste au-dessus de la peau du toit
        x, y, a = p[-1]; h = max(y, 28.0); rn, _ = nez_dir(h); c = float(axe_dir(h)); A.append([(x, y, a), (x - .06, y, a + .01)] + [((rn + JEU_NEZ) * sn(f), h, c + OBL * (rn + JEU_NEZ) * cs(f)) for f in fi] + [(-(x - .06), y, a + .01), (-x, y, a)])      # la levre suit son rang : relevee avec le fond, elle vrillait la peau du pied
    A = np.array(A); q = q + nappe(A[:, :2], EXT) + nappe(A[:, 1:-1], FOND, ref=5, V=A[:, 0, 1]) + nappe(A[:, -2:], EXT) + echelle(P[:, 0], P[:, 0] * MIR, NOIR)      # derrière l'arête dorsale et sous le boudin : une cloison
    q = q + echelle(P[0], P[0] * MIR, NOIR) + bouche(A[0], FOND)                    # dessous, noyé
    t = P[-1]; return q + echelle(t[:-1], t[:-1] * MIR, EXT) + bouche(np.vstack([t[-2:-1], A[-1], t[-2:-1] * MIR]), EXT)


def saumon():
    """saumon de dérive, devant la corne : dessus arrondi, face arrière grise en retrait. Une couronne suit le contour (bord d'attaque puis sommet) à travers l'arrondi ; une grille remplit le flanc jusqu'au joint et à la face arrière."""
    y0, y1 = 95.64, float(Y_JS(-368.8)) + .04; a0, a1 = float(ba_derive(y0)), float(A_SAUMON(y1)); w = 1.45
    a = -368.3333 - 5.7167 * serre(lambda t: np.stack([Y_HAUT(-368.3333 - 5.7167 * t), -368.3333 - 5.7167 * t], 1), 6.4, 1.5, q=1.0); y = np.linspace(y0, 102.45, 4); C = np.vstack([np.stack([y, ba_derive(y)], 1), np.stack([Y_HAUT(a), a], 1)[1:]]); n = len(C); e = 1e-3
    T = np.where(np.arange(n)[:, None] < 4, [[1, -1.0626]], np.stack([Y_HAUT(C[:, 1] - e) - Y_HAUT(C[:, 1] + e), np.full(n, -2 * e)], 1)); T /= np.linalg.norm(T, axis=1)[:, None]; T[3] = unit(T[2] + T[4]); D = np.stack([T[:, 1], -T[:, 0]], 1); D[0] = 0, -1; D[-1] = unit(np.array([y1, a1]) - C[-1])      # tangente, direction rentrante
    def x_(i, v): q = C[i] + np.asarray(v)[..., None] * D[i]; return x_haut(q[..., 0], q[..., 1])
    v = np.array([serre(lambda t: np.stack([x_(i, w * t), w * t], 1), 6.4, 9.0, q=2.6, n=13) for i in range(n)]) * w; X = np.stack([np.r_[0, x_(i, v[i, 1:])] for i in range(n)]); q = C[:, None] + v[..., None] * D[:, None]; B = np.stack([X, q[..., 0], q[..., 1]], -1)
    # flanc : grille entre la couronne, le joint du bas et la face arrière
    ab = np.array([a0 - w, -363.9, -365.3, -366.31, -367.5, a1]); m = n - len(ab); I = B[:, -1, 1:]; bas = np.stack([Y_JS(ab) + .04, ab], 1); bas[0] = I[0]; r = np.linspace(0, 1, m + 1)[:, None]; g, h, c = I[:m + 1], I[m:], bas; dr = c[-1] + (h[-1] - c[-1]) * r
    l = lambda p: np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; l1, l2, l3 = (l(p) / l(p)[-1] for p in (c, h, g)); s = np.linspace(0, 1, m + 1)[:, None]; t = ((1 - s) * l1 + s * l2)[..., None]; s = (l3[:, None] * (1 - t[..., 0]) + r * t[..., 0])[..., None]
    F = (1 - s) * c[None] + s * h[None] + (1 - t) * g[:, None] + t * dr[:, None] - ((1 - s) * (1 - t) * c[0] + (1 - s) * t * c[-1] + s * (1 - t) * h[0] + s * t * h[-1]); F = np.stack([x_haut(F[..., 0], F[..., 1]), F[..., 0], F[..., 1]], -1); F[:, 0], F[-1] = B[:m + 1, -1], B[m:, -1]
    for q in (B, F): N = nor_x2(q, x_haut); note(q, N); note(q * MIR, N * MIR)
    L = np.linalg.norm(np.diff(B, axis=1), axis=2); L = np.c_[np.cumsum(L[:, ::-1], 1)[:, ::-1], np.zeros(n)]; UB = B[:, -1:, 1:] - L[..., None] * D[:, None]; UB, UF = (np.stack([-u[..., 1], u[..., 0]], -1) for u in (UB, F[..., 1:])); q = Piece()
    for c in (np.ones(3), MIR): q = q + nappe(B * c, EXT, UV=UB); _DEC[0] -= 1; q = q + nappe(F * c, EXT, UV=UF)      # une seule plage de peinture par flanc
    e, b = np.vstack([F[:, -1], B[-1, ::-1][1:]]), np.vstack([B[0], F[0, 1:]]); g = np.vstack([e, [[-e[-2, 0], e[-2, 1], e[-2, 2]]]]); g = np.vstack([g[:1] - (g[1:2] - g[:1]), g]); g = (g[2:] - g[:-2])[:, :2]; g /= np.linalg.norm(g, axis=1)[:, None]; i = e.copy(); i[:, 0] -= .07 * g[:, 1]; i[:, 1] += .07 * g[:, 0]; i[-1, 0] = 0; i[0, 1] = y1 + .07; i[:, 2] = A_SAUMON(i[:, 1]); f = i.copy(); f[:, 2] += .22
    q = q + paire(np.stack([e, i]), EXT) + paire(np.stack([i, f]), FOND) + echelle(f, f * MIR, FOND)
    q = q + nappe(np.stack([np.stack([e[0], i[0]]), np.stack([e[0], i[0]]) * MIR]), EXT) + nappe(np.stack([np.stack([i[0], f[0]]), np.stack([i[0], f[0]]) * MIR]), FOND)
    return q + echelle(b, b * MIR, NOIR)


# ------------------------------------------------------------------ arête dorsale
_BA_DOR = S.pchip(*np.array([(47.2, float(ba_derive(47.2))), (45.0, -307.0), (43.3, -304.0), (41.7, -300.0), (40.4, -296.0), (39.3, -292.0), (37.8, -284.0), (36.75, -276.0), (36.0, -268.0), (35.55, -262.0), (35.1, -256.4), (34.45, -249.0), (33.75, -243.8), (33.33, -242.4)])[:, ::-1].T)      # bord supérieur (a -> y) [M]
_PIED_DOR = S.pchip([-302.1, -299, -286.5, -274, -261, -255, -248, -243.8, -242.4], [3.0, 2.9, 2.6, 2.3, 1.95, 1.7, 1.15, .45, 0.0])      # demi-largeur au toit [M]
_R_DOR = S.pchip([-310, -300, -285, -270, -242], [.83, .62, .42, .32, .25])        # rayon du bord supérieur [E]


def arete_dorsale():
    """arête dorsale, du toit au bord d'attaque de la dérive : flancs tendus, bord supérieur arrondi."""
    ap = lie(-242.4, -242.9, -243.8, -245.6, -248, -251, -254.5, -258.5, -263, -268, -273, -278, -282.5, -286.5, -290.2, -293.6, -296.6, -299.2, -301.4, -303.3, -305.0, -306.5, -308.1, float(ba_derive(47.2))); k = lie(np.arange(17), np.arange(17, 22), 22, 22.35, 22.65, 22.85, 23); ap = S.pchip(np.arange(24.0), ap)(k); n = len(ap); yp = _BA_DOR(ap); pe = -(_BA_DOR(ap + .3) - _BA_DOR(ap - .3)) / .6      # montée vers l'arrière
    j = 17; aq = np.where(np.arange(n) <= j, ap - pe * (yp - Y_TOIT3(ap)) * .95, 0.0); aq[:j + 1] = ap[0] + (aq[:j + 1] - ap[0]) * (-302.1 - ap[0]) / (aq[j] - ap[0]); xq = np.where(np.arange(n) <= j, _PIED_DOR(aq), 0.0); yq = np.zeros(n); yq[:j + 1] = S.toit(xq[:j + 1], aq[:j + 1])[:, 1]; yq[j] = 30.5
    yq[j:] = S.pchip(np.arange(7.0), np.array([30.5, 33.8, 37.2, 40.4, 43.3, 45.6, 47.2]))(k[j:] - 17); aq[j + 1:] = depart(yq[j + 1:]); xq[j:] = x_derive(yq[j:], aq[j:]); xq[-1] = 0
    Q0, Q1 = np.stack([yp, ap], 1), np.stack([yq, aq], 1); d = Q1 - Q0; l = np.linalg.norm(d, axis=1); tg = np.stack([pe, -np.ones(n)], 1); tg /= np.linalg.norm(tg, axis=1)[:, None]; si = np.abs(d[:, 0] * tg[:, 1] - d[:, 1] * tg[:, 0]) / np.maximum(l, 1e-9); A = np.minimum(2 * _R_DOR(ap) * si * l, 1.72 * xq ** 2); larg = lambda t: np.sqrt(np.maximum(A[:, None] * t + (xq ** 2 - A)[:, None] * t ** 2, 0))
    i = 13; t = serre(lambda t: np.stack([larg(t[None])[i], si[i] * l[i] * t], 1), 6.5, 2.4, q=2.2); X = larg(t[None]); X[:, 0] = 0; X[0] = 0; X[-1] = 0; P = np.concatenate([X[..., None], Q0[:, None] + d[:, None] * t[None, :, None]], -1)
    G = lambda p, a: np.gradient(p, k, axis=0) if a == 0 else np.stack([.5 * A[:, None] + (xq ** 2 - A)[:, None] * t, np.maximum(X, 1e-9) * d[:, :1], np.maximum(X, 1e-9) * d[:, 1:]], -1); N = np.cross(G(P, 0), G(P, 1)); N = np.where(N[..., :1] + N[..., 1:2] < 0, -N, N); N[0] = N[-1] = np.nan; N[:, 0] = np.stack([np.zeros(n), np.ones(n), pe], 1) / np.hypot(1, pe)[:, None]; N[0] = np.nan; note(P, N); note(P * MIR, N * MIR)
    r = len(t) - 1; b = P[:, -1].copy(); m = np.arange(n) < j; b[m, 1] -= .5; b[m, 0] += np.where(xq[m] > .3, .06, 0); b[j] = (3.03, 29.85, -301.45); b[j + 1:] = P[j + 1:, -1]; P = np.concatenate([P, b[:, None]], 1)      # jupe noyée sous la peau
    q = paire(P, EXT, ref=r, U0=-P[:, r, 2], V=P[:, :, 1]); r = P[j:, -1]; return q + echelle(r, r * MIR, NOIR) + echelle(P[:j + 1, -1], P[:j + 1, -1] * MIR, NOIR)


# ================================================================== direction
Y_CORNE = lambda a: 95.47 + (np.maximum(np.asarray(a, float), -385) + 369.65) * .0326      # dessous de la corne [M]
A_CORNE = lambda y: A_SAUMON(y) - .42                                               # bord avant de la corne : fente de .42 [M]
Y_BAS_DIR = lambda a: 28.75 + (np.asarray(a, float) + 343.3) * np.where(np.asarray(a, float) > -343.3, .578, .0517)      # bas : biseau puis bord inférieur [M]
RANGS_DIR = [(0, 0), (.3, 35.5), (.6, 37.6), (.85, 40.2), (1, 43.4), (1, 47.0), (1, 50.0), (1, 52.16, -357.35, 99, .6764), (1, 52.91, -357.85, 99, .6764), (1, 55.80), (1, 66), (1, 87.30, -393.55, 2.4), (1, 87.36, -393.55, 2.4), (1, 91.6), (1, 92.80, -385.2, 99, .6764)]      # (poids, hauteur) des rangs sous la corne ; un troisième nombre : rang en biais devant ce a, bord d'une encoche de charnière (à mi-hauteur, et sous la corne), d'équerre avec l'axe : .90 in de large [M N14NX] ; à 87,3 : la marche du bord de fuite, plus épais sur la coiffe du haut, au joint [M N2PD]
K_ENC, K_TAB = 7, 9                                                                # rangs du bas de l'encoche du milieu et du haut du tab
FI = np.linspace(90, -90, 29)                                                       # nez de la corne
FD = (lambda f: np.r_[f, 0, -f[::-1]])(np.r_[90, 83.5, 77, np.linspace(76.5, 0, 13)[:-1]])      # FD : nez de la direction, où la tôle du flanc recouvre celle du nez (marche de .035 à 77°) [M N14NX] ; 6,4° d'une facette à l'autre


def rang_dir(w, Y, a1=None, m=99.0, p=.6): return (lambda a: Y_BAS_DIR(a) * (1 - w) + w * Y) if a1 is None else (lambda a: Y + p * np.clip(np.asarray(a, float) - a1, 0, m))


def fixe(fa, fy, n=14):
    """a = fa(y) avec y = fy(a), par itérations."""
    y = fy(np.asarray(-365.0));
    for _ in range(n): a = fa(y); y = fy(a)
    return a, y


def anneau_dir(fy, FI=FD):
    """nez rond de la direction dans le rang fy(a) : points de gauche à droite."""
    P = []
    for f in FI:
        a = float(axe_dir(60)); y = float(fy(a))
        for _ in range(16):
            r, w = nez_dir(y); r = r - (.035 if abs(f) < 76.8 and FI is FD else 0); g = f + (w if f > 0 else -w) * abs(f) / 90; a = float(axe_dir(y) + OBL * r * cs(g)); y = float(fy(a))
        P.append((float(r * sn(g)), y, a))
    return np.array(P)


x_lisse = lambda y, a: np.hypot(KX * (lambda c, l: c * _E63N(np.clip((l - a) / c, 0, 1)))(ba_derive(y) - bf_derive(y), ba_derive(y)), .09 * np.clip((ba_derive(y) - a) / (ba_derive(y) - bf_derive(y)), 0, 1))      # flanc de la direction sans la marche de son bord de fuite : pour les normales


def nor_nez_dir(P, FI=FD):
    """normales du nez rond de la direction, autour de son axe penché."""
    P = np.asarray(P, float); y = P[..., 1]; g = np.sign(FI) * np.radians(np.abs(FI) + np.abs(FI) / 90 * nez_dir(y)[1]); S_ = lambda y, g: (lambda r: np.stack([r * np.sin(g), y, axe_dir(y) + OBL * r * np.cos(g)], -1))(nez_dir(y)[0]); return nor_s(S_, y, g, .1, .01, np.stack([np.sin(g), 0 * g, np.cos(g)], -1))


def direction():
    """gouverne de direction : nez rond, flancs, corne devant l'axe, logement du tab, dessous creux."""
    fr = [rang_dir(*r) for r in RANGS_DIR] + [Y_CORNE]; N = [anneau_dir(f) for f in fr[:-1]] + [anneau_dir(fr[-1], FI)]; nr = len(fr); fond = lambda y: float(np.interp(y, [55, 92.9], [.08, .19])); k2 = np.array([.25, .5, .73, .89, 1]); mi, mf = len(FD) // 2, len(FI) // 2      # fond : distance du fond des encoches derrière le nez [M N14NX]
    def flanc_(fy, a0, a1, k, X=x_derive):
        a = a0 + (a1 - a0) * k; y = fy(a); return np.stack([X(y, a), y, a], -1)
    AV, AR = [], []
    for i, f in enumerate(fr):
        t = N[i][0]; at, _ = fixe(ligne_tab_dir, f); af, _ = fixe(bf_derive, f); c = fond(t[1]); c += (N[0][0][2] + 343.3 - c) * max(0, 1 - i / 5); k1 = np.r_[c / (t[2] - float(at)), np.linspace(0, 1, 6)[1:]]      # tout en bas, un sommet au coin vif du bord, a -343.3 [M N14NX]
        AV.append(np.vstack([t, flanc_(f, t[2], float(at), k1)])); AR.append(np.vstack([AV[-1][-1:], flanc_(f, float(at), float(af), k2)]))
    # rangs de la corne, du dessous au sommet
    h = HAUT_S; hc = [(lambda g: (lambda a: y_rond(a, g)))(g) for g in h]; CA, CF, CH, CT, NF = [], [], [], [], []; k0 = np.linspace(0, 1, 6)

    def bout(g, f):
        """nez arrondi de la corne : g, rang (voir y_rond) ; f, angle en degrés."""
        g, f = np.broadcast_arrays(np.asarray(g, float), np.asarray(f, float)); fy = lambda a: y_rond(a, g); ac = np.full(g.shape, -374.0)
        for _ in range(14): ac = A_CORNE(fy(ac))
        d = .95 * x_haut(fy(ac - 1.2), ac - 1.2) + .05; a = ac - d + d * cs(f); return np.stack([x_haut(fy(ac - d), ac - d) * sn(f), fy(a), a], -1)
    for i, f in enumerate(hc):
        ac, _ = fixe(A_CORNE, f); ac = float(ac); d = .95 * float(x_haut(f(ac - 1.2), ac - 1.2)) + .05; th = N[-1][0][2] if i == 0 else None
        if i: r_, w_ = nez_dir(float(f(np.array(-386.0)))); th = float(axe_dir(f(np.array(-386.0))) - OBL * r_ * sn(w_))
        at, _ = fixe(ligne_tab_dir, f); af, _ = fixe(bf_derive, f); s = flanc_(f, ac - d, th, k0, x_haut); CH.append(s); b = s[0]; e = np.array([(b[0] * sn(g), f(ac - d + d * cs(g)), ac - d + d * cs(g)) for g in FI]); e[0] = b; e[-1] = b * MIR; CF.append(e)
        k1 = np.r_[fond(95) / (th - float(at)), np.linspace(0, 1, 6)[1:]]; CA.append(np.vstack([s[-1:], flanc_(f, th, float(at), k1, x_haut)])); CT.append(np.vstack([CA[-1][-1:], flanc_(f, float(at), float(af), k2, x_haut)]))
        z = np.full(len(FI), min(h[i], 1.985)); NF.append(nor_s(bout, z, FI, .008, 2.0, np.stack([sn(FI), 0 * FI, cs(FI)], -1)))
    CA[0], CT[0] = AV[-1], AR[-1]; CH[0][-1] = AV[-1][0]
    AV, AR, CA, CF, CH, CT = (np.array(z) for z in (AV, AR, CA, CF, CH, CT)); e = K_ENC + 1; h = nr - 1; q = somme([nappe(note(z, nor_nez_dir(z)), EXT, ref=mi, V=z[:, 0, 1]) for z in (np.array(N[:e]), np.array(N[e:h]))])      # h : dessous de la corne ; le nez s'arrête avant, encoche du haut
    M = np.concatenate([AV, CA[1:]])
    for m in (M[:e], M[e:h], M[e - 1:e + 1, 1:], M[h - 1:h + 1, 1:]): q = q + flancs(m, x_lisse, ref=0, U0=-m[:, 0, 2], V=m[:, :, 1])
    q = q + flancs(M[h:], x_haut, ref=0, U0=-M[h:, 0, 2], V=M[h:, :, 1])
    for i in (e - 1, e, h - 1, h): q = q + bouche(np.vstack([AV[i][1:2], N[i], AV[i][1:2] * MIR]), FOND)      # encoches de charnière : joues et fond
    for i in (e, h): q = q + echelle(AV[i - 1:i + 1, 1], AV[i - 1:i + 1, 1] * MIR, FOND)
    c, z = AV[h, 1], AV[h - 1, 1]; y, a = np.array([Y_CORNE(-385.0) + .01, 94.86, 94.71, 94.55, 94.41, c[1] + .01]), np.array([-385.02, -385.24, -385.47, -385.72, 0, c[2] - .01]); a[4] = c[2] + (z[2] - c[2]) * (c[1] - 94.41) / (c[1] - z[1]) - .01      # coin du haut de l'encoche de la corne : coupé en biais, un peu rond [M N14NX]
    G = np.stack([x_haut(y, a) - [.003, 0, 0, 0, .003, .003], y, a], 1); q = q + echelle(G[:5], G[:5] * MIR, FOND) + echelle(G[[4, 5, 0]], G[[4, 5, 0]] * MIR, FOND) + bouche(G, EXT) + bouche(G * MIR, EXT)
    M2, C2 = AR[K_TAB:], CT; q = q + flancs(M2, x_lisse, ref=0, U0=-M2[:, 0, 2], V=M2[:, :, 1]) + flancs(C2, x_haut, ref=0, U0=-C2[:, 0, 2], V=C2[:, :, 1])      # flancs, avant et arrière de la ligne du tab
    q = q + flancs(CH, x_haut, ref=5, U0=-CH[:, -1, 2], V=CH[:, :, 1]) + nappe(note(CF, np.array(NF)), EXT, ref=mf, V=CF[:, mf, 1]); z = np.concatenate([M2[:, -1], C2[1:, -1]]); q = q + echelle(z, z * MIR, EXT)      # corne, bord de fuite
    q = q + bouche(np.vstack([CF[0], (CH[0] * MIR)[1:-1], N[-1][::-1], CH[0][1:-1][::-1]]), EXT)      # dessous de la corne
    w = AR[K_TAB]; q = q + echelle(w, w * MIR, EXT); v = AV[:K_TAB + 1, -1]; q = q + echelle(v, v * MIR, EXT)      # logement du tab
    # dessous : bord de tôle, puis creux gris
    o = np.vstack([N[0], AV[0, 1:] * MIR, AV[0, 1:][::-1]]); i = o.copy(); i[:, 0] = np.sign(o[:, 0]) * np.maximum(np.abs(o[:, 0]) - .07, 0); i[:, 2] = np.clip(o[:, 2], AV[0, -1, 2] + .07, N[0][mi, 2] - .08); i[:, 1] = Y_BAS_DIR(i[:, 2]); u = i.copy(); u[:, 1] += .8; u[:, 0] *= .97; u[:, 2] -= .33 + .27 * (i[:, 2] - i[:, 2].min()) / np.ptp(i[:, 2])      # le creux suit le dévers du nez
    cl = lambda Z: np.vstack([Z, Z[:1]]); q = q + nappe(np.stack([cl(o), cl(i)]), EXT) + nappe(np.stack([cl(i), cl(u)]), FOND) + bouche(u, FOND); return q + ferrures_tab()


def ferrures_tab():
    """ferrures blanches du tab : patte arrondie au-dessus de son coin haut droit [M N961PG] ; embout à rotule sous le bord inférieur de la gouverne, juste devant lui [M N14NX]."""
    q = plaque(T.arrondi([(-373.45, -.08), (-373.8, .45), (-374.3, .64), (-374.85, .55), (-375.45, -.08)], [0, .2, .3, .2, 0], .08), 55.83, 56.10, lambda u, v, w: np.stack([-(x_derive(w, u) - .02 + v), w, u], -1), "peinture_blanche", r=.05)
    y = lambda a: float(Y_BAS_DIR(a)); q = q + boite((-.16, .16), (y(-360.2) - .30, y(-360.2) + .12), (-360.32, -360.08), "peinture_blanche", .05); return q + revolution([(-.02, 0), (-.02, .09), (.10, .09), (.13, .115), (.21, .115), (.24, .085), (.42, .085), (.46, .05), (.46, 0)], 14, "visserie", seuil=40, fins=["noir_satin"] * 5 + ["cuivre"] * 3).T(repere((0, y(-360.3) - .185, -360.30), (0, -.05, -1), (1, 0, 0)))


def tab_direction():
    """tab : face avant en biais, large rainure à gauche, charnière à piano au ras de la face droite."""
    R = [r for r in RANGS_DIR[:K_TAB] if len(r) == 2] + [(1, 55.68)]; Lg, Ld = [], []; k = np.linspace(0, 1, 7)
    for w, Y in R:
        f = rang_dir(w, Y); at, _ = fixe(ligne_tab_dir, f); af, _ = fixe(bf_derive, f); L = []
        for j in (.33, .05): a = float(at) - j + (float(af) - float(at) + j) * k; y = f(a); L.append(np.stack([x_derive(y, a), y, a], 1))
        Lg.append(L[0]); Ld.append(L[1] * MIR)
    Lg, Ld = np.array(Lg), np.array(Ld); note(Lg, nor_x2(Lg, x_lisse)); note(Ld, nor_x2(Ld, x_lisse)); q = nappe(Lg, EXT, ref=0, U0=-Lg[:, 0, 2], V=Lg[..., 1]) + nappe(Ld, EXT, ref=0, U0=-Ld[:, 0, 2], V=Ld[..., 1]) + echelle(Lg[:, 0], Ld[:, 0], EXT) + echelle(Lg[:, -1], Ld[:, -1], EXT) + echelle(Lg[0], Ld[0], EXT) + echelle(Lg[-1], Ld[-1], EXT); return q


# ================================================================== plan horizontal (moitié gauche, puis miroir)
C_BOUD = 3.07                                                                      # corde du nez du plan, sous le boudin [M]
corde_boudin = lambda x: np.interp(x, [9, 33, 55, 80, 89.3, 90.8], [3.75, 3.4, 3.1, 2.9, 2.84, 2.69])      # boudin, dessous : il se rétrécit de la racine vers le bout [M N14NX, F-HAHF, N960DH] ; le long de la corne, un filet de tôle reste nu derrière lui [M N14NX]
corde_haut = lambda x: 3.05 - .0118 * np.asarray(x, float)                         # sur le dessus, il se rétrécit vers le bout [M 960 vu de dessus et de l'avant, guide Daher p. 6 et 26, à .3 in près]
AV_NEZ = .85                                                                       # le nez de la profondeur avance d'une demi-épaisseur de plus que son demi-cercle [M fente vue de dessous, RIAT et D-FBNV ; de dessus, 960] [E ellipse]
X_CLOI = 89.70; X_CORNE = 90.05; X_BAG = 96.0; X_SAU = 97.65                       # nervure du plan fixe, nervure de la corne, bout du boudin, bout du nez fixe [M]


def rayon_nez(x):
    """rayon du nez de la profondeur au-dessus et au-dessous de l'axe, et pentes (deg) des deux faces."""
    a = axe_prof(x); e = .05; pu, pb = ((y_plan(x, a + e, c) - y_plan(x, a - e, c)) / (2 * e) for c in (1, -1)); d = demi_plan(x, a); wu, wb = np.arctan(pu), np.arctan(-pb); return d * np.cos(wu), d * np.cos(wb), np.degrees(wu), np.degrees(wb)


# ------------------------------------------------------------------ plan : colonnes serrées par l'angle
FP = np.r_[90, 83.33, 76.67, 70, np.linspace(64.29, -51.43, 19), -57, -62.5, -68, -73.5, -79, -84.5, -90]      # nez de la profondeur, du dessus au dessous


J70, J0, J13, J26, J68 = 3, 14, 16, 18, 25                                          # colonnes qui bornent ses encoches : 70°, 0°, -13°, -26°, -68°


def arc_nez(x, f=None):
    """nez de la profondeur autour de son axe, demi-ellipse du dessus (f = 90) au dessous (-90) par l'avant, pour chaque x."""
    x = np.atleast_1d(np.asarray(x, float)); f = np.broadcast_to((FP if f is None else np.asarray(f, float)), (len(x), len(FP))) if np.ndim(f) < 2 else f; ru, rb, wu, wb = (q[:, None] for q in rayon_nez(x)); g = f + np.where(f > 0, wu * f / 90, wb * f / 90); r = rb + (ru - rb) * (f + 90) / 180
    return np.stack([np.broadcast_to(x[:, None], g.shape), milieu_plan(x, axe_prof(x))[:, None] + r * sn(g), axe_prof(x)[:, None] + r * cs(g) + AV_NEZ * .5 * (ru + rb) * cs(f)], -1)


def nor_arc_nez(x):
    """normales du nez de la profondeur."""
    x = np.atleast_1d(np.asarray(x, float)); f = np.broadcast_to(FP, (len(x), len(FP))); d = lambda dx, df: arc_nez(x + dx, f + df); n = np.cross(d(.1, 0) - d(-.1, 0), d(0, .5) - d(0, -.5)); n /= np.linalg.norm(n, axis=-1)[..., None]; v = np.stack([0 * f, sn(f), cs(f)], -1); return np.where((n * v).sum(-1)[..., None] < 0, -n, n)


_profil = lambda x, c, k: (lambda t: np.stack([0 * t, np.where(t > 0, y_plan(x, ba_plan(x) - k * t, c), yba_plan(x)), -k * t], 1))


F_BAS, F_HAUT = serre(_profil(60.0, -1, C_BOUD), 5.6, .8), serre(_profil(60.0, 1, C_BOUD), 5.6, .8)      # fractions de C_BOUD, du bord d'attaque à l'arrière du nez : 5,6° au plus d'une facette à l'autre


def nez_plan(x, fb=None, fh=None):
    """nez du plan à l'abscisse x, du dessous au dessus, par le bord d'attaque ; fb, fh : fractions de corde du dessous et du dessus ; au-delà du boudin, l'ogive s'arrondit mais garde un bout plat."""
    fb, fh = (F_BAS if fb is None else fb), (F_HAUT if fh is None else fh); s = min(x, 95.9); a = ba_plan(s) - C_BOUD * np.r_[fb[::-1], fh[1:]]; n = len(a); c = np.r_[-np.ones(len(fb)), np.ones(len(fh) - 1)]; y = np.where(c > 0, y_plan(s, a, 1), y_plan(s, a, -1)); y[len(fb) - 1] = yba_plan(s); P = np.stack([np.full(n, x), y, a], 1)
    if x > 95.9: u = min(1, (x - 95.9) / (X_SAU - 95.9)); e = max(0, 1 - u ** 2.4) ** (1 / 2.4); t = max(0, 1 - u ** 2.9) ** (1 / 2.9); ar = float(ba_plan(95.9)) - C_BOUD; m0 = float(milieu_plan(95.9, ar)); P[:, 1] = m0 + .1 * (x - 95.9) + (y - m0) * t; P[:, 2] = ar + (a - ar) * e
    return P


X_PLAN = lie(2.0, 11.0, 24, 38, 52, 66, 78, X_CLOI)                               # peu de rangs : toutes les lois sont droites en envergure


def plan_fixe():
    """partie fixe : caisson aux deux tôles tendues, du boudin à la fente de la gouverne ; nez de tôle à l'emplanture et au bout, là où le boudin ne le couvre pas."""
    x = X_PLAN; m = len(x); lh, lb = levre_haut(x), levre_bas(x); r = .40; ah, ab = ba_plan(x) - corde_haut(x) + r, ba_plan(x) - corde_boudin(x) + r; kh, kb = (serre(lambda t: np.stack([0 * t, y_plan(45.0, a0 + (a1 - a0) * t, c), a0 + (a1 - a0) * t], 1), 2.6, 3.4, q=1.0) for a0, a1, c in ((float(np.interp(45, x, ah)), float(np.interp(45, x, lh)), 1), (float(np.interp(45, x, ab)), float(np.interp(45, x, lb)), -1)))
    def tole(a0, a1, k, c): xs = np.repeat(x[:, None], len(k), 1); xs[0] = 5.2 + (x[0] - 5.2) * k; a = a0[:, None] + (a1 - a0)[:, None] * k; a[0] = (ba_plan(xs[0]) - (corde_haut if c > 0 else corde_boudin)(xs[0]) + r) * (1 - k) + (levre_haut if c > 0 else levre_bas)(xs[0]) * k; P = np.stack([xs, y_plan(xs, a, c), a], -1); return note(P, nor_y2(P))      # le premier rang suit le flanc du fuselage, sous le congé
    H, B = tole(ah, lh, kh, 1), tole(ab, lb, kb, -1); q = nappe(H, EXT, ref=0, U0=-H[:, 0, 2], V=H[..., 0]) + nappe(B, EXT, ref=0, U0=-B[:, 0, 2], V=B[..., 0]) + echelle(H[:, 0], B[:, 0], NOIR)
    # fermeture arrière : les deux tôles débordent l'âme du longeron, celle du dessus jusque sur le nez de la gouverne [M N2PD]
    z = longeron(x); g = lambda a, c, d: np.stack([x, y_plan(x, a, c) - c * d, a], 1); C = np.stack([H[:, -1], g(lh + .01, 1, .06), g(z, 1, .09), g(z, -1, .09), B[:, -1] + [0, .06, .01], B[:, -1]], 1); q = q + nappe(C[:, :2], EXT) + nappe(C[:, 1:-1], "peinture_blanche", ref=2, V=x) + nappe(C[:, -2:], EXT)
    for i in (0, m - 1): q = q + bouche(np.vstack([H[i], C[i, 1:-1], B[i][::-1]]), EXT if i else NOIR)      # nervures : au pied, noyée dans le cône ; au bout
    # nez à l'emplanture, entre la lèvre du congé et le bout du boudin
    N = np.array([nez_plan(v, F_BAS * (corde_boudin(v) - r) / C_BOUD, F_HAUT * (corde_haut(v) - r) / C_BOUD) for v in (6.2, 11.003)]); note(N, nor_y2(N)); q = q + nappe(N, EXT, ref=len(F_BAS) - 1, V=np.array([6.2, 11.003])) + echelle(N[:, 0], N[:, -1], NOIR) + bouche(N[0], NOIR) + bouche(N[1], NOIR)
    # nez au bout, devant la corne : face arrière avec l'encoche d'où sort le tuyau de la corne [M N2PD de profil]
    xs = lie(X_CLOI, 93, 95.9, 95.9 + (X_SAU - 95.9) * sn(np.linspace(0, 90, 10)[1:-1]), X_SAU); t = np.array([nez_plan(v) for v in xs]); note(t[:3], nor_y2(t[:3])); q = q + nappe(t, EXT, ref=len(F_BAS) - 1, V=xs)
    x0, x1, y1, y2 = X_CLOI, 90.32, 29.36, 30.44; af = lambda x: float(ba_plan(x)) - C_BOUD; e = np.array([(x0, y1, af(x0)), (x0, y2, af(x0)), (x1, y2, af(x1)), (x1, y1, af(x1))]); f = e + [0, 0, .5]
    q = q + bouche(np.vstack([t[0], e[[1, 0]]]), EXT) + echelle(t[1:, 0], t[1:, -1], EXT) + bouche(np.vstack([t[0, 0], t[1, 0], t[1, -1], t[0, -1], e[[1, 2, 3, 0]]]), EXT) + echelle(np.vstack([e, e[:1]]), np.vstack([f, f[:1]]), FOND) + bouche(f, FOND)
    for x_, y in ((92.85, 30.32), (96.25, 31.74)): q = q + revolution([(-.05, 0), (-.05, .10), (.02, .09), (.02, 0)], 8, "noir_satin").T(repere((x_, y, af(min(x_, 95.9))), (0, 0, -1), (0, 1, 0)))
    return q + tube([(90.02, 29.90, -360.2), (89.97, 29.97, -360.8), (89.75, 30.12, -361.25), (89.55, 30.25, -361.9), (89.55, 30.34, -363.2), (89.55, 30.34, -364.6), (89.55, 30.26, -366.0), (89.55, 30.05, -367.4), (89.38, 29.85, -368.6)], .21, 8, "peinture_blanche", 1.38) + boite((89.60, 89.775), (29.99, 30.67), (-364.58, -364.25), "noir_satin", .03) + boite((89.65, 89.78), (29.0, 30.1), (-364.55, -364.28), "peinture_blanche", .02)      # à demi noyé dans la nervure : la corne balaie jusqu'à x 89,77


def tube(P, r, n=8, fin="gris_boitier", h=1.0):
    """tuyau souple le long d'une ligne, bouts fermés ; h : section plus haute que large (tuyau à demi noyé dans la nervure)."""
    P = np.asarray(P, float); t = unit(np.gradient(P, axis=0)); u = unit(np.cross(t, [1.0, 0, 0])); w = np.cross(t, u); f = np.linspace(0, 360, n + 1)[None, :, None]; G = P[:, None] + r * (h * cs(f) * u[:, None] + sn(f) * w[:, None]); G[:, -1] = G[:, 0]; return nappe(G, fin) + bouche(G[0, :-1], fin) + bouche(G[-1, :-1], fin)


# ------------------------------------------------------------------ profondeur
X_BOUT = lambda a: 98.15 - np.clip(-363.6 - np.asarray(a, float), 0, None) * .065      # bord marginal de la corne [M]
XT0, XT1 = 13.10, 66.10                                                            # bouts du logement du tab [M vue arrière N2PD, des deux côtés]
X_CHM, X_CHE = 44.5, 89.225                                                         # charnières du milieu et du bout [M N2PD de derrière, RIAT, D-FBNV ; N14NX]
ENC, FEN = (40.4, 43.4, 45.5), (88.90, 89.45)                                       # encoche du nez : passage du câble du tab, puis charnière du milieu [M 960 vu de dessus, des deux côtés ; RIAT et D-FBNV pour la partie ouverte dessous] ; fente de la charnière extérieure, contre la corne [M N14NX]
X_PROF = lie(6.6, XT0, 26, ENC, 55, XT1, 78, FEN, X_CORNE); K0, K1, KE, KF = 2, 8, 4, 10     # rangs (après celui de l'emplanture) : logement du tab, encoche, fente


def rep_axe(x):
    """repère de charnière de la profondeur gauche à l'abscisse x : X vers l'avant, Y vers le bas, Z le long de l'axe."""
    c = lambda t: np.array([t, float(milieu_plan(t, axe_prof(t))), float(axe_prof(t))]); return repere(c(x), unit(c(90.0) - c(40.0)), (0, 0, 1))


def rond_bout(x, a):
    """facteur d'épaisseur du bord marginal, arrondi en demi-cercle."""
    xt = X_BOUT(a); R = np.clip(demi_plan(xt - 1.6, a) * 1.12, .05, 2.3); k = np.clip((x - (xt - R)) / R, 0, 1); return np.sqrt(np.maximum(1 - k * k, 0))


def x_rond(a, s, r0=.42):
    """abscisse du rang s de la corne de profondeur, comptée comme dans y_rond : de la nervure au bord marginal."""
    a, s = np.asarray(a, float), np.asarray(s, float); b = X_BOUT(a); R = np.maximum(np.clip(demi_plan(b - 1.6, a) * 1.12, .05, 2.3), r0); return np.where(s <= 1, X_CORNE + s * (b - R - X_CORNE), b - R * (1 - sn(90 * (np.clip(s, 1, 2) - 1))))


def face_prof(x, a, c):
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); m = milieu_plan(x, a); return m + c * demi_plan(x, a) * rond_bout(x, a)


def levre_tab(x, c, jeu=.06):
    """a de la lèvre de la gouverne devant le tab (c = 1 dessus, -1 dessous) : là où le creux concentrique rejoint la peau."""
    Y, Z = centre_tab(x); R = demi_plan(x, Z) + jeu; t = np.full(np.shape(x), .3)
    for _ in range(20): t = np.sqrt(np.maximum(R ** 2 - (y_plan(x, Z + t, c) - Y) ** 2, .0025))
    return Z + t


def profondeur():
    """gouverne de profondeur gauche : nez rond, faces, logement du tab, corne et bord marginal."""
    k1 = np.array([0, .19, .39, .59, .79, 1.0]); k2 = np.array([0, .25, .5, .73, .89, 1]); at_ = {c: levre_tab(np.r_[3.4, X_PROF], c, .035 if c > 0 else .06) for c in (1, -1)}; xe = lambda a, c: np.interp(-np.asarray(a, float), *(([381.5, 382.1, 383, 386, 392, 396, 398, 400.2], [3.46, 3.37, 3.25, 2.87, 2.38, 2.08, 2.01, 1.95]) if c > 0 else ([381.5, 382.1, 383, 386, 399.3], [3.53, 3.47, 3.42, 3.35, 1.97])))      # emplanture en biais : flanc plat, puis un pan retourné vers le bas [M N2PD de derrière, des deux côtés]
    A = arc_nez(np.r_[3.4, X_PROF]); note(A, nor_arc_nez(np.r_[3.4, X_PROF])); t = A[0]; h = (t[:, 1] - t[-1, 1]) / (t[0, 1] - t[-1, 1]); t[:, 0] = xe(t[:, 2], 1) + (xe(t[:, 2], -1) - xe(t[:, 2], 1)) * np.clip(1 - h / h[J26], 0, 1); HA, HR, BA, BR = [], [], [], []; note(t, nor_arc_nez([3.4])[0]); bas = len(FP) - 1
    for i, x in enumerate(np.r_[3.4, X_PROF]):
        for c, V, W, t in ((1, HA, HR, A[i, 0]), (-1, BA, BR, A[i, -1])):
            at = float(at_[c][i]); af = float(bf_plan(x)); a = t[2] + (at - t[2]) * k1; b = at + (af - at) * k2; bi = i in (K0 + 0, K1 + 0)
            if i == 0: af = float(bf_plan(2.0)); b = at + (af - at) * k2; xa, xb = xe(a, c), xe(b, c); xa[0] = t[0]
            else: xa, xb = np.full(len(a), x), np.full(len(b), x)
            if bi: xb = x + BIAIS_TAB * (at - b); b = at + (float(bf_plan(xb[-1])) - at) * k2; xb = x + BIAIS_TAB * (at - b)
            p = np.stack([xa, y_plan(xa, a, c), a], 1); p[0] = t; V.append(p); w = np.stack([xb, y_plan(xb, b, c), b], 1); w[0] = p[-1]; W.append(w)
    # corne : rangs du plan de la nervure au bord marginal
    w = HAUT_S; xw = lambda g, a: x_rond(a, g); xd = lambda g: X_CORNE + (x_rond(-363.2, g) - X_CORNE) * (98.1 - X_CORNE) / (98.15 - X_CORNE); dp = 1.6; CF, CH, CB, DH, DB, NF = [], [], [], [], [], []; k0 = np.linspace(0, 1, 6)

    def nez(g, f):
        """nez de la corne : g, rang (voir x_rond) ; f, angle en degrés."""
        g, f = np.broadcast_arrays(np.asarray(g, float), np.asarray(f, float)); xf = xd(g); a0 = -361.5 - (2.1 - np.sqrt(np.maximum(0, 2.1 ** 2 - np.maximum(0, xf - 96.0) ** 2))) - dp; x = xw(g, a0); pu, pb = face_prof(x, a0, 1), face_prof(x, a0, -1); a = a0 + dp * cs(f); return np.stack([xw(g, a), .5 * (pu + pb) + .5 * (pu - pb) * sn(f), a], -1)
    for i, g in enumerate(w):
        xf = float(xd(g)); af = -361.5 - (2.1 - math.sqrt(max(0, 2.1 ** 2 - max(0, xf - 96.0) ** 2))); a0 = af - dp; ah = float(axe_prof(xf)); ab = float(bf_plan(xw(g, float(bf_plan(97)))))
        L = {}
        for c in (1, -1):
            u = (xf - X_CORNE) / (98.1 - X_CORNE); at = float(ligne_tab_prof(xf)) + (1 - u) * (at_[c][-1] - float(ligne_tab_prof(X_CORNE))) + u * (.5 * (at_[1][-1] + at_[-1][-1]) - float(ligne_tab_prof(X_CORNE))); a = a0 + (ah - a0) * k0; x = xw(g, a); p = np.stack([x, face_prof(x, a, c), a], 1); b = ah + (at - ah) * k1; x = xw(g, b); r = np.stack([x, face_prof(x, b, c), b], 1); d = at + (ab - at) * k2; x = xw(g, d); s = np.stack([x, face_prof(x, d, c), d], 1)
            if i == 0: j = -1 if c < 0 else 0; p[-1] = A[-1, j]; r[0] = A[-1, j]; r = (HA if c > 0 else BA)[-1]; s = (HR if c > 0 else BR)[-1]
            L[c] = (p, r, s)
        CH.append(L[1][0]); CB.append(L[-1][0]); DH.append((L[1][1], L[1][2])); DB.append((L[-1][1], L[-1][2])); pu, pb = L[1][0][0], L[-1][0][0]; ym = .5 * (pu[1] + pb[1]); hy = .5 * (pu[1] - pb[1]); e = np.array([(xw(g, a0 + dp * cs(f)) if i else X_CORNE, ym + hy * sn(f), a0 + dp * cs(f)) for f in FI]); e[0], e[-1] = pu, pb; CF.append(e)
        NF.append(nor_s(nez, np.full(len(FI), min(g, 1.985)), FI, .008, 2.0, np.stack([0 * FI, sn(FI), cs(FI)], -1)))
    HA, HR, BA, BR, CF, CH, CB = (np.array(z) for z in (HA, HR, BA, BR, CF, CH, CB)); n = len(FP); q = somme([nappe(z, EXT, ref=J0, V=z[:, J0, 0]) for z in (A[:KE + 1], A[KE + 2:KF + 1], A[KF + 1:])]) + somme([nappe(A[i:j, m:p], EXT, V=A[i:j, J0, 0]) for i, j, m, p in ((KE, KE + 3, 0, J70 + 1), (KE, KE + 2, J13, n), (KE + 1, KE + 3, J68, n))]) + poches(A, BA)
    Dc = lambda x, a: demi_plan(x, a) * rond_bout(x, a); ex = lambda M, D=None: note(M, nor_y2(M, None, D))
    for V, W, D, C in ((HA, HR, DH, CH), (BA, BR, DB, CB)):
        D0, D1 = np.array([d[0] for d in D[1:]]), np.array([d[1] for d in D[1:]]); ex(V[1:]); ex(W); ex(D0, Dc); ex(D1, Dc); ex(C, Dc); M = np.concatenate([V, D0]); q = q + somme([nappe(z, EXT, ref=0, U0=-z[:, 0, 2], V=z[..., 0]) for z in ((M,) if V is HA else (M[:KF + 1], M[KF:KF + 2, 1:], M[KF + 1:]))]); Q = np.concatenate([W, D1])
        for s in (slice(0, K0 + 1), slice(K1, len(Q))): q = q + nappe(Q[s], EXT, ref=0, U0=-Q[s][:, 0, 2], V=Q[s][..., 0])
        q = q + nappe(C, EXT, ref=len(k0) - 1, U0=-C[:, -1, 2], V=C[..., 0])
    zh, zb = np.concatenate([HR[:, -1], np.array([d[1][-1] for d in DH[1:]])]), np.concatenate([BR[:, -1], np.array([d[1][-1] for d in DB[1:]])])
    for s in (slice(0, K0 + 1), slice(K1, len(zh))): q = q + echelle(zh[s], zb[s], EXT)      # bord de fuite
    mf = len(FI) // 2; q = q + nappe(note(CF, np.array(NF)), EXT, ref=mf, V=CF[:, mf, 0])
    s = slice(K0, K1 + 1); x = np.r_[3.4, X_PROF][s]; Y, Z = centre_tab(x); f = [np.degrees(np.arctan2(V[s, -1, 1] - Y, V[s, -1, 2] - Z)) for V in (HA, BA)]; r = [np.hypot(V[s, -1, 1] - Y, V[s, -1, 2] - Z) for V in (HA, BA)]; k = np.array([0, .133, .267, .4, .533, .667, .8, .9, 1])[None]; f = f[0][:, None] + (f[1] - f[0])[:, None] * k; r = r[0][:, None] + (r[1] - r[0])[:, None] * k
    A2 = np.stack([np.broadcast_to(x[:, None], f.shape), Y[:, None] + r * sn(f), Z[:, None] + r * cs(f)], -1); A2[:, 0] = HA[s, -1]; A2[:, -1] = BA[s, -1]; q = q + nappe(A2, FOND, ref=4, V=x)      # logement du tab : creux concentrique, joues
    for i, j in ((K0, 0), (K1, -1)): q = q + bouche(np.vstack([HR[i], BR[i][::-1], A2[j][1:-1][::-1]]), EXT)
    q = q + bouche(np.vstack([CF[0], CB[0][1:-1], A[-1][::-1], CH[0][1:-1][::-1]]), EXT)      # nervure de la corne
    B = np.vstack([A[0][-1:], BA[0][1:], BR[0][1:]]); K = B.copy(); K[:, 0] = xe(B[:, 2], 1); K[:, 1] += .26 * (y_plan(K[:, 0], B[:, 2], 1) - B[:, 1]); K[-1] = B[-1]      # bout d'emplanture : le pli, au quart de la hauteur [M]
    q = q + bouche(np.vstack([A[0][:J26 + 1], K, HR[0][1:][::-1], HA[0][1:][::-1]]), EXT) + echelle(K, B, EXT) + nappe(np.stack([np.tile(K[0], (n - J26, 1)), A[0][J26:]]), EXT)
    return q


def poches(A, BA):
    """dans le nez de la profondeur : encoche de la charnière du milieu, du dessus au bas du nez, avec les deux pattes de la gouverne et leurs écrous ; à côté, fermé dessous, le passage du câble du tab ; fente étroite de la charnière extérieure, ouverte dessous jusque derrière l'axe."""
    q = Piece(); e = lambda i, w: np.array([(A[i][0, 0], (A[i][0, 1] if h else .5 * (A[i][0, 1] + A[i][-1, 1])) + v, A[i][0, 2] + u) for u, h, v in w]); o = lambda i, j: A[i][j:j + 1]      # profil : (devant l'axe, hauteur comptée du dessus ou du centre)
    I = (KE, KE + 1, KE + 2); W = [np.vstack([o(i, J70), e(i, [(.87, 1, -.17), (-.10, 1, -.30), (-.62, 1, -.70), (-.62, 0, -.50)])]) for i in I]; P = [np.vstack([w[-1:], o(i, J13) - [0, .10, .10], o(i, J13)]) for i, w in zip(I, W)]; L = [np.vstack([w[-1:], e(i, [(-.62, 0, -.75), (-.25, 0, -1.10)]), o(i, J68) + [0, .07, -.02], o(i, J68)]) for i, w in zip(I, W)]      # fond, plancher du passage, bas de l'encoche
    q = q + nappe(np.array(W), FOND) + nappe(np.array(P[:2]), FOND) + nappe(np.array(L[1:]), FOND) + bouche(np.vstack([A[I[0]][J70:J13 + 1], P[0][1:2], W[0][1:][::-1]]), FOND) + bouche(np.vstack([A[I[1]][J13:J68 + 1], L[1][:-1][::-1], P[1][1:2]]), FOND) + bouche(np.vstack([A[I[2]][J70:J68 + 1], L[2][1:-1][::-1], W[2][1:][::-1]]), FOND); L = []
    for i in (KF, KF + 1): a = A[i]; b = BA[i, 1]; p = np.vstack([a[:1], e(i, [(-.02, 1, -.07), (-.70, 1, -.30), (-1.20, 1, -.80), (-1.40, 0, -.45)]), [b + [0, .07, .02], b]]); L.append(p); q = q + bouche(np.vstack([a, p[1:][::-1]]), FOND)
    q = q + nappe(np.array(L), FOND)
    p = T.arrondi([(-.70, -.62), (.34, -.34), (.34, .34), (-.70, .62)], [0, .33, .33, 0], .14); return q + somme([plaque(p, s - .09, s + .09, lambda u, v, w: np.stack([u, v, w], -1), "acier_phosphate", r=.03, n=1) + tige(*sorted((s + .08 * np.sign(s), s + .21 * np.sign(s))), .16, 6, "visserie") for s in (-.57, .57)]).T(rep_axe(X_CHM))


def tab_profondeur():
    """tab de profondeur : nez rond autour de son axe, à mi-épaisseur."""
    x = lie(XT0 + .10, 26, 40, 53, XT1 - .10); y, a = centre_tab(x); r = demi_plan(x, a) * .985; f = np.linspace(98, -98, 27)[None]; N = np.stack([np.broadcast_to(x[:, None], (len(x), 27)), y[:, None] + r[:, None] * sn(f), a[:, None] + r[:, None] * cs(f)], -1); note(N, np.stack([0 * N[..., 0], np.broadcast_to(sn(f), N.shape[:2]), np.broadcast_to(cs(f), N.shape[:2])], -1)); q = nappe(N, EXT, ref=13, V=x); k = np.array([0, .22, .43, .62, .79, .91, 1]); C = []
    for c, t in ((1, N[:, 0]), (-1, N[:, -1])):
        g = lambda b: x[:, None] + BIAIS_TAB * (t[:, 2:3] - b); b = t[:, 2:3] + (bf_plan(x)[:, None] - t[:, 2:3]) * k; b = t[:, 2:3] + (bf_plan(g(b)[:, -1:]) - t[:, 2:3]) * k; P = np.stack([g(b), y_plan(g(b), b, c, True), b], -1); P[:, 0] = t; C.append(P); s = lambda dx, da: np.stack([g(b) + dx, y_plan(g(b) + dx, b + da, c, True), b + da], -1); m = c * np.cross(s(0, .02) - s(0, -.02), s(.05, 0) - s(-.05, 0)); note(P, m * np.sign(m[..., 1:2]) * c); q = q + nappe(P, EXT, ref=0, U0=-P[:, 0, 2], V=x)
    q = q + echelle(C[0][:, -1], C[1][:, -1], EXT)
    for i in (0, -1): q = q + bouche(np.vstack([N[i], C[1][i][1:], C[0][i][1:][::-1]]), EXT)
    return q


# ================================================================== boudins de dégivrage, rubans, vis
def normales(P):
    """normales d'une grille en U, tournées vers l'extérieur du U."""
    n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); n /= np.linalg.norm(n, axis=2)[..., None]; return np.where((((P - P.mean(1, keepdims=True)) * n).sum(2) < 0)[..., None], -n, n)


def boudin(P, fin="degivreur", h=.06, b=.03, e=.05, retour=0, N=None, doux=False):
    """boudin collé en U autour d'un bord d'attaque : grille (rangs le long du bord, colonnes d'une lèvre à l'autre) -> solide à bords arrondis, base noyée ; retour : la bande qui le ferme rentre d'autant dans le nez ; N : normales exactes."""
    N = normales(P) if N is None else N; I = P.copy(); u = lambda v: v / np.linalg.norm(v, axis=-1)[..., None]; n, m = P.shape[:2]
    for d, s in ((0, 1), (-1, -2)): I[d] += e * u(P[s] - P[d]); I[:, d] += e * u(P[:, s] - P[:, d])
    H = [P - b * N, P + (.004 if doux else .5 * h) * N, I + h * N]; note(H[2], N); i, j = np.meshgrid(np.arange(n + 4), np.arange(m + 4), indexing="ij"); k = np.minimum(np.minimum(np.minimum(i, n + 3 - i), np.minimum(j, m + 3 - j)), 2); G = np.array(H)[k, np.clip(i - 2, 0, n - 1), np.clip(j - 2, 0, m - 1)]
    if retour: f = lambda i, j: (G[:, i] + retour * u(P[:, j] - P[:, i])[np.clip(np.arange(n + 4) - 2, 0, n - 1)] - .06 * N[np.clip(np.arange(n + 4) - 2, 0, n - 1), i])[:, None]; G = np.concatenate([f(0, 1), G, f(-1, -2)], 1)
    return nappe(G, fin, ref=G.shape[1] // 2) + echelle(G[:, 0], G[:, -1], fin) + bouche(G[0], fin) + bouche(G[-1], fin)


def tour_nez(L):
    """rangs du nez de la dérive, points (y, a) du bord d'attaque vers l'arrière -> grille de droite à gauche, et ses normales."""
    G = []
    for s in L: x = x_derive(s[:, 0], s[:, 1]); x[0] = 0; h = np.c_[x, s]; G.append(np.vstack([(h * MIR)[::-1], h[1:]]))
    G = np.array(G); return G, nor_x2(G, x_derive)


def ruban(L, N, l=.09, h=.007, b=.02, fin="anodise_gris", ferme=False):
    """bande mince posée le long d'une ligne L de normales N : dessus à la hauteur h, base noyée de b."""
    L, N = np.asarray(L, float), np.asarray(N, float); t = np.roll(L, -1, 0) - np.roll(L, 1, 0) if ferme else np.gradient(L, axis=0); w = np.cross(N, t); w /= np.linalg.norm(w, axis=1)[:, None]; G = np.stack([L + w * l / 2 - b * N, L + w * (l / 2 - .012) + h * N, L - w * (l / 2 - .012) + h * N, L - w * l / 2 - b * N], 1); G = np.concatenate([G, G[:, :1]], 1)
    if ferme: return nappe(np.concatenate([G, G[:1]]), fin)
    return nappe(G, fin) + bouche(G[0, :4], fin) + bouche(G[-1, :4], fin)


def nor_derive(y, a, cote=1):
    e = .02; n = np.stack([np.ones(np.broadcast(y, a).shape), -(x_derive(np.asarray(y) + e, a) - x_derive(np.asarray(y) - e, a)) / (2 * e), -(x_derive(y, np.asarray(a) + e) - x_derive(y, np.asarray(a) - e)) / (2 * e)], -1); n /= np.linalg.norm(n, axis=-1)[..., None]; return n * [cote, 1, 1]


def nor_plan(x, a, c):
    e = .02; n = np.stack([-(y_plan(np.asarray(x) + e, a, c) - y_plan(np.asarray(x) - e, a, c)) / (2 * e), np.ones(np.broadcast(x, a).shape), -(y_plan(x, np.asarray(a) + e, c) - y_plan(x, np.asarray(a) - e, c)) / (2 * e)], -1) * c; return n / np.linalg.norm(n, axis=-1)[..., None]


def sur_derive(y, a, d=0.0, cote=1): y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); return np.stack([x_derive(y, a), y, a], -1) * [cote, 1, 1] + np.broadcast_to(np.asarray(d, float), y.shape)[..., None] * nor_derive(y, a, cote)
def sur_plan(x, a, c, d=0.0): x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); return np.stack([x, y_plan(x, a, c), a], -1) + np.broadcast_to(np.asarray(d, float), x.shape)[..., None] * nor_plan(x, a, c)


BOUD_BAS, BOUD_HAUT = (47.2, 43.3), (96.3, 94.6)                                   # hauteurs du bord d'attaque et du bord arrière du boudin de dérive, aux deux bouts [M]


def boudin_derive():
    """boudin de la dérive : noir et uni ; à ses deux bouts, une pièce de collage plus brillante enroulée autour du nez, jusqu'à la couture des chambres, et à gauche le bossage du raccord d'air [M N14NX]."""
    p, q = (lambda r: np.array([BOUD_BAS[0] + r * (BOUD_HAUT[0] - BOUD_BAS[0]), 0])), (lambda r: np.array([BOUD_BAS[1] + r * (BOUD_HAUT[1] - BOUD_BAS[1]), 0]))
    def rang(r, t): yl, yk = p(r)[0], q(r)[0]; a = np.array([yl, float(ba_derive(yl))]); return a + np.asarray(t)[:, None] * (np.array([yk, float(BOUDIN_AR(yk))]) - a)
    t = serre(lambda t: (lambda s: np.c_[x_derive(s[:, 0], s[:, 1]) * (t > 0), s])(rang(.5, t)), 5.7, 1.0); L = [rang(r, t) for r in (0, .035, .12, .23, .34, .45, .56, .67, .78, .89, .96, 1.0)]; b = BOUT_BAS[::-1]; g = np.r_[0, np.cumsum(np.linalg.norm(np.diff(b, axis=0), axis=1))]; g /= g[-1]; L[0] = np.stack([np.interp(t, g, b[:, 0]), np.interp(t, g, b[:, 1])], 1); G, N = tour_nez(L); z = boudin(G, N=N)
    u, v = np.array([1, -1.0626]) / math.hypot(1, 1.0626), np.array([-1.0626, -1]) / math.hypot(1, 1.0626)      # le long du bord d'attaque ; d'équerre, vers l'arrière
    for y0, l, e in ((48.45, 1.85, 2.85), (94.0, 1.85, 1.95)): o = np.array([y0, float(ba_derive(y0))]); s = e * serre(lambda t: (lambda s: np.c_[x_derive(s[:, 0], s[:, 1]) * (t > 0), s])(o + e * np.asarray(t)[:, None] * v), 6.5, 1.1); G, N = tour_nez([o + w * u + s[:, None] * v for w in (0, l)]); z = z + boudin(G + .06 * N, "degivreur", h=.012, b=.015, e=.02, N=N)
    y, a = 51.8, -315.65; return z + revolution([(-.03, .47), (.02, .46), (.075, .33), (.10, .23), (.095, .16), (.06, .13), (.06, 0)], 18, "degivreur", seuil=60, fins=["degivreur"] * 4 + ["caoutchouc_noir", "gris_boitier"]).T(repere(sur_derive(y, a, .06), nor_derive(y, a), (0, 0, 1)))


T_BAS, T_HAUT = serre(_profil(60.0, -1, float(corde_boudin(60.0))), 5.5, .55), serre(_profil(60.0, 1, float(corde_haut(60.0))), 5.5, .55)      # colonnes du boudin du plan, du bord d'attaque à son bord arrière


def grille_boudin(xi, xe, k):
    """grille du boudin du plan : xi(t dessous, t dessus) abscisse du bout intérieur par colonne, xe du bout extérieur, k place des rangs entre les deux."""
    tb, th = T_BAS[::-1], T_HAUT[1:]; c = np.r_[-np.ones(len(tb)), np.ones(len(th))]; t = np.r_[tb, th]; k = np.asarray(k, float)[:, None]; x = xi(tb, th)[None] * (1 - k) + xe * k; a = ba_plan(x) - np.where(c > 0, corde_haut(x), corde_boudin(x)) * t; y = np.where(c > 0, y_plan(x, a, 1), y_plan(x, a, -1)); j = len(tb) - 1; y[:, j] = yba_plan(x[:, j]); return np.stack([x, y, a], -1)


X_IN = lambda t: 8.3 + 1.68 * t                                                     # bout intérieur du boudin, dessus : en biais le long du congé [M]


def bout_boudin(tb, th):
    """abscisse du bout intérieur du boudin, par colonne : dessous, il longe la lèvre du congé, tout près du fuselage [M N14NX, F-HAHF, N961PG, N960DH]."""
    d = corde_boudin(8.5) * tb; return np.r_[crete(d, -1)[0] + W_LEVRE(d) - .05, X_IN(th)]


def boudin_plan(): G = grille_boudin(bout_boudin, X_BAG, [0, .06, .15, .26, .38, .50, .62, .73, .84, .9236, .9407, 1]); return boudin(G, retour=.35, N=nor_y2(G))


def boudin_corne():
    """petit boudin de la corne de profondeur : 4,5 in de corde dessus [M 960 vu de dessus, des deux côtés, guide Daher p. 6], 5,8 dessous [M N14NX, N961PG, F-HAHF, N960DH]."""
    x = lie(X_CORNE + .03, 92, 94, 95.93)[:, None]; a0 = -361.5 - 1.6; pu, pb = face_prof(x, a0, 1), face_prof(x, a0, -1); f = FI; au, ab = a0 - np.array([2.9, 1.9, .95]), a0 - np.array([1.4, 2.8, 4.2]); y = np.concatenate([face_prof(x, au, 1), .5 * (pu + pb) + .5 * (pu - pb) * sn(f), face_prof(x, ab, -1)], 1); a = np.broadcast_to(np.r_[au, a0 + 1.6 * cs(f), ab], y.shape); G = np.stack([np.broadcast_to(x, y.shape), y, a], -1)
    h = .5 * (pu - pb); n = np.stack([0 * a, np.concatenate([np.ones((4, 3)), 1.6 * np.broadcast_to(sn(f), (4, len(f))), -np.ones((4, 3))], 1), np.concatenate([np.zeros((4, 3)), h * cs(f), np.zeros((4, 3))], 1)], -1); m = nor_y2(G, None, lambda x, a: demi_plan(x, a) * rond_bout(x, a)); n[:, :3], n[:, -3:] = m[:, :3], m[:, -3:]; n[..., 0] = -.108 * n[..., 1]; return boudin(G, h=.040, e=.16, N=unit(n), doux=True)      # bords amincis en sifflet : il se fond dans la corne, sans marche


def vis_boudins():
    """vis des boudins : 13 le long du bord arrière et une au bout du bas par face de dérive, 26 par face et par demi-plan. Rend celles de la dérive, puis celles du plan gauche."""
    y = np.array([43.65, 47.6, 51.4, 55.35, 59.25, 63.2, 67.1, 71.8, 76.9, 81.7, 86.5, 90.7, 94.2]); a = BOUDIN_AR(y) + np.r_[.30, np.full(12, .52)]; y, a = np.r_[y, 45.96], np.r_[a, -311.73]; D = [tetes(flanc_d(y, a, c, .06), "vis_doree", .37) for c in (1, -1)]
    x = 10.45 + 3.365 * np.arange(26); a, b = (ba_plan(x) - l(x) + .36 for l in (corde_haut, corde_boudin)); k = x < 99; return decal(*D), decal(rondes(face_p(x[k], a[k], 1, .06), .52, .30), rondes(face_p(x[k], b[k], -1, .06), .52, .30))


# ================================================================== cône de queue
A_CONE, A_CUL = F.A_QUEUE, -403.6                                                  # fin de la peau du fuselage ; bout du cône, en haut
A_BOUT = lambda y: A_CUL + .36 * (23.7 - np.asarray(y, float))                       # plan du bout, en biais : le bas plus en avant [M N2PD de profil]
_tab = lambda *p: S.pchip(*np.array(sorted(p), float).T)
_CT = _tab((-363.6, 26.54), (-372, 26.2), (-376, 25.95), (-380, 25.7), (-384, 25.43), (-388, 25.13), (-392, 24.82), (-396, 24.48), (-400, 24.13), (-403.6, 23.82))      # dessus, dessous, demi-largeur, hauteur du plus large, exposant du haut [M]
_CB = _tab((-363.6, 8.92), (-368, 10.10), (-373, 11.41), (-378, 12.71), (-383, 14.0), (-391.2, 16.2), (-402, 19.06), (-403.6, 19.48))
_CW = _tab((-363.6, 6.11), (-372, 4.72), (-378, 3.8), (-384, 3.0), (-390, 2.3), (-396, 1.72), (-400, 1.35), (-403.6, 1.08))
_CY = _tab((-363.6, 18.0), (-372, 18.7), (-384, 19.6), (-392, 20.0), (-403.6, 20.25))
_CN = _tab((-363.6, 2.5), (-372, 2.3), (-384, 1.92), (-394, 1.58), (-403.6, 1.3))
A_FIN = -386.3                                                                     # joint du bout de cône [M N2PD, deux photos]


def renflement(a):
    """0 à 1 : autour du joint du bout, le bas du cône s'aplatit et s'élargit, presque carré, puis s'arrondit de nouveau [M N2PD de derrière, RIAT, D-FBNV]."""
    a = np.asarray(a, float); k = np.clip(np.where(a > A_FIN, (a + 377.5) / (A_FIN + 377.5), (a + 394) / (A_FIN + 394)), 0, 1); return k * k * (1.6 - .6 * k)


def _coque(th, a):
    c, s = np.cos(th), np.sin(th); b, m = renflement(a), np.interp(-a, [363.6, 371.5, 384, 396, 404], [2.5, 2.3, 2.3, 2.2, 2.0]); n = np.where(c > 0, _CN(np.maximum(a, A_CUL)), m + (5 - m) * b); yc, yt = _CY(a), _CT(a); k = np.clip((-388 - a) / 12, 0, 1); k = k * k * (3 - 2 * k); y = np.where(c > 0, yc + (yt + .38 * k - yc) * np.abs(c) ** (2 / n), yc - (yc - _CB(a)) * np.abs(c) ** (2 / n))
    r = np.maximum(.25 * k, 1e-9); y = np.where(y > yt - r, yt - r * np.exp(-np.maximum(y - yt + r, 0) / r), y)      # derrière, le haut s'émousse : 0,7 de large au bout [M N2PD de derrière]
    q = np.stack([(_CW(a) + .3 * b * np.sqrt(np.maximum(-c, 0))) * np.sign(s) * np.abs(s) ** (2 / n), y, a], -1); k = np.clip((A_CONE - a) / 7.0, 0, 1); k = (k * k * (3 - 2 * k))[..., None]; return np.where(k <= 0, S.point(th, a), np.where(k < 1, (1 - k) * S.point(th, a) + k * q, q))


_TA = np.unique(np.r_[np.arange(-404.0, -396, 1.0), np.arange(-396.0, -335.9, .5), A_FIN]); _TT = np.linspace(0, np.pi, 241); _TP = _coque(*np.broadcast_arrays(_TT[None], np.maximum(_TA, A_CUL)[:, None])); _TP[..., 2] = _TA[:, None]      # table de la moitié gauche


def coque(th, a, d=0.0):
    """surface du fuselage arrière (a < -336), prolongée par le cône de queue mesuré ; th = 0 en haut, + à gauche ; d : hauteur au-dessus de la peau."""
    th, a = np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)); g = np.where(th < 0, -1.0, 1.0)

    def f(th, a):
        i = np.clip(np.searchsorted(_TA, a) - 1, 0, len(_TA) - 2); u = ((a - _TA[i]) / (_TA[i + 1] - _TA[i]))[..., None]; v = np.abs(th) / _TT[1]; j = np.clip(v.astype(int), 0, len(_TT) - 2); v = (v - j)[..., None]
        return ((1 - u) * ((1 - v) * _TP[i, j] + v * _TP[i, j + 1]) + u * ((1 - v) * _TP[i + 1, j] + v * _TP[i + 1, j + 1])) * np.stack([np.where(th < 0, -1.0, 1.0), np.ones(np.shape(a)), np.ones(np.shape(a))], -1)
    P = f(th, a)
    if np.any(d):
        n = np.cross(f(th, a + .3) - f(th, a - .3), f(th + .02, a) - f(th - .02, a)); n /= np.maximum(np.linalg.norm(n, axis=-1), 1e-12)[..., None]; n = np.where(((P - np.stack([0 * a, _CY(np.clip(a, A_CUL, A_CONE)), a], -1)) * n).sum(-1)[..., None] < 0, -n, n); P = P + np.broadcast_to(np.asarray(d, float), a.shape)[..., None] * n
    return P


def nor_coque(th, a): n = coque(th, a, 1.0) - coque(th, a); return n / np.linalg.norm(n, axis=-1)[..., None]


# ------------------------------------------------------------------ cône
def coque_lisse(th, a):
    """la même surface, sans la table : pour les normales et les colonnes du cône."""
    th, a = np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)); P = _coque(np.abs(th), np.maximum(a, A_CUL)); P[..., 2] = a; P[..., 0] = np.where(th < 0, -P[..., 0], P[..., 0]); return P


def _section(a):
    i = int(np.clip(np.searchsorted(_TA, a) - 1, 0, len(_TA) - 2)); u = (a - _TA[i]) / (_TA[i + 1] - _TA[i]); return (1 - u) * _TP[i] + u * _TP[i + 1]


def th_y(y, a, cote=1):
    """angle du point du flanc à la hauteur y."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); return cote * np.array([np.interp(q, *(lambda s: (s[::-1, 1], _TT[::-1]))(_section(b))) for q, b in zip(y.ravel(), a.ravel())]).reshape(y.shape)


def th_x(x, a, dessous=False):
    """angle du point du dessus (ou du dessous) à l'abscisse x."""
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); o = []
    for q, b in zip(x.ravel(), a.ravel()): s = _section(b); m = int(np.argmax(s[:, 0])); t = np.interp(abs(q), s[m:][::-1, 0], _TT[m:][::-1]) if dessous else np.interp(abs(q), s[:m + 1, 0], _TT[:m + 1]); o.append(math.copysign(t, q))
    return np.array(o).reshape(x.shape)


CREUX = np.array([(-380.55, 17.6), (-380.60, 17.0), (-380.72, 16.5), (-381.05, 16.03), (-381.7, 15.72), (-382.6, 15.54), (-383.65, 15.50), (-384.7, 15.58), (-385.45, 15.76), (-385.95, 16.13), (-386.2, 16.7), (-386.22, 19.5)])      # bord de la cuvette emboutie autour des trois dernières vis du bas (a, y) [M N14NX, N2PD de derrière]


def prof_creux(y, a):
    """profondeur de la cuvette : .085 [E], aux parois douces, sans arête : le vrai cône n'y montre qu'un reflet clair [P N2PD, deux photos] ; elle s'efface en haut, derrière l'emplanture de la profondeur."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); P = np.stack([a, y], -1)[..., None, :]; A, d = CREUX[:-1], np.diff(CREUX, axis=0); t = np.clip(((P - A) * d).sum(-1) / (d * d).sum(-1), 0, 1); r = np.linalg.norm(P - A - t[..., None] * d, axis=-1).min(-1)
    m = (a < CREUX[0, 0]) & (a > CREUX[-1, 0]) & (y > np.interp(-a, -CREUX[:-1, 0], CREUX[:-1, 1])); f = lambda k: (lambda q: q * q * (3 - 2 * q))(np.clip(k, 0, 1)); return np.where(m, .085 * f(r / np.interp(-a, [380.6, 382.2, 384.4, 385.4, 386.2], [1.15, 1.25, 1.25, 1.05, .95])) * f((19.4 - y) / 1.6), 0)


def anneau_peau():
    """angles des sommets du bord arrière de la peau du fuselage (même loi que bord_transversal, dans pieces_fus_peau.py) : le cône part exactement de ces points, sans fissure."""
    j = float(S.theta_y(F.JOINT_BAS["AR"][-1][1], A_CONE, 1)); r = float(T.demi(A_CONE)) / math.pi; t = [np.linspace(p, q, max(1, math.ceil((q - p) * r * 1.25 / .9)) + 1) for p, q in ((0, j), (j, math.pi))]; t = np.r_[t[0], t[1][1:]]; return np.r_[-t[::-1], t[1:]]


def surf_cone(th, a):
    """surface du cône, cuvette comprise."""
    P = coque_lisse(th, a); d = prof_creux(P[..., 1], P[..., 2]); return P if not np.any(d) else P - d[..., None] * nor_s(coque_lisse, *np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)), .012, .12, P - np.stack([0 * d, _CY(np.clip(P[..., 2], A_CUL, A_CONE)), P[..., 2]], -1))


def nor_cone(th, a):
    th, a = np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)); P = surf_cone(th, a); N = nor_s(surf_cone, np.clip(th, -np.pi + .012, np.pi - .012), a, .012, .12, P - np.stack([0 * a, _CY(np.clip(a, A_CUL, A_CONE)), a], -1)); m = (np.abs(th) < 1e-9) | (np.abs(th) > np.pi - 1e-6); N[..., 0] = np.where(m, 0, N[..., 0]); return unit(N)


def colonnes_cone(a, n=None):
    """angles des n + 1 colonnes de la moitié gauche du cône à l'abscisse a : elles tournent toutes d'à peu près autant et se serrent sur la hauteur de la cuvette."""
    t = np.linspace(0, np.pi, 1441); P = coque_lisse(t, np.full(t.shape, a)); d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); u = d / l[:, None]; w = np.degrees(np.arccos(np.clip((u[1:] * u[:-1]).sum(1), -1, 1))); w = .5 * (np.r_[w[0], w] + np.r_[w, w[-1]]); y = .5 * (P[1:, 1] + P[:-1, 1]); b = np.exp(-((y - np.interp(-a, [376, 380.6, 383.5, 386.2], [17.6, 17.3, 16.9, 17.2])) / 1.15) ** 2) * (t[1:] > 1.5) * l; C = np.r_[0, np.cumsum(np.hypot(w / 6.4, l / 2.6) + 4.0 * b / b.sum())]; return C[-1] if n is None else np.interp(np.linspace(0, C[-1], n + 1), C, t)


def cone():
    """coque en composite, du dernier cadre du fuselage au bout coupé en biais, aux bords arrondis ; cuvette douce autour des vis, sous l'emplanture. Son premier rang est exactement le bord arrière de la peau."""
    a, z = np.array([(A_CONE, 3), (-365.4, 3), (-367.5, 3), (-370.0, 3), (-373.0, 3), (-376.2, 3), (-379.4, 3), (-380.8, 1), (-381.6, 1), (-382.4, 3), (-383.3, 1), (-384.2, 1), (-385.0, 1), (-385.65, 1), (A_FIN, 3), (-388.6, 3), (-391.4, 3), (-394, 3)]).T      # rangs, et leur portée : 1, la cuvette seule ; 3, le tour complet
    n = int(np.ceil(max(colonnes_cone(v) for v in (A_CONE, -372.0, -383.2, -394.0)))); h = np.array([colonnes_cone(v, n) for v in a]); th = np.concatenate([-h[:, ::-1], h[:, 1:]], 1); P = surf_cone(th, a[:, None]); N = nor_cone(th, np.broadcast_to(a[:, None], th.shape)); e, C, r = th[-1], np.array([0, 20.25]), .24

    def bout(z):
        """points de la coque à la distance z devant le plan du bout."""
        u = np.full(len(e), -402.5)
        for _ in range(30): u = .5 * u + .5 * (A_BOUT(coque_lisse(e, u)[:, 1]) + z)
        return coque_lisse(e, u)

    def rentre(q, z, d): v = q[:, :2] - C; q = q.copy(); q[:, :2] -= v * (d / np.linalg.norm(v, axis=1))[:, None]; q[:, 2] = A_BOUT(q[:, 1]) + z; return q
    q = bout(r); nb = np.array([0, -.36, -1.0]) / math.hypot(1, .36); L = [coque_lisse(e, a[-1] + (q[:, 2] - a[-1]) * t) for t in (.36, .70)] + [q]; M = [nor_cone(e, v[:, 2]) for v in L]; f = np.array([22.5, 45, 67.5, 90]); L += [rentre(bout(r * (1 - sn(g))), r * (1 - sn(g)), r * (1 - cs(g))) for g in f]; M += [unit(cs(g) * M[2] + sn(g) * nb) for g in f]; P, N = np.concatenate([P, np.array(L)]), np.concatenate([N, np.array(M)]); P[:, -1] = P[:, 0]; N[:, -1] = N[:, 0]; note(P, N)
    tz = anneau_peau(); Z = S.point(tz, A_CONE); Z[-1] = Z[0]; note(Z, nor_cone(tz, np.full(len(tz), A_CONE))); s = arc(Z[None], 1)[0]; s -= s[len(Z) // 2]
    z = np.r_[z, np.full(len(P) - len(z), 3)]; y = np.abs(P[10, :, 1] - 17.3); k = np.where((y < 2.35) & (np.abs(P[10, :, 0]) > .5) & (P[10, :, 1] < 19.6), 1, 3); L = arc(P, 1); L -= L[:, n:n + 1]
    return tresse(P[1:], np.stack([L, -P[..., 2]], -1)[1:], [np.where(z[1:] >= i)[0] for i in k], EXT, (Z, np.c_[s, -Z[:, 2]])) + bouche(P[-1, :-1], EXT)


# ================================================================== emplanture du plan horizontal
def crete(t, c):
    """ligne où la face c du plan (1 dessus, -1 dessous) rencontre la coque, à la distance t derrière le bord d'attaque : x, y, a."""
    t = np.asarray(t, float); x = np.full(t.shape, 7.0)
    for _ in range(40): a = ba_plan(x) - t; x = .5 * x + .5 * coque(th_y(y_plan(x, a, c), a), a)[..., 0]
    a = ba_plan(x) - t; return x, y_plan(x, a, c), a


def arete_coin(u):
    """arête du coin entre coque et plan, à la distance u derrière le bord d'attaque, comptée < 0 dessus et > 0 dessous."""
    u = np.asarray(u, float); X = [np.stack(crete(np.abs(u), k), 1) for k in (1, -1)]; return np.where(u[:, None] < 0, *X)


_BOUT = []


def _glisse(u):
    """part (0 à 1) du glissement qui amène les lignes de l'emplanture dans le plan du joint avant du cône : rien au nez, tout au droit du joint, rien loin derrière."""
    v = np.abs(u); e = np.clip(np.where(v < 12.4, (v - 7) / 5.4, (17.4 - v) / 5), 0, 1); return e * e * (3 - 2 * e)


def coin(u):
    """repères du coin entre coque et plan le long de l'emplanture. u : distance derrière le bord d'attaque, comptée < 0 dessus et > 0 dessous.
    Rend f(w, d) -> point de la coque à la distance w de l'arête et à la hauteur d ; p(w, d) -> point du plan ; C, arête ; N, fond.
    Tangentes et normales sont prises suivant r, racine de la distance : le profil y est lisse, même au bord d'attaque."""
    u = np.asarray(u, float); r = np.sign(u) * np.sqrt(np.abs(u)); q = lambda r: r * np.abs(r); C = arete_coin(u); x, y, a = C.T; T_ = arete_coin(q(r + .08)) - arete_coin(q(r - .08)); T_ /= np.linalg.norm(T_, axis=1)[:, None]; Nf = nor_coque(th_y(y, a), a); D = np.cross(Nf, T_); D /= np.linalg.norm(D, axis=1)[:, None]
    ac = np.minimum(a, ba_plan(x) - 3.0); G = np.stack([x, milieu_plan(x, ac), ac], 1); D = np.where(((C - G) * D).sum(1)[:, None] < 0, -D, D); e = _glisse(u); k = (u > 0).astype(int)
    if not _BOUT: _BOUT.append(None); _BOUT[0] = coin(np.array([-12.4, 12.4]))[5:]
    q0, d0 = _BOUT[0] or (np.zeros((2, 3)), np.zeros((2, 3))); pente = T_ / np.where(np.abs(T_[:, 2:]) < .3, 1, T_[:, 2:]); C0, D0 = C, D

    def f(w, d): w = np.broadcast_to(w, u.shape); Q = C0 + D * w[:, None] + (e * (A_JOINT - q0[k, 2] - d0[k, 2] * w))[:, None] * pente; return coque(th_y(Q[:, 1], Q[:, 2]), Q[:, 2], d)

    def p(w, d):
        xq = x + np.broadcast_to(w, u.shape); da = e * (A_JOINT - ba_plan(q0[k, 0] + np.broadcast_to(w, u.shape)) + 12.4); g = lambda r, x: np.stack([x, np.where(r < 0, y_plan(x, ba_plan(x) - r * r + da, 1), y_plan(x, ba_plan(x) - r * r + da, -1)), ba_plan(x) - r * r + da], 1); n = np.cross(g(r + .03, xq) - g(r - .03, xq), g(r, xq + .05) - g(r, xq - .05)); return g(r, xq) + n / np.linalg.norm(n, axis=1)[:, None] * np.broadcast_to(d, u.shape)[:, None]
    C = C0 + (e * (A_JOINT - q0[k, 2]))[:, None] * pente; return f, p, C, Nf, D, C0, D0      # les lignes glissent le long du plan et de la coque : toutes finissent ensemble dans le plan du joint, sans être coupées


def concave(A, C, B_, n):
    """n points d'un congé (Bézier) de A vers B_, tangent aux deux faces du coin C (extrémités exclues)."""
    k = np.linspace(0, 1, n + 2)[1:-1, None, None]; return list((1 - k) ** 2 * A + 2 * k * (1 - k) * C + k ** 2 * B_)


A_JOINT = -365.3                                                                   # joint entre le fuselage et le cône [M N14NX]
_UC = np.r_[-12.38, -11.5, -10.84, -9.74, -8.12, -6.5, -4.9, -3.55, -3.04, -2.84, -2.47, -1.82, -1.21, -.88, -.63, -.42, -.32, -.25, -.17, -.13, -.10, -.07, -.05, -.03, -.013, -.005, 0, .006, .02, .05, .09, .15, .23, .33, .46, .72, 1.13, 1.77, 3.1, 4.75, 6.4, 8, 9.6, 11.26, 12.38]      # rangs du collet, du dessus au dessous : serrés au nez, où il tourne de 10° au plus d'un rang à l'autre
_u = lambda *p: S.pchip(*np.array(p, float).T)                                     # courbe lisse par ces points
W_BRIDE = _u((-12.4, 1.85), (-8.3, 1.96), (-4.6, 2.08), (-2, 2.16), (-1, 2.26), (0, 2.5), (.4, 2.6), (1, 2.6), (2, 2.5), (4, 2.35), (8, 1.95), (12.4, 1.55))      # largeur de la bride sur la coque [M]
W_CONGE = _u((-12.4, .19), (-10.7, .34), (-8.3, .62), (-6.3, .84), (-4.6, 1.0), (-1, 1.15), (0, 1.3), (.4, 1.25), (1, 1.0), (2, .8), (4, .6), (8, .48), (10.7, .33), (12.4, .19))      # départ du congé [M]
W_LEVRE = _u((-12.4, .27), (-10.7, .54), (-8.5, 1.24), (-6.5, 2.04), (-4.7, 2.82), (-3.07, 3.25), (-2, 2.8), (-1, 1.95), (-.4, 1.2), (0, .80), (.4, .78), (1, .75), (2, .70), (3.07, .66), (4.7, .62), (6.5, .56), (8.5, .50), (10.7, .40), (12.4, .27))      # lèvre sur le plan : dessous, elle serre le fuselage, presque droite [M N14NX, F-HAHF, N961PG, N960DH] ; [E dessus]


# ------------------------------------------------------------------ emplanture
def grille_collet(u):
    """profil du congé en travers, pour chaque u : bride, congé concave, lèvre ; et ses normales là où elles sont connues d'avance."""
    f, p, C, Nf, D = coin(u)[:5]; wf, tf, wl = W_BRIDE(u), W_CONGE(u), W_LEVRE(u); wp = np.maximum(wl - .32, .45 * wl); m = np.clip((np.abs(u) - 8.4) / 4, 0, 1); m = m * m * (3 - 2 * m); hb, hl = .055 - .035 * m, .10 - .075 * m; A, Bp = f(tf, hb), p(wp, hl); K = C + (hb * 1.1)[:, None] * Nf; k = np.array([.18, .38, .60, .81]); wm = .5 * (wf + tf)
    G = np.stack([f(wf, -.03), f(wf - .014, hb - .015), f(wf - .060, hb), f(wm, hb), A] + [(1 - q) ** 2 * A + 2 * q * (1 - q) * K + q ** 2 * Bp for q in k] + [Bp, p(wl - .08, hl), p(wl - .014, .72 * hl), p(wl, -.03)], 1); nf = [unit(f(w, .9) - f(w, .1)) for w in (wf - .014, wf - .060, wm, tf)]; np_ = [unit(p(w, .9) - p(w, .1)) for w in (wp, wl - .08, wl - .014)]; dk = [2 * (1 - q) * (K - A) + 2 * q * (Bp - K) for q in k]
    return G, C, Nf, D, nf, np_, dk


def collet():
    """congé d'emplanture gauche : bride vissée sur la coque, congé concave, lèvre arrondie sur le plan ; il contourne le bord d'attaque. Dessous ouvert, noyé."""
    r = np.linspace(-1, 1, 421) * math.sqrt(12.38); q = lambda r: r * np.abs(r); g = grille_collet(q(r))[0]; c = np.zeros(420)
    for j, ang in ((2, 9.0), (7, 8.0), (10, 11.0)): d = np.diff(g[:, j], axis=0); l = np.linalg.norm(d, axis=1); v = d / np.maximum(l, 1e-9)[:, None]; w = np.degrees(np.arccos(np.clip((v[1:] * v[:-1]).sum(1), -1, 1))); w = np.convolve(np.pad(.5 * (np.r_[w[0], w] + np.r_[w, w[-1]]), 3, mode="edge"), np.ones(7) / 7, "valid"); c = np.maximum(c, np.hypot(w / ang, l / 2.3))
    c = np.r_[0, np.cumsum(c)]; m = int(np.ceil(c[-1])); r = np.interp(np.linspace(0, c[-1], m + 1), c, r); r[np.argmin(np.abs(r))] = 0.0; u = q(r); G, C, Nf, D, nf, np_, dk = grille_collet(u); e = .02; du = (grille_collet(np.clip(q(r + e), -12.38, 12.38))[0] - grille_collet(np.clip(q(r - e), -12.38, 12.38))[0]); N = np.full(G.shape, np.nan); N[:, 1] = unit(nf[0] + .8 * D); N[:, 2:5] = np.stack(nf[1:], 1)
    for i in range(4): n = unit(np.cross(dk[i], du[:, 5 + i])); N[:, 5 + i] = np.where(((nf[3] + np_[0]) * n).sum(1)[:, None] < 0, -n, n)
    N[:, 9], N[:, 10] = np_[0], np_[1]; t = unit(G[:, 11] - G[:, 9]); N[:, 11] = unit(np_[2] + .8 * unit(t - (t * np_[2]).sum(1)[:, None] * np_[2])); O = C - .12 * Nf
    note(G, N); return nappe(G, EXT, ref=4) + bouche(np.vstack([G[0], O[:1]]), NOIR) + bouche(np.vstack([G[-1], O[-1:]]), NOIR)      # les bouts, sombres, sont la fente du joint [M N2PD]


J_CONE = _u((12.4, .19), (15, .175), (24.6, .17), (26.2, .11), (27.1, .03)); J_PLAN = _u((12.4, .27), (13.4, .23), (15, .20), (24.6, .19), (26.2, .12), (27.1, .03))      # joint noir entre le cône et le plan : largeurs sur l'un et sur l'autre ; il prolonge le congé, sans marche, et s'éteint au bout [M N14NX, N2PD de derrière et de profil]


def joint_cone(s):
    """joint de caoutchouc entre le cône et le plan (s = -1 dessus, 1 dessous) : cordon lissé en creux, large d'un tiers de pouce, qui part du bout même du congé, suit toute l'emplanture et s'efface au bord de fuite. Dessous ouvert, noyé."""
    u = lie(12.42, 12.9, 13.5, 14.3, 15.3, 16.5, 17.8, 19.2, 20.6, 22, 23.3, 24.5, 25.5, 26.3, 26.8, 27.1); f, p, C, Nf, D = coin(s * u)[:5]; a, b = J_CONE(u), J_PLAN(u); h = np.interp(u, [12.4, 24.6, 27.1], [.024, .024, .008]); A, B_ = f(a, h), p(b, h); G = np.stack([f(a + .012, -.03), A] + concave(A, C, B_, 2) + [B_, p(b + .012, -.03)], 1); O = C - .12 * Nf
    return nappe(G, "joint_caoutchouc", ref=2) + somme([bouche(np.vstack([G[i], O[i][None]]), "joint_caoutchouc") for i in (0, -1)])


# ================================================================== pied de dérive, tablier sous la direction
def pied_derive(a):
    """rencontre du flanc de la dérive et du toit : x, y."""
    a = np.asarray(a, float); y = np.full(a.shape, 29.0)
    for _ in range(12): x = x_derive(y, a); y = S.toit(x, a)[:, 1]
    return x, y


def joint_pied():
    """joint noir au pied de la dérive, à gauche. Dessous ouvert, noyé."""
    a = np.r_[-302.15, np.linspace(-304, -341, 11), -343.6]; x, y = pied_derive(a); h = np.interp(-a, [302.1, 306, 335, 343.8], [.22, .46, .42, .24]); F1, F2, F3 = sur_derive(y + h, a, -.03), sur_derive(y + h - .02, a, .035), sur_derive(y + .35 * h, a, .10); R1, R2 = S.toit(x + .12 + .45 * h, a, .03), S.toit(x + .14 + .45 * h, a, -.03); G = np.stack([F1, F2, F3, R1, R2], 1); return nappe(G, "joint_noir", ref=2) + bouche(G[0], "joint_noir") + bouche(G[-1], "joint_noir")


def bouchons_pied():
    """obturateur rond et petit trou de purge au pied de la dérive, à gauche [M N14NX]."""
    return somme([revolution([(-.05, r), (.018, r), (.03, r - .035), (.03, .72 * r), (.012, .64 * r), (.012, 0)] if n > 12 else [(-.04, r), (.012, r - .01), (.012, 0)], n, "caoutchouc_noir").T(repere(tuple(sur_derive(y, a)), tuple(nor_derive(y, a)), (0, 0, 1))) for y, a, r, n in ((31.32, -339.9, .44, 20), (29.35, -341.08, .09, 8))])


Y_TAB = lambda a: 28.20 + (np.asarray(a, float) + 343.3) * .0517                    # dessus du tablier : droit d'un bout à l'autre, un demi-pouce de jour sous le bord de la gouverne [M N14NX, F-HAHF]


def tablier():
    """tablier en relief sous la gouverne de direction : flancs droits, effilé vers l'arrière, bout étroit aux coins arrondis."""
    a = lie(-344.25, -344.32, -348, -352, -356, -360, -364, -367.0, -367.45, -367.75, -367.93, -368.0); w = np.interp(-a, [345, 350, 356, 362, 367, 367.45, 367.75, 367.93, 368.0], [2.3, 2.1, 1.68, 1.27, .93, .89, .80, .69, .62]); y = Y_TAB(a) - np.where(a > -344.4, .14, 0); e = np.where((a > -344.3) | (a < -367.97), .07, 0); P = []      # bout à a = -368 et largeurs [M cinq photos] ; devant, contre le pied de la dérive, le dessus s'abaisse un peu : passage du bas de la gouverne braquée à fond [M N14NX]
    for a_, w_, y_, e_ in zip(a, w, y, e):
        b = w_ + .16; yb = float(coque(th_x(b, a_), a_)[1]) - .12; g = np.array([(b, yb), (w_ + .03, y_ - .10 - e_), (w_ - .02 - e_ * .5, y_ - .02 - e_), (w_ - .11 - e_, y_ - e_), (w_ * .5, y_ + .02 - e_), (0, y_ + .03 - e_)]); P.append(np.array([(x, y2, a_) for x, y2 in g] + [(-x, y2, a_) for x, y2 in g[:-1][::-1]]))
    P = np.array(P); return nappe(P, EXT, ref=5, V=-P[:, 0, 2]) + echelle(P[:, 0], P[:, -1], NOIR) + bouche(P[0], EXT) + bouche(P[-1], EXT)


# ================================================================== feu de queue
C_FEU = np.array([0, 20.2, -402.4]); N_FEU = np.array([0, -.17, -1.0]) / math.hypot(1, .17)      # centre de la bague et axe du feu [M N2PD de profil]


def feu():
    """feu arrière blanc, au bout biais du cône : bague de métal claire et bombée, à deux encoches de démontage, fond sombre, carte ronde en retrait : quatre petites diodes au centre, chacune dans son réflecteur, une rangée au phosphore jaune en haut et en bas, glace en dôme [M 960 vu de derrière, guide Daher p. 45 ; N2PD]. Dos ouverts, enterrés dans le cône."""
    M = repere(tuple(C_FEU), tuple(N_FEU), (0, 1, 0)); q = revolution([(-.40, .985), (.095, .985), (.140, .962), (.156, .915), (.153, .850), (.125, .800), (-.03, .790)], 56, "alu_brosse", seuil=70) + revolution([(-.03, .790), (.04, .70), (.04, .665)], 40, "phare_fond", seuil=20) + revolution([(.04, .665), (.085, .66), (.095, .65), (.095, 0)], 40, "phare_platine", seuil=30)      # bague, fond sombre, carte ronde

    def bloc(x, y, lx, ly, z, fin, zb=.08, c=0.0):
        """boîtier sans dessous, x vers le haut, y en travers."""
        s = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]) * .5; R = np.stack([np.c_[x + (lx - 2 * d) * s[:, 0], y + (ly - 2 * d) * s[:, 1], np.full(5, w)] for d, w in (((0, zb), (0, z - c), (c, z)) if c else ((0, zb), (0, z)))]); return nappe(R, fin) + nappe(np.stack([R[-1][[0, 1]], R[-1][[3, 2]]]), fin)
    puce = lambda x, y, l, z: nappe(np.array([[(x - l / 2, y - l / 2, z), (x - l / 2, y + l / 2, z)], [(x + l / 2, y - l / 2, z), (x + l / 2, y + l / 2, z)]]), "diode_blanche"); cuve = lambda x, y, r, z: revolution([(z, r), (z + .035, r + .018), (z + .035, r + .027), (z - .02, r + .027)], 12, "phare_optique", seuil=40).T(tra(x, y, 0))      # puce tournée vers l'arrière par construction ; son petit réflecteur rond
    e = Piece()
    for i in (-1, 1):                                                              # feu de position : quatre diodes au centre (abaissé de .045 : y moyen à moins de .24 de 19,999, l'export les reconnaît ainsi) ; de chaque côté, un petit bloc noir et la platine de la glace
        for j in (-1, 1): q = q + cuve(i * .070 - .045, j * .070, .036, .10); e = e + puce(i * .070 - .045, j * .070, .046, .108)
        q = q + bloc(0, i * .330, .20, .15, .155, "noir_brillant", c=.02) + bloc(0, i * .870, .105, .075, .162, "noir_satin", .08)
    for x, n in ((.440, 6), (-.500, 5)):                                           # éclats : une rangée de diodes au phosphore jaune sous sa réglette réfléchissante, en haut et en bas
        l = .102 * n; q = q + bloc(x, 0, .105, l + .02, .135, "phare_diode", c=.012) + bloc(x + math.copysign(.085, x), 0, .030, l + .03, .20, "phare_optique", c=.01)
        for k in range(n): e = e + puce(x, (k - (n - 1) / 2) * .102, .058, .140)
    g = revolution([(1.02, 0)] + [(.20 + .82 * sn(a), .775 * cs(a)) for a in (78, 66, 54, 42, 30, 18, 8, 0)] + [(.02, .775)], 40, "verre_feu", seuil=80); return q.T(M), g.T(M), decal(e.T(M))


# ================================================================== petites pièces : outils
class Sur:
    """maillage visé par des rayons : place et normale exactes des vis, des ferrures, des bandes et des pastilles."""

    def __init__(self, *p): p = somme(p); self.b = BVHTree.FromPolygons([Vector(v) for v in p.v], p.f)

    def vise(self, O, D):
        O = np.atleast_2d(np.asarray(O, float)); D = np.broadcast_to(np.asarray(D, float), O.shape); P, N = [], []
        for o, d in zip(O, D):
            r = self.b.ray_cast(Vector(o), Vector(d)); assert r[0] is not None, ("rayon perdu", tuple(o), tuple(d)); n = np.array(r[1]); P.append(np.array(r[0])); N.append(n if n @ d < 0 else -n)
        return np.array(P), np.array(N)

    def flanc(self, y, a, cote=1): y, a = np.broadcast_arrays(np.atleast_1d(np.asarray(y, float)), np.asarray(a, float)); return self.vise(np.stack([np.full(y.shape, 60.0 * cote), y, a], 1), (-cote, 0, 0))
    def haut(self, x, a, s=1): x, a = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.asarray(a, float)); return self.vise(np.stack([x, np.full(x.shape, 160.0 * s), a], 1), (0, -s, 0))      # s = 1 : vu de dessus ; -1 : vu de dessous

    def dessous(self, q, n, l=.22):
        """hauteur, comptée depuis q suivant n, de la première face à peu près d'équerre avec n, cherchée de +l à -l ; None s'il n'y en a pas."""
        o, k = q + l * n, 2 * l; v = Vector(-n)
        while k > 0:
            r = self.b.ray_cast(Vector(o), v, k)
            if r[0] is None: return None
            if abs(np.asarray(r[1]) @ n) > .5: return float((np.asarray(r[0]) - q) @ n)
            k -= r[3] + 1e-3; o = o - (r[3] + 1e-3) * n


def plaque(C, w0, w1, f, fin, r=.04, n=2, dos=True, fin_haut=None, appui=0, face=None):
    """plaque à bord arrondi : contour C dans (u, v), entre les hauteurs w0 et w1 ; f(u, v, w) -> points de H ; dos=False : dessous à arête vive, noyé ; appui : bande plate le long du bord, qui garde le lissage de la face."""
    C = np.asarray(C, float); s = (C[:, 0] * np.roll(C[:, 1], -1) - C[:, 1] * np.roll(C[:, 0], -1)).sum(); C = C if s > 0 else C[::-1]; e = np.roll(C, -1, 0) - C; e /= np.linalg.norm(e, axis=1)[:, None]; q = np.stack([e[:, 1], -e[:, 0]], 1); p = np.roll(q, 1, 0); m = (p + q) / np.maximum(1 + (p * q).sum(1), .4)[:, None]; t = np.linspace(0, 90, n + 1)
    A = ([(r * (1 - sn(a)), w0 + r * (1 - cs(a))) for a in t] if dos else [(0, w0)]) + [(r * (1 - cs(a)), w1 - r * (1 - sn(a))) for a in t]
    if appui: A = ([(r + appui, w0)] if dos else []) + A + [(r + appui, w1)]
    G = np.stack([f(*(C - d * m).T, np.full(len(C), w)) for d, w in A]); G = np.concatenate([G, G[:, :1]], 1); return nappe(G, fin) + (bouche(G[-1, :-1], fin_haut or fin) if face is None else face(C - A[-1][0] * m)) + bouche(G[0, :-1], fin)


def garnit(C, f, fin, pas=1.1, n=None):
    """face courbe de contour C (u, v), maillée avec des points intérieurs au pas voulu : aucune longue diagonale ne sort de la surface f(u, v)."""
    from mathutils.geometry import delaunay_2d_cdt
    C = np.asarray(C, float); lo, hi = C.min(0), C.max(0); G = np.stack(np.meshgrid(*[np.linspace(a, b, max(2, int(np.ceil((b - a) / pas)) + 1))[1:-1] if b - a > pas else np.array([.5 * (a + b)]) for a, b in zip(lo, hi)], indexing="ij"), -1).reshape(-1, 2); d = C - np.roll(C, 1, 0); g = []
    for q in G:
        t = np.clip(((q - C) * -d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1); l = np.linalg.norm(q - C + t[:, None] * d, axis=1).min(); w = np.roll(C, 1, 0); k = (C[:, 1] > q[1]) != (w[:, 1] > q[1]); x = C[k, 0] + (q[1] - C[k, 1]) / (w[k, 1] - C[k, 1]) * (w[k, 0] - C[k, 0]); g += [q] if l > .12 and (x > q[0]).sum() % 2 else []
    P = np.vstack([C, np.array(g).reshape(-1, 2)]); m = len(C); V, _, T_, *_ = delaunay_2d_cdt([Vector(tuple(p)) for p in P.tolist()], [(i, (i + 1) % m) for i in range(m)], [], 1, 1e-7); V = np.array([tuple(v) for v in V]); X = f(V[:, 0], V[:, 1])
    if n is not None: note(X, n(V[:, 0], V[:, 1]))
    return Piece().ajoute(X, [tuple(t) for t in T_], [[V[i] + _dec_ for i in t] for t in T_ for _dec_ in (0,)] if False else (lambda D: [[V[i] + D for i in t] for t in T_])(dec()), fin)


def cordon(L, A, B, NA, NB, s, fin=EXT, bombe=False, h=.010, noie=.03):
    """congé le long du coin L entre deux faces : A et B, directions unitaires le long des faces en s'éloignant du coin ; NA, NB, leurs normales ; s, largeur (par point) ; h, hauteur de la lèvre sur la face A ; noie, profondeur de la base sous les deux faces ; bouts fermés, dessous ouvert, noyé."""
    L, A, B, NA, NB = (np.broadcast_to(np.asarray(q, float), np.shape(L)) for q in (L, A, B, NA, NB)); k = np.linspace(0, 1, 5)[1:-1, None, None]; s = np.broadcast_to(np.asarray(s, float).reshape(-1, 1), (len(L), 1)); a, b = L + s * A, L + s * B
    m = [L + s * (cs(t) * A + sn(t) * B) for t in (0, 30, 60, 90)] if bombe else [a + h * NA] + [(1 - q) ** 2 * (a + h * NA) + 2 * q * (1 - q) * (L + .04 * s * (A + B)) + q ** 2 * (b + .010 * NB) for q in k] + [b + .010 * NB]
    G = np.stack([a - noie * NA] + m + [b - noie * NB], 1); O = L - (noie + .01) * (NA + NB); return nappe(G, fin, ref=len(m) // 2) + somme([bouche(np.vstack([G[i], O[i][None]]), fin) for i in (0, -1)])


def repete(v, PN, X=(0, 0, 1), h=0.0, tourne=37.0):
    """répète la pièce v aux points PN = (P, N), chaque fois tournée un peu plus : les empreintes des vraies vis n'ont pas toutes la même orientation."""
    return somme([v.T(repere(tuple(p + h * n), tuple(n), tuple(X)) @ rot("Z", tourne * i)) for i, (p, n) in enumerate(zip(*PN))])


unit = lambda v: v / np.linalg.norm(v, axis=-1)[..., None]


# ================================================================== bandes et pastilles : joints, vis et rivets (planches TBM960_TOLE, lettres H et N, et TBM960_COUTURES, lettre U)
import rubans as RB


TETE_MM = dict(vis_doree=6.5, vis_inox=6.5, vis_peinte_4=4.5, vis_peinte_8=8.5)      # diamètre de la tête dessinée sur la planche


def decal(*ps):
    """réunit des décalcomanies : chaque face garde le sens que la pose lui a donné."""
    q = somme(ps); q.sens = True; return q


def miroir(p): return decal(p.T(np.diag([-1.0, 1, 1, 1])))


def filet(PN, bande="joint_tole", k=1.0, ferme=False, leve=.006, cols=1):
    """bande de tôlerie le long de la ligne PN = (points, normales) ; k agrandit ou affine le motif, en long comme en travers ; cols = 2 : une arête suit la ligne, pour un joint entre deux pièces."""
    P, N = (np.asarray(q, float) for q in PN); q = RB.ruban(P / k, N, bande, section=RB.plat(RB.B[bande]["haut_mm"] * RB.MM, cols) if cols > 1 else None, ferme=ferme, leve=leve / k); q.v = q.v * k; return decal(q)


_PEAU = [None]                                                                     # faces sur lesquelles tetes() assied ses pastilles (voir pieces)


def colle(q, sur, leve=.010, mini=.008):
    """pose une bande sur les vraies faces de sur : ses sommets suivent la tôle, puis une face qu'une arête traverserait monte juste assez, contrôlée en treize points. Hors de ces faces, la bande garde sa surface calculée."""
    V = np.asarray(q.v, float); _, i0, u = np.unique(np.round(V, 4), axis=0, return_index=True, return_inverse=True); u = u.reshape(-1); X = V[i0].copy(); N = np.zeros_like(X); F = [u[list(f)] for f in q.f]
    for f in F: p = X[f]; np.add.at(N, f, np.cross(p[2] - p[0], p[-1] - p[1] if len(f) > 3 else p[1] - p[2]) * (1 if len(f) > 3 else -1))
    N = unit(N)
    for i in range(len(X)):
        h = sur.dessous(X[i], N[i]); X[i] += (0 if h is None else h + leve) * N[i]
    for _ in range(4):
        H = np.zeros(len(X))
        for f in F:
            p, n = X[f], N[f]; m, w = p.mean(0), n.mean(0); h = [sur.dessous(c, unit(w)) for c, w in [(m, w)] + [(z * (.5 * (p[k] + p[k - 1])) + (1 - z) * m, z * .5 * (n[k] + n[k - 1]) + (1 - z) * w) for k in range(len(f)) for z in (1.0, .5)] + [(.82 * p[k] + .18 * m, .82 * n[k] + .18 * w) for k in range(len(f))]]; h = [v for v in h if v is not None and abs(v) < .1]
            if h: H[f] = np.maximum(H[f], np.clip(max(h) + mini, 0, .05))
        if H.max() < 1e-4: break
        X += H[:, None] * N
    q.v = X[u]; return decal(q)


def assoit(p, n, x, y, c):
    """assied une pastille de demi-côté c sur _PEAU : elle reste plane, prend la pente des faces et se place au ras de la plus haute."""
    s = _PEAU[0]; h = s.dessous(p, n) if s else None
    if h is None: return p, n, x, y
    p = p + h * n; c = .72 * c; H = [s.dessous(p + c * (i * x + j * y), n) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    if all(v is not None and abs(v) < .06 for v in H): n = unit(n - (H[1] + H[2] - H[0] - H[3]) / (4 * c) * x - (H[2] + H[3] - H[0] - H[1]) / (4 * c) * y); x = unit(x - (x @ n) * n); y = np.cross(n, x)
    H = [s.dessous(p + c * (i * x + j * y), n) for i, j in ((-1, 0), (1, 0), (0, 1), (0, -1), (-1, -1), (1, -1), (1, 1), (-1, 1))]; return p + min(max([0.0] + [v for v in H if v is not None]), .03) * n, n, x, y


def tetes(PN, bande="vis_doree", d=None, leve=.004, tour=0.0, siege=None):
    """têtes de vis en décalcomanies, deux triangles pièce, aux points PN = (points, normales) ; d : diamètre de la tête, en pouces (celui de la planche par défaut) ; siege : diamètre de la rondelle qui la porte. Comme sur l'avion, deux empreintes voisines n'ont pas la même orientation."""
    P, N = (np.atleast_2d(np.asarray(q, float)) for q in PN); N = unit(np.broadcast_to(N, P.shape)); b = RB.B[bande]; k = 1.0 if d is None else d * 25.4 / TETE_MM[bande]; c = .5 * b["haut_mm"] / 25.4 * k; du = .5 * b["haut_mm"] / b["tuile_mm"]; V, Fa, UV = [], [], []
    for i, (p, n) in enumerate(zip(P, N)):
        x = np.array([0, 0, 1.0]) if abs(n[2]) < .9 else np.array([1.0, 0, 0]); x = unit(x - (x @ n) * n); p, n, x, y = assoit(p, n, x, np.cross(n, x), .5 * (siege or 2 * c)); t = math.radians(tour + i * 137.5); x, y = x * math.cos(t) + y * math.sin(t), y * math.cos(t) - x * math.sin(t); u = (i % b["motifs"] + .5) / b["motifs"]; o = len(V); q = p + leve * n
        V += [q - (x + y) * c, q + (x - y) * c, q + (x + y) * c, q - (x - y) * c]; Fa.append((o, o + 1, o + 2, o + 3)); UV.append([(u - du, b["v0"]), (u + du, b["v0"]), (u + du, b["v1"]), (u - du, b["v1"])])
    return decal(Piece().ajoute(np.array(V), Fa, UV, RB.FIN.get(b.get("lettre")) or "couture"))


def rondes(PN, d=.60, tete=.36, bande="vis_doree"):
    """vis à tête fraisée dans sa rondelle cuvette claire : la rondelle est une tête d'inox agrandie, dont la tête posée dessus cache l'empreinte [P N14NX]."""
    return decal(tetes(PN, "vis_inox", d, .004, siege=1.3 * d), tetes(PN, bande, tete, .0085, 20.0, 1.3 * d))


def sur_coque(th, a): return coque(th, a), nor_coque(th, a)


def sur_toit(x, a): P = S.toit(x, a); return P, unit(S.toit(x, a, 1.0) - P)


def sur_ventre(x, a): P = S.ventre(x, a); return P, unit(S.ventre(x, a, 1.0) - P)


def flanc_d(y, a, cote=1, d=0.0): return sur_derive(y, a, d, cote), nor_derive(*np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)), cote)


def face_p(x, a, c, d=0.0): return sur_plan(x, a, c, d), nor_plan(*np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)), c)


# ================================================================== quilles ventrales, porte de visite arrière
N_QUI = np.array([1, .231, .0661]) / math.sqrt(1 + .231 ** 2 + .0661 ** 2); E_QUI = .12                    # normale du plan, demi-épaisseur [M]
YB_QUI = lambda a: -22.0 - .2860 * (np.asarray(a, float) + 278.2)                  # bord inférieur [M]
X_QUI = lambda y, a: 8.2 - .231 * (np.asarray(y, float) - YB_QUI(a))                 # plan incliné de 13° [M] [R]
AV_QUI = lambda y: -274.3 + .709 * (np.asarray(y, float) + 16.5)                     # bord avant, bord arrière, joint de la partie démontable [M]
AR_QUI = lambda y: -331.0 + .5 * (.3 - np.asarray(y, float))
AJ_QUI = lambda y: -313.8 + .325 * (np.asarray(y, float) + 5.05)


def sur_quille(y, a, w=0.0): y, a, w = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float), np.asarray(w, float)); return np.stack([X_QUI(y, a), y, a], -1) + w[..., None] * N_QUI


def pied_quille(fa, w=0.0):
    """rencontre d'une face de la quille (à w du plan moyen) et du ventre ; fa : liste de a, ou de fonctions a(y). Rend y, a."""
    fa = list(fa); y = np.full(len(fa), -6.0)
    for _ in range(7): a = np.array([float(f(v)) if callable(f) else f for f, v in zip(fa, y)]); y = S.ventre(sur_quille(y, a, w)[:, 0], a)[:, 1]
    return y, np.array([float(f(v)) if callable(f) else f for f, v in zip(fa, y)])


Y_PLAT = lambda a: -13.33 - .2925 * (np.asarray(a, float) + 284.7)                  # haut de la partie plane, dehors [M N14NX, F-HAHF]
H_TRAIT = lambda a: np.interp(-np.asarray(a, float), [300, 314.4, 320, 325, 329.3], [.12, .21, .31, .40, .46])      # trait clair (petite marche) au-dessus d'elle : il s'en écarte vers l'arrière [M N14NX]
VIS_QUILLE = np.array([(-3.55, -315.7), (-2.43, -318.6), (-1.73, -321.3), (-.99, -323.9), (-.29, -326.6), (.35, -329.3)])      # six vis de la porte de visite sur le raccord de chaque quille (y, a) [M N14NX ; nombre et place : N2PD de derrière]


def raccord_quille():
    """raccord de pied, dehors : pan oblique du ventre au haut de la partie plane, coupé d'une petite marche ; il porte les vis de la porte de visite, une par rang [M N14NX, F-HAHF, N2PD de derrière] [E largeur sur le ventre]. Dos ouvert, noyé."""
    q = Piece()
    for a0, a1 in ((-273.95, -313.787), (-313.793, -330.9)):
        a = np.r_[a0, a0 - 1.4, np.linspace(a0, a1, 9)[1:-1], a1 + .25, a1] if a0 > -300 else np.r_[a0, a0 - .25, VIS_QUILLE[:, 1], a1 + .7, a1]; k = np.interp(-a, [273.95, 275.35], [.10, 1]); y, _ = pied_quille(a, E_QUI); h = au_dela(np.where(a < -330.8, -331.45, a), .9 * np.interp(-a, [273.95, 275.35, 326, 330.9], [.10, 1, 1, .15])); b = sur_quille(y - k * (y - Y_PLAT(a)), a, E_QUI); C = sur_quille(y, a, E_QUI)
        d = h - b; N = np.cross(np.gradient(b, axis=0), d); N /= np.linalg.norm(N, axis=1)[:, None]; N = np.where(((b + .5 * d - C) * N).sum(1)[:, None] < 0, -N, N); u = (H_TRAIT(a) / (y + .25 - Y_PLAT(a)))[:, None]; m = .045 * k[:, None]
        G = np.stack([h + [0, .06, 0], h + .012 * N, b + u * d + m * N, b + (u - .02) * d + .004 * N, b + .010 * N_QUI, b - .03 * N_QUI], 1); note(G[:, 1:5], np.repeat(N[:, None], 4, 1)); q = q + nappe(G, EXT, ref=2) + somme([bouche(np.vstack([G[i], C[i][None] + [-.05, .07, 0]]), EXT) for i in (0, -1)])
    return q


def quille():
    """quille gauche, en deux parties : l'arrière se démonte avec la porte de visite ; pan de raccord dehors, bourrelet à encoches dedans."""
    f = lambda a, y, w: sur_quille(y, a, w); k0 = np.linspace(0, 1, 8)[1:-1]; k1 = np.linspace(0, 1, 5)[1:-1]; y, a = pied_quille([AV_QUI] + list(-273.4 - 40.4 * k0) + [AJ_QUI] + list(-313.8 - 17.9 * k1) + [AR_QUI]); y = y + .15; j = 7; yb = -11.25; aj = lambda q: AJ_QUI(q)
    C1 = [(float(AV_QUI(y[0])), y[0])] + list(zip(a[1:j], y[1:j])) + [(float(aj(y[j])) + .001, y[j]), (float(aj(yb)) + .001, yb), (-278.2, -22.0)]; C2 = [(float(aj(y[j])) - .001, y[j])] + list(zip(a[j + 1:-1], y[j + 1:-1])) + [(float(AR_QUI(y[-1])), y[-1]), (-326.8, -8.1), (float(aj(yb)) - .001, yb)]
    q = raccord_quille()
    for C, R in ((C1, {len(C1) - 1: .18}), (C2, {len(C2) - 2: .18})): q = q + plaque(T.arrondi(C, [R.get(i, 0) for i in range(len(C))], .08), -E_QUI, E_QUI, f, EXT, r=.045, n=1, appui=.03)
    for a0, a1 in ((-273.95, -313.797), (-313.803, -325.497), (-325.503, -330.9)):
        a = np.linspace(a0, a1, max(4, int(abs(a1 - a0) / 5) + 1)); a = np.r_[a[0], a[0] - .25, a[1:-1], a[-1] + .25, a[-1]]; s = np.interp(-a, [273.95, 274.6, 330.2, 330.9], [.10, 1, 1, .10]) * .24; y, a = pied_quille(a, -E_QUI); L = sur_quille(y, a, -E_QUI); L[:, 2] = a; g = S.ventre(L[:, 0] - .3, a); A = unit(g - np.stack([L[:, 0], y, a], 1)); t = np.gradient(L, axis=0); NB = np.broadcast_to(-N_QUI, L.shape); B = np.cross(NB, unit(t)); B = np.where(B[:, 1:2] > 0, -B, B); NA = np.cross(A, unit(t)); NA = np.where(NA[:, 1:2] > 0, -NA, NA); q = q + cordon(L, A, B, NA, NB, s, EXT, True, .035, .05)
    return q


A_OUIES = (-331.9, -325.2, -318.6)                                                  # lèvre arrière des trois rangs d'ouïes [M vue arrière N2PD]


def ouies():
    """ouïes d'aération de la porte de visite arrière : six groupes de trois écopes emboîtées, embouties dans la tôle, ouvertes vers l'arrière, peintes aussi à l'intérieur, fond noir [M N2PD]. Dos ouvert, noyé."""
    u = np.array([-1, -.93, -.66, 0, .66, .93, 1]); h = .37 * (1 - np.abs(u) ** 4.2) ** .85; g = np.array([0, .42, .80, 1.0]); A = np.array([.845, .600, .330, 0, .014, .34, .34]); P = []; m = len(u); D = np.stack([-.012 + (h + .012) * q for q in g] + [np.maximum(h - .045, 0) - .012, .55 * h - .012, np.full(m, -.012)], 1)
    for a0 in A_OUIES:
        for k in range(3):
            for x0 in (2.75, -2.75): P.append((x0 + 2.05 * u[:, None] * np.ones(len(A)), a0 + .85 * k + A[None] * np.ones((m, 1)), D))
    X, Aa, Dd = (np.array([p[i] for p in P]) for i in range(3)); G = S.ventre(X, Aa, Dd); q = Piece(); fv = "ventre_ext"
    for p in G: q = q + nappe(p[:, :6], fv) + nappe(p[:, 5:], NOIR)
    return q


def au_dela(a, w, cote=1):
    """points de la peau à la distance w au-delà du pied de la quille (vers l'extérieur)."""
    a = np.asarray(a, float); y, _ = pied_quille(np.clip(a, -331.6, -273.6), E_QUI); x = X_QUI(y, np.clip(a, -331.6, -273.6)) + E_QUI; p, q = S.ventre(x, a), S.ventre(x + .3, a); c = .3 / np.linalg.norm(q - p, axis=1); return S.ventre(x + np.asarray(w, float) * c, a, .0) * [cote, 1, 1]


def vis_ventre(ql):
    """dessous arrière : vis peintes de la porte de visite (colonne du milieu, coutures avant et arrière, raccords des quilles) ; deux vis claires du dessous du cône ; deux trous de purge."""
    x = np.array([0, 0, 0, 0, 2.85, -2.85, 5.5, -5.5, 4.1, -4.1]); a = np.array([-328.9, -322.3, -316.0, -314.75, -314.75, -314.75, -314.75, -314.75, -333.3, -333.3]); v = tetes(Sur(ql).flanc(*VIS_QUILLE.T, 1), "vis_peinte_8", .30); q = decal(tetes(sur_ventre(x, a), "vis_peinte_8", .30), v, miroir(v))
    a = np.array([-365.98, A_FIN + .44]); c = tetes(sur_coque(np.full(2, np.pi), a), "vis_peinte_8", .30); return q, c, repete(revolution([(-.03, 0), (-.03, .19), (.012, .17), (.012, 0)], 12, NOIR), sur_ventre(np.array([.42, -.42]), np.array([-307.7, -307.7])))


# ================================================================== sur la dérive : antennes NAV, détecteur de givre
Y_NAV = 73.70                                                                      # plan de la lame, horizontal [M cinq photos, écart .3 in]


def antenne_nav():
    """demi-antenne NAV gauche : lame en flèche au nez renflé, bride en escalier vissée sur le flanc de la dérive, dessus et dessous. Rend la pièce, puis ses quatre vis."""
    ph = np.array([0, 38, 68, 86.0]); s = np.r_[-.03, .04, .12, .30, .60, 1 - .027 * (1 - sn(ph))][:, None]; e = np.r_[np.ones(5), cs(ph)][:, None]; af, ar = -349.25 - 2.6 * s, -361.9 - 1.4 * s; c = np.abs(ar - af); b = 1 - cs(np.array([0, 34, 64, 90.0])); k = np.r_[b, 1 + 60 * np.array([.18, .40, .65, .85]), 0]      # du nez rond à l'arrière
    e0 = lambda t: .30 + .30 * np.exp(-(np.maximum(s, 0) / .055) ** 2) * np.exp(-(t * c) ** 2); L = []
    for i, w in enumerate(b): L.append(w * .5 * e0(0 * s) / c)
    L += [q + 0 * s for q in (.20, .45, .72)] + [1 - w * .5 * .30 / c for w in b[::-1]]; t = np.concatenate(L, 1); a = af + (ar - af) * t; xr = x_derive(Y_NAV, a); x = xr + (8.14 + .009 * (-351.8 - a) - xr) * s; w = np.minimum(np.minimum(t, 1 - t) * c / (.5 * e0(t)), 1); h = .5 * e0(t) * np.sqrt(np.maximum(1 - (1 - w) ** 2, 0)) * e; h[:, [0, -1]] = 0; H, B = (np.stack([x, Y_NAV + k * h, a], -1) for k in (1, -1)); G = np.concatenate([H, B[:, ::-1][:, 1:]], 1)
    f0 = np.array([0, 34, 64, 90.0]); c0 = np.r_[cs(f0), 0, 0, 0, 0 * f0]; c1 = np.r_[0 * f0, 0, 0, 0, cs(f0[::-1])]; m0 = np.r_[sn(f0), 1, 1, 1, sn(f0[::-1])]; p0 = c0[:, None] * np.array([.306, 0, .952]) + c1[:, None] * np.array([-.17, 0, -.985]); p1 = np.r_[np.zeros(5), sn(ph)][:, None, None] * np.array([1.0, 0, 0])      # nez, arrière et bout ronds : normales
    for k, P in ((1, H), (-1, B)): note(P[1:], unit(e[..., None] * (p0 + m0[:, None] * np.array([0, k, 0.0])) + p1)[1:])
    fin = "antenne_blanche"; q = nappe(G, fin, ref=0, V=s) + echelle(H[-1], B[-1], fin); f = lambda u, v, w: sur_derive(v, u, w)
    for k, C, R in ((-1, [(-349.55, 0), (-349.85, .40), (-351.95, .50), (-352.35, 1.30), (-358.75, 1.38), (-358.95, .62), (-362.95, .55), (-362.95, 0)], [0, .20, .22, .25, .22, .12, .24, 0]), (1, [(-352.1, 0), (-352.45, .86), (-358.95, .86), (-359.15, .42), (-361.6, .40), (-361.6, 0)], [0, .26, .20, .10, .18, 0])): q = q + plaque(T.arrondi([(u, Y_NAV + k * v) for u, v in C], R, .18), -.05, .33 if k < 0 else .26, f, fin, r=.05, n=1, dos=False, appui=.03, face=lambda C, w=(.33 if k < 0 else .26): garnit(C, lambda u, v: f(u, v, w), fin, 1.1, lambda u, v: nor_derive(v, u)))
    a = np.linspace(-352.6, -358.6, 4)
    for k, d in ((1, .26), (-1, .33)): L = sur_derive(np.full(4, Y_NAV + k * .148), a, d); q = q + cordon(L, np.array([1.0, 0, 0]), np.array([0, k, 0.0]), np.array([0, k, 0.0]), np.array([1.0, 0, 0]), .17, fin)
    a = np.array([-353.8, -357.0]); y = np.r_[Y_NAV - .78, Y_NAV - .80, Y_NAV + .53, Y_NAV + .53]; a = np.r_[a, a]; return q, tetes(flanc_d(y, a, 1, np.array([.33, .33, .26, .26])), "vis_peinte_8", .27)


GIVRE = (90.6, -368.1)                                                               # centre du détecteur de givre, à droite [M]


def detecteur_givre():
    """détecteur de givre, à droite de la dérive : embase ronde, mât profilé et sonde vibrante, tout noir [M F-HAHF, N961PG]. Rend la pièce, puis ses dix vis."""
    y, a = GIVRE; M = repere(sur_derive(y, a, 0, -1), nor_derive(y, a, -1), (0, 0, 1)); f = lambda u, v, w: np.stack([u, v, w], -1); s = np.r_[.3 * (1 - cs(np.array([0, 16, 32, 47, 62, 76, 90]))), .44, .60, .78, 1]; h = .355 * np.sqrt(np.clip(s / .3, 0, 1) * (2 - np.clip(s / .3, 0, 1))) * np.where(s > .3, 1 - (np.maximum(s - .3, 0) / .7) ** 1.7 * .93, 1); X = 1.05 - 2.5 * s; C = np.r_[np.c_[X, h], np.c_[X, -h][::-1][:-1]]
    C2 = T.decale(T.direct(C), .10); t = 360 * np.arange(32) / 32; D = np.concatenate([np.stack([v * cs(t), v * sn(t), np.full(32, .075)], 1) for v in (1.31, .2)]); note(D @ M[:3, :3].T + M[:3, 3], np.broadcast_to(M[:3, 2], D.shape)); q = revolution([(-.03, 1.38), (.045, 1.38), (.075, 1.31), (.075, .2)], 32, "noir_satin", seuil=30) + plaque(C2, .03, .19, f, "noir_satin", r=.09, n=1, dos=False) + plaque(C, .10, 2.05, f, "noir_satin", r=.03, n=1, dos=False)
    q = q + revolution([(2.03, .18), (2.10, .17), (2.115, .12), (2.87, .12), (2.98, .085), (3.03, 0)], 12, "acier_sombre", seuil=50); t = np.array([*range(15, 375, 60), 45, 135, 225, 315]); r = np.r_[np.full(6, 2.95), np.full(4, 2.05)]; P = np.array([(M @ np.array([u, v, 0, 1.0]))[1:3] for u, v in zip(r * cs(t), r * sn(t))]); g = lambda i: flanc_d(P[i, 0], P[i, 1], -1)
    return q.T(M), decal(tetes(g(slice(0, 6)), "vis_doree", .36), tetes(g(slice(6, 10)), "vis_doree", .27))


# ================================================================== perditances
def perditance(p, n, d, embase=True):
    """déperditeur statique de 240 mm : embase de tôle rivée et peinte avec la gouverne (point p sous le bout avant, normale n), corps beige fuselé à patte pointue, courte tresse, manchon, tige de carbone dirigée suivant d, bague et pointe [M N2PD, points triangulés, vu de près ; N14NX]."""
    n, d = (np.asarray(v, float) / np.linalg.norm(v) for v in (n, d)); d = d - (d @ n) * n; d /= np.linalg.norm(d); M = repere(p, n, d); f = lambda u, v, w: np.stack([u, v, w], -1)
    q = plaque(T.arrondi([(-.42, 0), (-.06, -.20), (1.98, -.20), (1.98, .20), (-.06, .20)], [.05, .12, .10, .10, .12], .10), -.04, .022, f, EXT, r=.012, n=1, dos=False) + repete(dome(.15, .030, EXT), (np.array([[.14, 0, .022], [1.86, 0, .022]]), np.array([[0, 0, 1.0]] * 2)))      # embase et ses deux rivets, à la couleur de la livrée
    q = q if embase else Piece()
    b = revolution([(.22, 0), (.34, .075), (.72, .135), (1.25, .150), (1.62, .125), (1.86, .080)], 12, "plenum_beige", seuil=50) + revolution([(1.84, .062), (2.30, .062)], 8, "tresse_metal", seuil=60)      # corps collé, tresse
    b = b + revolution([(2.26, .062), (2.30, .098), (2.72, .092), (2.80, .050), (8.55, .046), (8.55, .070), (8.85, .070), (8.85, .046), (9.20, .040), (9.25, 0)], 8, "composite_noir", seuil=40, fins=["caoutchouc_noir"] * 3 + ["composite_noir"] + ["cadmium_jaune"] * 3 + ["composite_noir"] * 2)
    return (q + b.T(repere((0, 0, .130), (cs(4.0), 0, sn(4.0)), (0, 1, 0)))).T(M)


# ================================================================== carénages, guignols et biellettes des tabs de profondeur
X_CAR = 42.18; _CAR = {k: S.pchip((0, .5, 1, 1.5, 2, 2.5, 3, 3.4, 3.8, 4.1, 4.3, 4.42, 4.5), v) for k, v in dict(T=(1.78, 1.82, 1.83, 1.82, 1.76, 1.63, 1.42, 1.20, .95, .72, .52, .36, .20), BO=(1.62, 1.60, 1.56, 1.50, 1.42, 1.28, 1.08, .90, .70, .51, .35, .22, .10), CO=(1.64, 1.62, 1.59, 1.54, 1.46, 1.35, 1.20, 1.06, .87, .68, .49, .30, .14), D=(1.68, 1.66, 1.63, 1.60, 1.55, 1.48, 1.36, 1.22, 1.00, .79, .57, .36, .18), BI=(1.17, 1.10, 1.02, .90, .74, .58, .43, .34, .26, .19, .14, .10, .05), CI=(1.66, 1.62, 1.57, 1.49, 1.38, 1.24, 1.07, .89, .66, .47, .34, .23, .12)).items()}      # demi-largeur à la peau, coin bas extérieur (écart, profondeur), fond, coin bas intérieur, par distance en avant de la ligne du tab [M : bouche et vis triangulées sur six photos ; arête et dessous sur les 960 N14NX et F-HAHF]


def sous(x, t, d, tab=False):
    """point à la profondeur d sous la profondeur gauche, à t en avant de la ligne du tab."""
    x, t, d = np.broadcast_arrays(np.asarray(x, float), np.asarray(t, float), np.asarray(d, float)); a = ligne_tab_prof(x) + t; return np.stack([x, y_plan(x, a, -1, tab) - d, a], -1)


def section_car(t, e=0.0, haut=-.03):
    """section du carénage à t, rentrée de e : 15 points du dehors vers le fuselage ; flanc extérieur presque d'aplomb, flanc intérieur penché, coins arrondis, fond bombé ; le bas de la bouche est un peu plus en arrière que le haut."""
    h, bo, co, m, bi, ci = (float(_CAR[k](t)) for k in ("T", "BO", "CO", "D", "BI", "CI")); r = .32; P2 = np.array([.5 * (bo - bi), m - e]); Q = []
    for s, b, c in ((1, bo, co), (-1, bi, ci)):
        P0, P1 = np.array([s * (h - e - (h - b) * (haut + .03) / (c + .03)), haut]), np.array([s * (b - .9 * e), c - e]); l1, l2 = np.linalg.norm(P0 - P1), np.linalg.norm(P2 - P1); k = min(r, .65 * l1, .75 * l2); f, g = P1 + k * (P0 - P1) / l1, P1 + k * (P2 - P1) / l2; Q.append(np.array([P0, f] + [(1 - u) ** 2 * f + 2 * u * (1 - u) * P1 + u ** 2 * g for u in (.2, .4, .6, .8)] + [g, P2]))
    q = np.vstack([Q[0], Q[1][:-1][::-1]]); w = float(np.interp(t, [0, 2], [1, 0])); return sous(X_CAR + q[:, 0], t + w * (.12 - (.125 + .047 * q[:, 0]) * np.maximum(q[:, 1], 0)), q[:, 1])


def guignol():
    """carénage de biellettes sous la profondeur gauche : écope en goutte ouverte vers l'arrière, noire dedans, sa bride à trois oreilles (vis : vis_guignol) [M] et la vis du vérin de tab [E]. Dessus ouvert, noyé dans la tôle."""
    R = [section_car(t) for t in (4.5, 4.475, 4.43, 4.36, 4.26, 4.12, 3.92, 3.66, 3.32, 2.9, 2.4, 1.8, .95, 0)]; I = [section_car(t, e, .075) for t, e in ((0, .055), (1.0, .11), (3.1, .16))]; q = nappe(np.array(R), EXT, ref=7) + nappe(np.array([R[-1], I[0]]), EXT) + nappe(np.array(I), NOIR, ref=7) + bouche(R[0], EXT) + bouche(I[-1], NOIR)
    V = [(44.33, 1.32), (40.03, 1.32), (42.17, 5.27)]; t = np.array([2.1, 2.4, 2.7, 3.0, 3.3, 3.6, 3.85, 4.07, 4.25, 4.43, 4.6]); b = _CAR["T"](np.minimum(t, 4.45)) + .28; o = lambda c, K: [(c[0] + .40 * sn(k), c[1] + .40 * cs(k)) for k in K]; g = np.vstack([[(X_CAR + 1.80, .13), (X_CAR + 1.95, .55)], o(V[0], np.linspace(150, 22, 9)), np.stack([X_CAR + b, t], 1)]); C = np.vstack([g, o(V[2], np.linspace(72, -72, 11)), (g * [-1, 1] + [2 * X_CAR, 0])[::-1]])
    f = lambda x, t, d: sur_plan(x, ligne_tab_prof(x) + t, -1, d); q = q + plaque(C, -.045, .05, f, EXT, r=.02, n=1, dos=False)
    o, e = sous(42.3, 3.14, .80), sous(42.3, 1.45, .80); l = float(np.linalg.norm(e - o)); return q + revolution([(.14, .26), (.20, .075), (l - .03, .075), (l, 0)], 8, "acier_sombre", seuil=40, fins=["acier_sombre", "visserie", "visserie"]).T(repere(o, e - o, (1, 0, 0)))      # vérin [E] : à peine visible au fond


def vis_guignol():
    """trois vis à tête plate de la bride, noyées dans la peinture : relief seul."""
    x, t = np.array([(44.33, 1.32), (40.03, 1.32), (42.17, 5.27)]).T; f = lambda d: sur_plan(x, ligne_tab_prof(x) + t, -1, d); P = f(.05); s, _PEAU[0] = _PEAU[0], None
    try: return tetes((P, unit(f(.3) - P)), "vis_peinte_8", .36)
    finally: _PEAU[0] = s


def biellettes_prof():
    """les deux biellettes d'un tab de profondeur, de la traverse poussée par l'écrou du vérin aux boulons des guignols [E] : on n'en voit que les œils au fond de la bouche [M vue arrière N2PD]."""
    q = Piece()
    for A, B in BIELLES_PROF: A, B = np.array(A), np.array(B); l = float(np.linalg.norm(B - A)); q = q + revolution([(0, .085), (l - .30, .085), (l - .22, .062), (l - .10, .062)], 8, "acier_sombre", seuil=50).T(repere(A, B - A, (1, 0, 0))) + revolution([(-.075, 0), (-.075, .135), (.075, .135), (.075, 0)], 10, "acier_sombre", seuil=50).T(repere(B, (1, 0, 0)))
    a, b = (np.array(k[0]) for k in BIELLES_PROF[::-1]); u = unit(b - a); l = float(np.linalg.norm(b - a)); c = a + u * (42.3 - a[0]) / u[0]; return q + revolution([(-.12, 0), (-.12, .10), (l + .12, .10), (l + .12, 0)], 8, "acier_sombre", seuil=50).T(repere(a, u)) + revolution([(-.22, .078), (-.22, .17), (.22, .17), (.22, .078)], 10, "cuivre", seuil=50).T(repere(c, GLISSE_PROF, (1, 0, 0)))


def guignols_tab():
    """les deux guignols triangulaires sous le tab de profondeur gauche, leurs boulons, et le petit bloc noir qui pend sous celui du dehors [M six photos ; bloc : P N14NX, rôle inconnu]."""
    q = Piece(); C = T.arrondi([(-2.50, -.06), (-2.50, .20), (.02, 1.355), (-.28, -.06)], [0, .12, .16, 0], .11); f = lambda t, d, x: sous(x, t, d, True)
    for x, s in GUIGNOLS:
        q = q + plaque(C, x - .11, x + .11, f, "soute_gris", r=.025, n=1); P = sous(x, *PIVOT_GUIGNOL, True); N = (s, 0, 0)
        q = q + revolution([(.09, .155), (.135, .155), (.14, .112), (.21, .110), (.23, 0)], 8, "soute_gris", seuil=30).T(repere(P, N)) + revolution([(-.42, 0), (-.41, .105), (-.325, .105), (-.325, .055), (-.09, .055)], 8, "acier_phosphate", seuil=30).T(repere(P, N))
    return q + plaque([(-1.05, .78), (-1.05, 1.09), (-.77, 1.09), (-.77, .78)], 43.0, 43.29, f, "noir_satin", r=.02, n=1)


def bosse(p, n, u, lu, lv, h, fin=EXT, m=16):
    """demi-ellipsoïde posé sur une face : centre p, normale n, grand axe u ; base noyée."""
    t = np.linspace(0, 90, 5); f = np.linspace(0, 360, m + 1); G = np.stack([np.stack([lu * cs(f) * cs(a), lv * sn(f) * cs(a), np.full(m + 1, h * sn(a) - (.05 if a == 0 else 0))], 1) for a in t]); G[:, -1] = G[:, 0]; q = nappe(G, fin) + bouche(G[0, :-1], fin); return q.T(repere(p, n, u))


# ================================================================== vis des gouvernes, de l'arête dorsale, de l'emplanture
TRAPPE_DIR, TRAPPES_PROF = (54.3, -362.9, 2.265, 1.97), ((48.0, -385.0, 2.60, 2.25, 6, 0), (93.5, -380.71, 2.55, 2.22, 6, .5))      # trappes rondes : centre, rayon du joint, rayon des vis, nombre et calage [M N961PG] [M RIAT, joint vu sur N2PD]
VIS_DIR = np.array([(93.24, -385.71), (92.2, -387.28), (91.1, -388.77), (90.0, -390.3), (89.0, -391.56), (51.6, -357.6), (49.23, -356.03), (46.87, -354.45)])      # joint oblique du haut, plaque de charnière (y, a) [M N14NX, recalé sur la fente]
VIS_CORNE = np.array([(89.84, -380.9), (90.04, -383.0), (90.19, -385.3), (90.37, -387.6)])      # joint de la corne de profondeur (x, a) [M N2PD des deux côtés]
VIS_RACINE = np.array([(21.9, -351.1), (23.9, -354.1), (24.95, -357.8), (24.9, -361.5), (24.4, -364.5), (18.96, -353.6), (17.65, -357.2), (17.09, -361.15), (16.8, -364.72), (15.87, -365.72), (11.97, -365.75), (16.88, -380.1), (17.08, -382.25), (17.35, -384.6), (17.6, -385.35), (23.02, -380.25), (22.42, -383.3)])      # congé d'emplanture et cône (y, a) [M moyenne de N14NX, F-HAHF, N961PG et N960DH ; N2PD de profil et de derrière]


def dome(d=.36, h=.10, fin=EXT):
    """rivet à tête ronde, de la couleur de la tôle (base ouverte, noyée)."""
    r = d / 2; return revolution([(h, 0), (.72 * h, .66 * r), (-.03, r)], 12, fin, seuil=80)


def vis_direction():
    """vis de la gouverne de direction : joint oblique du haut et plaque de charnière des deux côtés, ; avant du tab et trappe ronde à droite (peintes)."""
    y0, a0, _, r = TRAPPE_DIR; t = 10 + 60 * np.arange(6); y = np.array([46.25, 42.5]); return decal(*[rondes(flanc_d(*VIS_DIR.T, c), .52, .30) for c in (1, -1)]), decal(tetes(flanc_d(y, ligne_tab_dir(y) + .5, -1), "vis_peinte_8", .30), tetes(flanc_d(y0 + r * sn(t), a0 + r * cs(t), -1), "vis_peinte_8", .30))


def vis_profondeur():
    """vis peintes de la profondeur gauche : devant la fente du tab, joint de la corne, trappes rondes du dessous."""
    x = np.array([2.78, 5.16, 7.53, 9.90, 12.23]); q = [tetes(face_p(np.r_[x, VIS_CORNE[:, 0]], np.r_[ligne_tab_prof(x) + e, VIS_CORNE[:, 1]], c), "vis_peinte_8", .30) for c, e in ((1, .05), (-1, -.57))]
    for x0, a0, _, r, n, d in TRAPPES_PROF: t = 360 * (np.arange(n) + d) / n; q.append(tetes(face_p(x0 + r * cs(t), a0 + r * sn(t), -1), "vis_peinte_8", .30))
    return decal(*q, vis_guignol())


def vis_arete(ad, dv):
    """arête dorsale : onze vis à rondelle claire par côté, les deux premières le long du bout du boudin ; pied de dérive : huit rivets à tête ronde par côté, en relief [M N14NX]."""
    A, D = Sur(ad), Sur(dv); o, e = BOUT_BAS[2], BOUT_BAS[0]; u = (e - o) / np.linalg.norm(e - o); y = np.array([40.3, 37.5, 34.65, 31.72]); g = np.array([o + s * u + .43 * np.array([u[1], -u[0]]) for s in (2.76, 5.15)]); b = np.array([-298.8, -286.5, -274.0, -261.2, -255.0]); y, a = np.r_[g[:, 0], y, S.toit(_PIED_DOR(b), b)[:, 1] + np.array([.55, .61, .70, .70, .70])], np.r_[g[:, 1], A_JD(y) + .66, b]; k = np.linspace(0, 1, 5); yr, ar = np.r_[33.16, 32.26, 31.37, 32.93 - 4.0 * k], np.r_[-305.68, -304.79, -303.90, -338.44 + 3.0 * k]
    return decal(*[rondes(A.flanc(y, a, c), .52, .30) for c in (1, -1)]), somme([repete(dome(), D.flanc(yr, ar, c)) for c in (1, -1)])


def vis_longeron():
    """âme du longeron arrière du plan : ligne de rivets et deux gros boulons au pied (décalcomanies) ; trous d'allègement et de passage, joint entre ses deux tronçons (solides sombres) [M N2PD]."""
    x = 6.93 + 1.211 * np.arange(27); xb = np.array([4.46, 5.95]); n = unit(np.array([.0395, 0, -1.0])); f = lambda x, h: (np.stack([x, y_plan(x, levre_bas(x), -1) + h, longeron(x)], 1), np.broadcast_to(n, (len(x), 3))); q = Piece()
    for x0, h, r, k in ((51.9, 2.07, .95, 18), (72.05, 1.94, .95, 18), (34.6, 1.36, .28, 10), (8.1, 1.52, .23, 8)): q = q + repete(revolution([(-.03, r), (.012, r - .01), (.012, 0)], k, NOIR), f(np.array([x0]), h), (0, 1, 0))
    for x0, l in ((66.9, .04), (40.4, .05), (3.52, .24)): a = float(longeron(x0)); q = q + boite((x0 - l, x0 + l), tuple(float(y_plan(x0, a, c)) - .10 * c for c in (-1, 1)), (a - .012 - .04 * l, a + .03), "gris_boitier" if x0 == 40.4 else NOIR, 0)
    return filet(f(x[[0, 9, 18, 26]], .40), "rivets_peau_28", 1.1), tetes(f(xb, .63), "vis_inox", .43), q


def vis_racine(tb, *p):
    """vis peintes, à peine marquées, du congé d'emplanture et du cône, à gauche ; petite vis peinte au flanc du tablier."""
    return tetes(Sur(*p).flanc(*VIS_RACINE.T, 1), "vis_peinte_8", .32), tetes(Sur(tb).flanc(26.92, -360.6, 1), "vis_peinte_8", .30)      # tablier : tête entière au-dessus du toit (y 26,55) [M F-HAHF]


# ================================================================== ferrures
def tablette(x):
    """tôle peinte de part et d'autre du bras de charnière, à la hauteur de l'axe, du longeron jusque devant l'œil : elle ferme l'encoche du nez de la gouverne, où l'on voyait le jour d'une face à l'autre ; mince et dans le plan de l'axe, elle reste dans l'ouverture à tous les braquages."""
    z1, u1 = (.90, 4.40) if x < 80 else (.175, 3.55); z0 = -z1; u0 = .62 if x < 80 else .50; return boite((u0, u1), (-.03, .03), (z0, z1), "peinture_blanche", .015)


def ferrures():
    """ferrures fixes : chapes de charnière dans les deux encoches de la direction, bras des charnières des profondeurs, du longeron à l'axe."""
    e1 = np.array([0, .6764, 1.0]) / OBL; n = np.array([0, 1.0, -.6764]) / OBL; q = Piece(); g = Piece(); axe = lambda z, r, fin="visserie", k=8, c=.03: revolution([(-z, 0), (-z, r - c), (c - z, r), (z - c, r), (z, r - c), (z, 0)], k, fin, seuil=50)
    for y, l, b, h, fin in ((52.68, .95, .46, .16, "acier_phosphate"), (93.44, .55, .32, .09, "peinture_blanche")):      # au milieu, et sous la corne, où elle est claire [P N14NX, F-HAHF]
        M = repere((0, y, float(axe_dir(y))), n, e1); u = nez_dir(y)[0] + JEU_NEZ + .15; C = T.arrondi([(u, -l), (u, l), (.75 * u - .5, b), (-.24, .26), (-.24, -.26), (.75 * u - .5, -b)], [0, 0, .5 * b, .24, .24, .5 * b], .20); q = q + plaque(C, -h, h, lambda u, v, w: np.stack([u, v, w], -1), fin, r=.03, n=1).T(M) + (axe(h + .14, .14) + axe(h + .08, .21, "acier_sombre", 12)).T(M)
    for x, t, h, b, k in ((X_CHM, .15, .42, .43, ((4.52, -1.25), (4.52, 2.24), (2.9, 2.06), (.15, .44))), (X_CHE, .085, .36, .12, ((3.62, -1.0), (3.62, 1.93), (2.3, 1.78), (1.85, 1.25), (.12, .38)))): M = rep_axe(x); M = M if x < 80 else repere(np.array([x, float(milieu_plan(x, axe_prof(x))), float(axe_prof(x))]), (1, 0, 0), (0, 0, 1)); g = g + (plaque(T.arrondi([(-h, -h), *k, (-h, h)], [.97 * h, *([0, 0, .3, .5, 0] if len(k) == 5 else [0, 0, .3, 0]), .97 * h], .24), -t, t, lambda u, v, w: np.stack([u, v, w], -1), "peinture_blanche", r=.03, n=1) + revolution([(-t - .06, 0), (-t - .06, .33 * h / .42), (t + .06, .33 * h / .42), (t + .06, 0)], 16, "peinture_blanche", seuil=50) + axe(b, .16) + tablette(x) + (boite((4.38, 4.62), (-2.2, 2.28), (-1.2, .70), "plenum_beige", .04) if x < 80 else Piece())).T(M)      # bras blancs, du longeron à l'axe ; axes ; embase grise de la charnière du milieu [M N2PD]
    P = [(42.2, .10, -.35), (42.2, .32, .90), (41.9, .45, 2.0), (41.5, .48, 2.9), (41.35, .30, 3.35), (41.1, -.15, 3.62), (40.7, -.70, 3.70), (40.1, -1.72, 3.70), (39.7, -1.97, 3.72), (38.5, -2.12, 4.0), (37.4, -2.12, 4.76)]; g = g + tube([(x, float(milieu_plan(x, axe_prof(x))) + y, float(axe_prof(x)) + a) for x, y, a in P], .045, 5, "noir_satin")      # câble du vérin de tab, du pied du longeron à l'axe de la gouverne, avec son mou [M sa partie visible, N2PD de profil] [E le reste]
    y = 52.68; e = np.array([1.0, -.6764]) / OBL; o = np.array([y, float(axe_dir(y))]); p = np.array([.6764, 1.0]) / OBL; u = nez_dir(y)[0] + JEU_NEZ + .15; m = np.array([o + w * e + u_ * p for w, u_ in ((-.40, u), (.40, u), (.40, -.03), (-.40, -.03))])      # écrans gris dans l'axe des deux encoches de la direction : on n'y voit pas le jour [M N14NX]
    for c in (m, np.array([(93.90, -383.38), (94.60, -383.88), (94.90, -384.92), (94.36, -385.90), (92.90, -386.20), (92.97, -385.05)])): A, B = (np.c_[np.full(len(c), x), c] for x in (.03, -.03)); q = q + bouche(A, FOND) + bouche(B[::-1], FOND) + echelle(np.vstack([A, A[:1]]), np.vstack([B, B[:1]]), FOND)
    return q, g


# ================================================================== joints de tôle, mastic et rivets affleurants : bandes posées sur les vraies faces
def regulier(P, N, pas):
    """même ligne, points à intervalles égaux d'au plus `pas` pouces, avec leurs normales : un ruban sans tronçon trop court ni bord qui tremble."""
    s = RB.longueurs(P); t = np.linspace(0, s[-1], int(math.ceil(s[-1] / pas)) + 1); return tuple(np.stack([np.interp(t, s, q[:, i]) for i in range(3)], 1) for q in (P, unit(N)))


def toles(peau):
    """rend {(os, planche): bande} : joints et rangs de rivets de l'empennage, dans l'os de la pièce qui les porte et collés sur les faces de peau[os]. Les traits peints de la 0.7.0 (LIGNES) sont devenus ces bandes, au même endroit."""
    H, N = "joint_tole", "joint_noir"; R = {}; met = lambda os_, l, *p: R.setdefault((os_, l), []).extend(colle(k, peau[os_]) if os_ in peau else k for k in p)
    # direction : joint oblique du haut, plaque de charnière ; à droite, trappe ronde et rivets de la charnière du tab [M N14NX, N961PG]
    for c in (1, -1): met("QUEUE_DIRECTION", "H", filet(flanc_d(*fil([(92.85, -385.4), (87.42, -392.78)], 1.1), c)), filet(flanc_d(*fil([(51.75, -358.33), (46.25, -354.67), (47.05, -353.42)], 1.1), c)))
    y0, a0, r0, _ = TRAPPE_DIR; y = np.linspace(54.6, 29.4, 13); met("QUEUE_DIRECTION", "H", filet(flanc_d(*(q[:-1] for q in cercle(y0, a0, r0, 60)), -1), ferme=True), filet(flanc_d(y, ligne_tab_dir(y) + .30, -1), "rivets_peau_28")); met("QUEUE_TAB_DIR", "H", filet(flanc_d(y, ligne_tab_dir(y) - .42, -1), "rivets_peau_28"), filet(flanc_d(np.full(4, 55.25), np.linspace(-374.6, -379.2, 4)), "rivets_peau_28"))
    # dérive : joint et pied de l'arête dorsale, bord du détecteur de givre
    y = np.linspace(43.2, 30.7, 11); a = np.linspace(-301.6, -243.9, 40); P, n = sur_toit(_PIED_DOR(a) + .13, a)
    for c in (1, -1): met("FUSELAGE", "H", filet(flanc_d(y, A_JD(y), c), cols=2), filet((P * [c, 1, 1], n * [c, 1, 1]), "mastic_peint"))
    met("FUSELAGE", "H", filet(flanc_d(*(q[:-1] for q in cercle(*GIVRE, 3.48, 64)), -1), ferme=True))
    # couture des chambres du boudin de dérive : parallèle au bout bas, droite le long du bord arrière, parallèle au bout haut [M N14NX]
    g = lambda y: ba_derive(y) - 4.6 + .0345 * (y - 47); b, h = np.array([48.0, float(ba_derive(48.0))]), np.array([95.75, float(ba_derive(95.75))]); kb, kh = np.array([45.95, float(g(45.95))]), np.array([93.9, float(g(93.9))]); k = np.array([0, .012, .05, .12, .24, .42, .65, .88, 1.0])[:, None]; s = np.vstack([b + k * (kb - b), kb + np.linspace(0, 1, 27)[1:-1, None] * (kh - kb), (h + k * (kh - h))[::-1]]); P, n = flanc_d(s[:, 0], s[:, 1], 1, .06); P[[0, -1], 0] = 0; n[[0, -1]] = np.array([0, 1.0, 1.0626]) / math.hypot(1, 1.0626); met("FUSELAGE", "H", filet((np.vstack([P, (P * MIR)[1:-1][::-1]]), np.vstack([n, (n * MIR)[1:-1][::-1]])), ferme=True))
    # profondeurs : joint de la corne, trappes rondes du dessous, rivets de la nervure d'emplanture [M N2PD]
    x, a = fil([(89.78, -380.2), (89.97, -389.55)], 1.3); q = [filet(face_p(x, a, s)) for s in (1, -1)] + [filet(face_p(*(q[:-1] for q in cercle(x0, a0, r0, 60)), -1), ferme=True) for x0, a0, r0, *_ in TRAPPES_PROF] + [filet(face_p(np.full(6, x0), np.linspace(-385.6, -392.6, 6), s), "rivets_peau_19") for x0 in (3.95, 4.60) for s in (1, -1)]
    q = [colle(k, peau["QUEUE_PROFONDEUR_G"]) for k in q]; met("QUEUE_PROFONDEUR_G", "H", *q); met("QUEUE_PROFONDEUR_D", "H", *[miroir(k) for k in q])
    # cône : joint avant, noir ; joint du bout, par-dessous d'une emplanture à l'autre ; trappe rectangulaire d'emplanture, à droite [M N14NX, N2PD] [R plan du guide 900]
    f = coin(np.array([-12.44, -12.42, -12.4]))[0]; t0 = float(th_y(coin(np.array([12.4, 12.42]))[0](.12, 0)[0, 1], A_JOINT)); t = np.linspace(t0, 2 * np.pi - t0, 71); t = np.where(t > np.pi, t - 2 * np.pi, t); met("FUSELAGE", "N", filet(sur_coque(t, np.full(71, A_JOINT)), N, .55)); t = np.linspace(float(th_x(.98, A_JOINT)), float(th_y(f(.12, 0)[1, 1], A_JOINT)), 24)
    for c in (1, -1): met("FUSELAGE", "N", filet(sur_coque(c * t, np.full(24, A_JOINT)), N, .55))
    t0 = float(th_y(17.9, A_FIN + .1)); t = np.linspace(t0, 2 * np.pi - t0, 36); t = np.where(t > np.pi, t - 2 * np.pi, t); met("FUSELAGE", "H", filet(sur_coque(t, np.full(36, A_FIN + .1))))
    tb = Sur(tablier()); y = np.linspace(26.36, 26.95, 5); x = np.linspace(.88, -.88, 3); a = np.full(3, A_JOINT); met("FUSELAGE", "N", *[filet(q, N, .55) for q in (tb.flanc(y, A_JOINT, 1), tb.haut(x, a), tb.flanc(y[::-1], A_JOINT, -1))])      # il traverse le tablier [M N14NX]
    a = np.linspace(A_JOINT - .12, -375.4, 23); u, v = th_x(np.full(23, 2.45), a), th_y(np.interp(-a, [365, 376], [24.35, 23.3]), a); m = np.linspace(u[-1], v[-1], 9)[1:-1]; met("FUSELAGE", "H", filet(sur_coque(-np.r_[u, m, v[::-1]], np.r_[a, np.full(7, a[-1]), a[::-1]])))
    # emplanture : mastic au bord de la bride, sur le fuselage ; joint noir au bord de la lèvre, sur le plan (devant, dessous, le boudin touche la lèvre) [M N14NX, F-HAHF]
    r = np.linspace(-1, 1, 801) * math.sqrt(12.38); u = r * np.abs(r); f = coin(u)[0]; g = W_BRIDE(u) + .05; q = [filet(regulier(f(g, 0), f(g, 1.0) - f(g, 0), .62), "mastic_peint", cols=2)]; w = []
    for u in (-np.linspace(math.sqrt(12.38), .012, 90) ** 2, np.linspace(math.sqrt(3.9), math.sqrt(12.38), 40) ** 2): p = coin(u)[1]; g = W_LEVRE(u) + .035; w.append(filet(regulier(p(g, 0), p(g, 1.0) - p(g, 0), .5), N, .5))
    q, w = ([colle(k, peau["FUSELAGE"]) for k in z] for z in (q, w)); met("FUSELAGE", "H", *q, *[miroir(k) for k in q]); met("FUSELAGE", "N", *w, *[miroir(k) for k in w])
    # porte de visite arrière, entre et autour des quilles [M N2PD]
    a = np.linspace(-315.2, -333.1, 12); P = au_dela(a, 1.02); x = float(P[0, 0]), float(P[-1, 0]); a = np.r_[-315.2, -314.75, -314.42, -314.3]; C = np.stack([x[0] - .9 * (1 - np.sqrt(1 - ((a + 315.2) / .9) ** 2)), a]); D = np.stack([x[1] - .9 * (1 - np.sqrt(1 - np.clip((a + 315.2) / .9, 0, 1) ** 2)), -333.1 - (a + 315.2)])
    m = np.linspace(1, -1, 9)[1:-1]; X = np.r_[C[0, ::-1][:-1], P[:, 0], D[0, 1:]]; Aa = np.r_[C[1, ::-1][:-1], P[:, 2], D[1, 1:]]; X, Aa = np.r_[X, D[0, -1] * m, -X[::-1], -C[0, -1] * m], np.r_[Aa, np.full(7, D[1, -1]), Aa[::-1], np.full(7, C[1, -1])]; met("FUSELAGE", "H", filet(sur_ventre(X, Aa), ferme=True))
    return {k: decal(*v) for k, v in R.items()}


def pieces():
    _DEC[0] = 0; L = []; M = np.diag([-1.0, 1, 1, 1]); reg = {}

    def d(p, nom, os_, lib, ref, ecl, **k):
        r = reg.get(id(p)); mi = k.pop("miroir", None); L.append(dict(p=p, nom=nom, os_=os_, libelle=lib, ref=ref, eclate=ecl, atlas=k.pop("atlas", "Q"), **k))
        if L[-1]["atlas"] == "Q": L[-1]["p"] = droit(champ(p, nom, r))
        if L[-1]["atlas"] == "Q": L[-1]["p"]["rangement"] = "image"                       # planche rangée d'après la vraie forme des îlots (atlas.py)
        if mi: L[-1]["p"]["miroir"] = mi                                             # gauche et droite d'une pièce symétrique : mêmes places sur la planche (atlas.py)

    def f(g, *a):
        """construit une pièce et retient les normales exactes que sa fonction a notées."""
        _NOR.clear(); q = g(*a); tri(q[0] if isinstance(q, tuple) else q); reg[id(q[0] if isinstance(q, tuple) else q)] = list(_NOR); garde.append(q); return q

    def deux(g, nom, os_, lib, ref, ecl, paire=True, **k):
        """pièce gauche, puis son miroir : dans nom, os_ et lib, {} devient G ou D, ou gauche ou droit ou droite. paire : les deux partagent leur place sur la planche."""
        if paire and k.get("atlas", "Q") == "Q": k["miroir"] = nom.format("")
        for c, s in (("G", 1), ("D", -1)):
            q = g
            if s < 0: q = miroir(g) if getattr(g, "sens", False) else g.T(M); garde.append(q); reg[id(q)] = [(P * MIR, N * MIR) for P, N in reg.get(id(g), [])]
            d(q, nom.format(c), os_.format(c), lib.format(*(("gauche", "gauche") if s > 0 else ("droit", "droite"))), ref, (ecl[0] * s, ecl[1], ecl[2]), **k)
    garde = []; _PEAU[0] = None
    # dérive et direction
    dv, ad = f(derive), f(arete_dorsale); d(dv, "QUEUE_DERIVE", "FUSELAGE", "Dérive : partie fixe, avec le creux où tourne le nez de la gouverne de direction", "[M] [R]", (0, 12, 0), niv=5)
    bd = f(boudin_derive); d(bd, "QUEUE_BOUDIN_DERIVE", "FUSELAGE", "Boudin de dégivrage de la dérive : il gonfle pour casser la glace", "[M] relief .06 [R] ; ouvert : base du bossage noyée dans le boudin", (0, 14, 10), niv=5, densite=.5, ouvert=1)
    sm = f(saumon); d(sm, "QUEUE_SAUMON", "FUSELAGE", "Saumon de dérive, devant la corne de la direction", "[M] [P]", (0, 20, 4), niv=5)
    d(ad, "QUEUE_ARETE_DORSALE", "FUSELAGE", "Arête dorsale : raccorde le toit au bord d'attaque de la dérive", "[M] [P]", (0, 10, 12), niv=5)
    dr = f(direction); d(dr, "QUEUE_DIRECTION_GOUVERNE", "QUEUE_DIRECTION", "Gouverne de direction, avec sa corne d'équilibrage en haut", "[M] [R]", (0, 12, -20), niv=5)
    td = f(tab_direction); d(td, "QUEUE_TAB_DIRECTION", "QUEUE_TAB_DIR", "Tab de direction : compense l'effort au palonnier", "[M] [P]", (0, 12, -28), niv=5)
    d(perditance(sur_derive(102.8, -396.4, 0, -1), nor_derive(102.8, -396.4, -1), (0, -.087, -1)), "QUEUE_PERDITANCE_DIRECTION", "QUEUE_DIRECTION", "Déperditeur statique de la direction, à droite du sommet : il évacue l'électricité de l'air", "[M] place, longueur [E] embase", (-6, 14, -26), niv=5, ouvert=1)
    # plan horizontal, profondeurs, tabs
    pl = f(plan_fixe); deux(pl, "QUEUE_PLAN_{}", "FUSELAGE", "Plan horizontal {0}, partie fixe", "[M] [R]", (24, 2, 0), niv=5)
    bp = f(boudin_plan); deux(bp, "QUEUE_BOUDIN_PLAN_{}", "FUSELAGE", "Boudin de dégivrage du plan horizontal {0}", "[M] [R]", (24, 2, 10), niv=5, densite=.5)
    pr = f(profondeur); nd = [(P * MIR, N * MIR) for P, N in reg[id(pr)]]; d(pr, "QUEUE_PROFONDEUR_GAUCHE", "QUEUE_PROFONDEUR_G", "Gouverne de profondeur gauche, avec sa corne d'équilibrage", "[M] [R]", (24, 2, -16), miroir="QUEUE_PROFONDEUR", niv=5); q = pr.T(M); garde.append(q); reg[id(q)] = nd; d(q, "QUEUE_PROFONDEUR_DROITE", "QUEUE_PROFONDEUR_D", "Gouverne de profondeur droite, avec sa corne d'équilibrage", "[M] [R]", (-24, 2, -16), miroir="QUEUE_PROFONDEUR", niv=5)
    bc = f(boudin_corne); deux(bc, "QUEUE_BOUDIN_CORNE_{}", "QUEUE_PROFONDEUR_{}", "Petit boudin de dégivrage de la corne de profondeur {1}", "[M]", (28, 2, -10), niv=5, densite=.6)
    g = f(lambda: tab_profondeur() + guignols_tab()); nd = [(P * MIR, N * MIR) for P, N in reg[id(g)]]; d(g, "QUEUE_TAB_GAUCHE", "QUEUE_TAB_PROF_G", "Tab de profondeur gauche, avec ses deux guignols triangulaires", "[M] [E] charnière", (24, 2, -24), miroir="QUEUE_TAB", niv=5, ouvert=1); q = g.T(M); garde.append(q); reg[id(q)] = nd; d(q, "QUEUE_TAB_DROITE", "QUEUE_TAB_PROF_D", "Tab de profondeur droit, avec ses deux guignols triangulaires", "[M] [E] charnière", (-24, 2, -24), miroir="QUEUE_TAB", niv=5, ouvert=1)
    deux(guignol(), "QUEUE_GUIGNOL_{}", "QUEUE_PROFONDEUR_{}", "Carénage des biellettes du tab, sous la profondeur {1}, avec le vérin du tab", "[M] six photos [E] vérin", (24, -6, -16), niv=5, ouvert=1)
    deux(biellettes_prof(), "QUEUE_BIELLETTES_{}", "QUEUE_BIELLES_PROF_{}", "Biellettes et traverse du tab de profondeur {0}, dans le carénage", "[E] : seuls les œils se voient au fond de la bouche", (24, -8, -20), niv=1, ouvert=1)
    deux(perditance(sur_plan(95.1, -386.5, 1), nor_plan(95.1, -386.5, 1), (.054, 0, -1), False), "QUEUE_PERDITANCE_{}", "QUEUE_PROFONDEUR_{}", "Déperditeur statique de la corne de profondeur {1}", "[M] place, longueur ; corps collé à même la tôle", (28, 8, -20), niv=5, ouvert=1)
    # cône, emplantures, feu
    cn = f(cone); d(cn, "QUEUE_CONE", "FUSELAGE", "Cône de queue en composite, derrière le dernier cadre du fuselage", "[M]", (0, 0, -26), niv=5, ouvert=1)
    cl = f(collet); deux(cl, "QUEUE_CONGE_{}", "FUSELAGE", "Congé d'emplanture {0} : carénage vissé entre le fuselage et le plan horizontal", "[M] [P]", (14, 0, 6), False, niv=5, ouvert=1)
    q = joint_cone(1) + joint_cone(-1) + joint_pied() + bouchons_pied(); d(q + q.T(M), "QUEUE_JOINTS", "FUSELAGE", "Joints en caoutchouc noir : pied de dérive, cône contre le plan, obturateurs ronds", "[M] [P]", (0, 4, -6), niv=5, ouvert=1)
    tb = tri(tablier()); d(tb, "QUEUE_TABLIER", "FUSELAGE", "Tablier sous la gouverne de direction", "[M] longueur, hauteurs, largeur arrière [E] largeur avant", (0, 8, -8), niv=5)
    q, g, e = feu(); d(q, "QUEUE_FEU", "FUSELAGE", "Feu arrière blanc : grosse bague de métal, deux rangées de diodes et leur réflecteur", "[M] 960 vu de derrière [R] Ø 50 mm [E] profondeurs", (0, 0, -29), niv=5, ouvert=1); d(e, "QUEUE_FEU_DIODES", "FUSELAGE", "Diodes du feu arrière : feu de position et éclats blancs", "[M] 960 vu de derrière", (0, 0, -29.5), niv=5, atlas="L", ouvert=1); d(g, "QUEUE_FEU_VERRE", "FUSELAGE", "Glace du feu arrière", "[P] [R] Ø 40 mm", (0, 0, -30), niv=5, atlas="V", ouvert=1)
    # dessous, antennes, ferrures
    ql = f(quille); fixe_ = somme([dv, ad, bd, sm, pl, bp, cn, cl, tb, ql]); peau = {"FUSELAGE": Sur(fixe_), "QUEUE_DIRECTION": Sur(dr), "QUEUE_TAB_DIR": Sur(td), "QUEUE_PROFONDEUR_G": Sur(pr, bc)}; _PEAU[0] = peau["FUSELAGE"]; deux(ql, "QUEUE_QUILLE_{}", "FUSELAGE", "Quille ventrale {1}, en deux parties : l'arrière se démonte avec la porte de visite", "[M] [R]", (8, -14, 0), False, niv=5, ouvert=1)
    hv, vc, pu = vis_ventre(ql); q = f(ouies); r = reg[id(q)]; q = q + pu; garde.append(q); reg[id(q)] = r; d(q, "QUEUE_OUIES", "FUSELAGE", "Ouïes d'aération de la porte de visite arrière, entre les quilles, et trous de purge", "[M] vue arrière N2PD, redressée [E] 960", (0, -16, 0), niv=5, ouvert=1)
    q = f(antenne_nav)[0]; r = reg[id(q)]; _PEAU[0] = Sur(q); vn = antenne_nav()[1]; _PEAU[0] = peau["FUSELAGE"]; q = q + q.T(M); garde.append(q); reg[id(q)] = r + [(P * MIR, N * MIR) for P, N in r]; d(q, "QUEUE_ANTENNES_NAV", "FUSELAGE", "Antennes NAV : deux lames de part et d'autre de la dérive", "[M] [P] N2PD, N980D", (0, 16, 8), niv=5, ouvert=1)
    r = f(detecteur_givre)[0]; _PEAU[0] = Sur(fixe_, r); vg = detecteur_givre()[1]; _PEAU[0] = peau["FUSELAGE"]; d(r, "QUEUE_DETECTEUR_GIVRE", "FUSELAGE", "Détecteur de givre, à droite de la dérive : sa sonde vibre et sent la glace", "[M] [P] [E] profil du mât", (-14, 12, 0), niv=5, ouvert=1)
    hl, vl, gl = vis_longeron(); q, g = ferrures(); g = g + gl; d(q + g + g.T(M), "QUEUE_CHARNIERES", "FUSELAGE", "Charnières des gouvernes, trous du longeron du plan", "[E] formes, [M] places", (0, 5, -12), niv=5, ouvert=1)
    # vis et rivets à fleur : décalcomanies ; rivets à tête ronde : en relief
    vd, vp = vis_boudins(); va, rv = vis_arete(ad, dv); vr, ht = vis_racine(tb, cl, cn); _PEAU[0] = peau["QUEUE_DIRECTION"]; vq, hq = vis_direction(); _PEAU[0] = peau["QUEUE_PROFONDEUR_G"]; hp = vis_profondeur(); _PEAU[0] = None
    d(rv, "QUEUE_RIVETS_DERIVE", "FUSELAGE", "Rivets à tête ronde du pied de dérive", "[M] N14NX ; ouvert : base noyée dans la tôle", (0, 15, 9), niv=1, ouvert=1)
    d(decal(vd, va, vg), "QUEUE_VIS_DERIVE", "FUSELAGE", "Vis de la dérive : boudin, arête dorsale, détecteur de givre", "[M] [P] N14NX", (0, 15, 9), niv=2, ouvert=1, atlas="U")
    deux(decal(vp, vl), "QUEUE_VIS_PLAN_{}", "FUSELAGE", "Vis du plan horizontal {0} : boudin, longeron", "[M] [P] N14NX, N2PD", (20, 2, 8), niv=2, ouvert=1, atlas="U")
    d(vq, "QUEUE_VIS_DIRECTION", "QUEUE_DIRECTION", "Vis de la gouverne de direction : joint du haut, plaque de charnière, avant du tab", "[M] [P] N14NX, N961PG", (0, 12, -21), niv=2, ouvert=1, atlas="U")
    deux(hp, "QUEUE_VIS_PROFONDEUR_{}", "QUEUE_PROFONDEUR_{}", "Vis noyées dans la peinture de la profondeur {1} : fente du tab, corne, trappes rondes du dessous", "[M] [P] N2PD", (24, 2, -17), niv=2, ouvert=1, atlas="H")
    hr = decal(vr, ht, vn); d(decal(hv, vc, hr, miroir(hr), hl, miroir(hl)), "QUEUE_VIS_VENTRE", "FUSELAGE", "Vis noyées dans la peinture : porte de visite arrière, congés d'emplanture, cône, antennes NAV, tablier, rivets du longeron du plan", "[M] [P]", (0, -17, 0), niv=2, ouvert=1, atlas="H")
    # joints de tôle, mastic, rangs de rivets affleurants
    t = toles(peau); t[("QUEUE_DIRECTION", "H")] = decal(t[("QUEUE_DIRECTION", "H")], hq); de = {"FUSELAGE": "de la partie fixe de l'empennage et de la porte de visite arrière", "QUEUE_DIRECTION": "de la gouverne de direction", "QUEUE_TAB_DIR": "du tab de direction", "QUEUE_PROFONDEUR_G": "de la profondeur gauche", "QUEUE_PROFONDEUR_D": "de la profondeur droite"}
    for (os_, l), q in t.items(): d(q, "QUEUE_TOLE" + ("_NOIRE" if l == "N" else "") + ("" if os_ == "FUSELAGE" else os_[5:]), os_, ("Joints noirs " if l == "N" else "Joints de tôle, mastic et rivets affleurants ") + de[os_], "[M] N14NX, N961PG, N2PD", (0, 0, 0), niv=2, ouvert=1, atlas=l)
    return L


# ================================================================== lignes peintes et feu
def fil(C, pas=1.5, ferme=False):
    """polyligne à deux coordonnées, redécoupée au pas voulu."""
    C = np.asarray(C, float); C = np.vstack([C, C[:1]]) if ferme else C; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; t = np.unique(np.round(np.r_[s, np.linspace(0, s[-1], int(np.ceil(s[-1] / pas)) + 1)], 6)); return np.stack([np.interp(t, s, C[:, i]) for i in (0, 1)])


def cercle(c0, c1, r, n=40): t = np.linspace(0, 360, n + 1); return c0 + r * cs(t), c1 + r * sn(t)


def LIGNES():
    """plus rien n'est peint : les joints et les rivets sont des bandes (voir toles), nettes de près et de la couleur de n'importe quelle livrée."""
    return []


FEUX = [dict(nom=n, genre=g, p=tuple(np.round(C_FEU + 1.2 * N_FEU, 3).tolist()), dir=(0, 0, -1), piece="QUEUE_FEU_DIODES") for n, g in (("FEU_QUEUE", "nav"), ("FEU_ECLATS_QUEUE", "strobe"))]      # blancs, vers l'arrière : position et éclats, dans le même boîtier

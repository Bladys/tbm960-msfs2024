# -*- coding: utf-8 -*-
"""Fermeture du carenage d'emplanture derriere le longeron arriere, pour l'avion avec ses ailes.

Sans aile, le carenage est ferme par une grande nervure verte ajouree (KARMAN_CARENAGE_NERVURE, KARMAN_CARENAGE_RAIDISSEURS). Avec l'aile, seule sert la partie derriere le longeron : volet sorti, on la voit
entre le bout du volet et le carenage. Devant AR0 (cachee par la paroi d'emplanture de l'aile) : une tole pleine percee pour l'arbre des volets [E]. Derriere AR0 : une paroi au ras du bord du
carenage, qui prolonge sa peau par un arrondi, comme sur la photo du 940 DGA 1372 volets a 34 degres (passage doux du clair au sombre, net pres du coin de la levre) [M] pour la forme generale.
La teinte vient d'un petit carre propre du carenage voisin (meme planche de texture) : elle suit donc les trois peintures."""
import math
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon, barycentric_transform
import msfs

IN = .0254
AVANT = -170.95                                                                  # bord avant : juste derriere la fenetre de la ferrure arriere
ARBRE, R_ARBRE = (-22.71, -172.61), 1.25                                         # passage de l'arbre des volets (y, a) et son rayon (MVOLET_SORTIE)
AR0, LEVRE, FIN = -184.95, -185.74, -195.75                                     # debut de la paroi au ras du bord ; debut du recouvrement de la peau (juste derriere la levre d'extrados de l'aile, a -185.69) ; fin (les deux levres du carenage se rejoignent a -196)
POSE, DEBORD, RECOUVRE, R_MAX = .012, .030, .25, 1.0                             # la paroi passe a POSE au-dessus de la peau sur RECOUVRE pouces, puis a DEBORD du bout de la levre (le bout du volet est a .14)
CARRE = (-16.2, -182.0)                                                          # centre (y, a) du carre de peinture emprunte au carenage
B = lambda p: Vector((p[0] * IN, -p[2] * IN, p[1] * IN))                          # H (x, y, a) en pouces -> Blender


def positions(o):
    v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3) / IN; return np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)


def contour(o, sg, n=44):
    """bords bas et haut de l'ame de la nervure, de AVANT jusqu'a la pointe : coupes a bras constant."""
    P = positions(o); T = np.array([[P[i] for i in p.vertices] for p in o.data.polygons if len(p.vertices) == 3]); plan = float(np.abs(P[:, 0]).max()); A = np.linspace(AVANT, AR0, n); bas, haut = [], []
    for a in A:
        d = T[..., 2] - a; y = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            k = d[:, i] * d[:, j] < 0; f = d[k, i] / (d[k, i] - d[k, j]); y.append(T[k, i, 1] + f * (T[k, j, 1] - T[k, i, 1]))
        y = np.concatenate(y); assert len(y), a; bas.append((float(y.min()), float(a))); haut.append((float(y.max()), float(a)))
    return plan, bas, haut


def coupe(P, T, a):
    """polylignes fermees (bras, hauteur) de la coupe a = cste ; sommets soudes par la position."""
    S = {}; cle = lambda p: (round(float(p[0]), 4), round(float(p[1]), 4))
    for t in T:
        q = P[t]; d = q[:, 2] - a; c = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            if (d[i] > 0) != (d[j] > 0): k = d[i] / (d[i] - d[j]); c.append(cle((q[i] + (q[j] - q[i]) * k)[:2]))
        if len(c) == 2 and c[0] != c[1]: S.setdefault(c[0], []).append(c[1]); S.setdefault(c[1], []).append(c[0])
    vus, R = set(), []
    for p0 in sorted(S, key=lambda p: (len(S[p]), p)):
        if p0 in vus: continue
        ch = [p0]; vus.add(p0)
        while True:
            n = [q for q in S[ch[-1]] if q not in vus]
            if not n: break
            ch.append(n[0]); vus.add(n[0])
        R.append(np.array(ch))
    return R


def levres(P, T, a):
    """bout de la levre haute, point de la peau exterieure RECOUVRE plus haut, sens de la peau a cet endroit ; bout de la levre basse."""
    R = coupe(P, T, a); X = np.vstack([np.column_stack([c, np.full(len(c), i), np.arange(len(c))]) for i, c in enumerate(R)]); xm = X[:, 0].max(); M = X[X[:, 0] > xm - .35]; mil = (M[:, 1].max() + M[:, 1].min()) / 2 if np.ptp(M[:, 1]) > .30 else None
    if mil is None: return None
    h, b = X[(X[:, 1] > mil)], X[X[:, 1] <= mil]; h = h[h[:, 0].argmax()]; b = b[b[:, 0].argmax()]; c = R[int(h[2])]; k = int(h[3]); best = None
    for sens in (1, -1):
        c_ = np.roll(c, -k, 0) if sens > 0 else np.roll(c, -k - 1, 0)[::-1]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c_, axis=0), axis=1))]; q = np.array([np.interp(RECOUVRE, s, c_[:, i]) for i in (0, 1)]); q2 = np.array([np.interp(.07, s, c_[:, i]) for i in (0, 1)])
        if best is None or q.sum() > best[0].sum(): best = (q, q2)
    t = best[1] - best[0]; return h[:2], best[0], t / np.linalg.norm(t), b[:2]


def profil(P, T, a, recouvre, nl=4, na=8, nm=5):
    """profil (bras, hauteur) de la paroi a la station a : peau, arrondi, paroi, jusqu'a la levre basse."""
    r = levres(P, T, a)
    if r is None: return None
    h, p1, t0, b = r; bas = np.array([b[0] + .004, b[1] + .02])
    if not recouvre:                                                                 # sous la levre de l'aile : rien ne depasse du carenage
        x = min(h[0], 29.60) - .015; return np.array([(x, h[1] - .03)] * (nl + na) + [(x + (bas[0] - .02 - x) * k / nm, h[1] - .03 + (bas[1] - h[1] + .03) * k / nm) for k in range(1, nm + 1)])
    n0 = np.array([-t0[1], t0[0]]); n0 = n0 if n0.sum() > 0 else -n0; p1 = p1 + POSE * n0; w = np.array([h[0] + DEBORD, h[1]]); t1 = bas - w; L = np.linalg.norm(t1); t1 = t1 / L; k = np.linalg.solve(np.column_stack([t0, -t1]), w - p1); I = p1 + t0 * k[0]     # coin : peau prolongee et paroi
    ph = math.acos(max(-1.0, min(1.0, float(t0 @ t1)))); jeu = np.linalg.norm(I - h) - .006; R_ = min(R_MAX, jeu / (1 / math.cos(ph / 2) - 1)) if ph > .02 else R_MAX; l = min(R_ * math.tan(ph / 2), .85 * k[0], .6 * np.linalg.norm(bas - I)); q0, q1 = I - t0 * l, I + t1 * l
    A = [p1 + (q0 - p1) * i / nl for i in range(nl)]; C = [(1 - u) ** 2 * q0 + 2 * u * (1 - u) * I + u * u * q1 for u in np.linspace(0, 1, na)]; D = [q1 + (bas - q1) * i / nm for i in range(1, nm + 1)]; return np.array(A + C + D)


def paroi(peau, sg):
    """paroi arrondie : sommets H, faces (dehors = cote volet)."""
    P = positions(peau); P[:, 0] *= sg; T = np.array([[p.vertices[0], p.vertices[i], p.vertices[i + 1]] for p in peau.data.polygons for i in range(1, len(p.vertices) - 1)]); z = P[T][..., 2]; k = (z.max(1) > FIN - .3) & (z.min(1) < AR0 + .3); T = T[k]
    A = [(AR0, 0), (LEVRE + .04, 0), (LEVRE, 1)] + [(LEVRE + (FIN - LEVRE) * u, 1) for u in np.linspace(0, 1, 19)[1:]]; S = []
    for a, r in A:
        p = profil(P, T, a + .0013, r)
        if p is None: break
        S.append(np.column_stack([p, np.full(len(p), a)]))
    V = np.array(S); m, n = V.shape[:2]; assert m >= 16, m; F = []
    for i in range(m - 1):
        for j in range(n - 1):
            q = [i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j]; W = V.reshape(-1, 3)
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                c = np.cross(W[t[1]] - W[t[0]], W[t[2]] - W[t[0]])
                if np.linalg.norm(c) > 1e-7: F.append(t if c[0] + c[1] * .3 > 0 else t[::-1])
    W = V.reshape(-1, 3).copy(); W[:, 0] *= sg; return W, F if sg > 0 else [f[::-1] for f in F]


def ajoute():
    for c, sg in (("G", 1), ("D", -1)):
        src, peau = bpy.data.objects["KARMAN_CARENAGE_NERVURE_" + c], bpy.data.objects["KARMAN_CARENAGE_AR_" + c]; plan, bas, haut = contour(src, sg); t = np.linspace(0, 2 * math.pi, 28, endpoint=False); trou = [(ARBRE[0] + R_ARBRE * math.sin(w), ARBRE[1] + R_ARBRE * math.cos(w)) for w in t]
        ext = bas + haut[::-1]; Q = ext + trou; F = tessellate_polygon([[Vector((a, y, 0)) for y, a in ext], [Vector((a, y, 0)) for y, a in trou]]); V = [B((sg * plan, y, a)) for y, a in Q]; faces = []
        for f in F:
            n = (V[f[1]] - V[f[0]]).cross(V[f[2]] - V[f[0]])
            if n.length > 1e-12: faces.append(tuple(f) if n.x * sg > 0 else tuple(f)[::-1])
        W, F2 = paroi(peau, sg); n0 = len(Q); Q = Q + [(y, a) for _, y, a in W]; V = V + [B(p) for p in W]
        for t_ in F2:
            n = (V[n0 + t_[1]] - V[n0 + t_[0]]).cross(V[n0 + t_[2]] - V[n0 + t_[0]]); assert n.length > 0; faces.append(tuple(n0 + k for k in t_))
        me = bpy.data.meshes.new("KARMAN_CARENAGE_FERMETURE_" + c); me.from_pydata(V, [], faces); me.polygons.foreach_set("use_smooth", np.array([min(p) >= n0 for p in faces])); me.materials.append(src.data.materials[0])
        arbre = BVHTree.FromPolygons([v.co for v in peau.data.vertices], [p.vertices for p in peau.data.polygons]); uvp = peau.data.uv_layers["UVMap"].data; UV = []
        for y, a in Q:
            q = B((sg * 60.0, CARRE[0] + (y + 21.0) * .25, CARRE[1] + (a + 184.0) * .08)); p, _, i, _ = arbre.ray_cast(q, Vector((-sg, 0, 0))); assert p is not None, (y, a); f = peau.data.polygons[i]; co = [peau.data.vertices[k].co for k in f.vertices][:3]; u = [Vector((*uvp[k].uv, 0)) for k in f.loop_indices][:3]; UV.append(barycentric_transform(p, *co, *u)[:2])
        l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", np.array([UV[k] for k in [x.vertex_index for x in me.loops]], np.float32).ravel()); me.attributes.new("sorte", "INT", "FACE"); msfs.couleur_blanche(me); me.update()
        o = bpy.data.objects.new(me.name, me)
        for k in src.keys(): o[k] = src[k]
        o["libelle"], o["ref"], o["eclate"], o["finitions"], o["densite"] = "Fermeture du carénage %s derrière le longeron arrière : le bout du volet glisse le long de cette paroi" % ("gauche" if sg > 0 else "droit"), "[E]", (17.0 * sg, 0.0, 0.0), "fuselage_ext", 1.0; src.users_collection[0].objects.link(o); U = np.array(UV); print("FERMETURE", o.name, len(me.polygons), "faces, plan x %.2f, a %.2f a %.2f, uv %.4f..%.4f %.4f..%.4f" % (sg * plan, AVANT, haut[-1][1], U[:, 0].min(), U[:, 0].max(), U[:, 1].min(), U[:, 1].max()), flush=True)

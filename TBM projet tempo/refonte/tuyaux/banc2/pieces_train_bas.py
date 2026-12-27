# -*- coding: utf-8 -*-
"""Module bas du train avant : tube et collier tournants, index de braquage, amortisseur, deux compas, demi-fourche, essieu, boulons, mastic, tresse de masse, freinage.
Tout est decrit dans le repere T de la jambe (X gauche de l'avion, Y le long de la jambe vers le haut, Z vers l'avant), en pouces, dans l'etat statique.
Formes relevees sur le TBM 960 de 2024 vu de face (camera recalee sur les cotes confirmees de cote), sur N961PG et F-HAHF vus de cote, sur la photo officielle "Warranties"
et sur les pieces demontees d'un TBM 700. Les deux compas sont decrits dans leur propre repere : x = X, s le long de la branche vers le genou, w vers la face aux pastilles (dessous)."""
import math
import bmesh
import bpy
import numpy as np
from geo import *
from formes import *
import finitions
import fonte as fd
from fonte import boule, capsule, cylindre, pave, prisme, tourne, plan, boudin, union, moins, inter, gonfle, place, miroir, coule
import cotes_train as K

UX, UY, UZ = (1.0, 0, 0), (0, 1.0, 0), (0, 0, 1.0); O = (0.0, 0, 0)
AXEY = repere(O, UY, UX)                          # revolution autour de la jambe : z local = Y
PYZ = repere(O, UX, UY)                           # contour (Y, Z) extrude suivant X ; dans le repere d'un compas : contour (s, w)
YH, ZH = K.COMPAS_HAUT_T[1:]; YB, ZB = K.COMPAS_BAS_T[1:]; YG, ZG = K.COMPAS_GENOU_T[1:]; YE, ZE = K.AXE[1:]
Y0C, Y1C = K.Y_COLLIER; Y0F, Y1F = K.FOURCHE["tete_y"]; Y0F += .085; RT = K.R_TIGE         # dessous de la tete lu a 7,885 sur la photo de face, camera recalee : contours avant et arriere, anneau noir [P]
R_COLLIER, R_TETE = 1.46, 1.54                    # [P] collier 1,44 a 1,47 ; tete 1,54
R_AXE, R_AXE_B = .405, .362                       # axes creux des pivots, superieur et inferieur [P]
X_PIED = (1.21, 1.90)                             # |X| des pieds des compas [P]
XI_H = 1.185                                      # |X| de la face interieure des pieds du compas superieur : jeu de 0,115 de chaque cote de la patte du collier [P]
X_PATTE, X_NEZ = 1.07, 1.08                       # demi-largeur de la patte du collier et du nez de la fourche, entre les pieds [P]
X_FACE = 1.912                                    # |X| de leurs faces exterieures, usinees planes
TRESSE = "tresse_claire" if "tresse_claire" in finitions.F else "soute_kaki"            # torons ternis, kaki clair ; finitions absentes de la palette commune : les plus proches des couleurs mesurees, en attendant [P]
LISIERE = "tresse_brune" if "tresse_brune" in finitions.F else "joint_brun"             # bords et creux de la tresse, brun sombre [P]
COSSE = "tresse_metal"                            # ses cosses serties sont restees claires [P]


def revx(profil, y, z, n, fin, **k):
    """Revolution autour d'un axe parallele a X ; profil [(X, rayon)]."""
    return revolution(profil, n, fin, **k).T(repere((0, y, z), UX, UY))


def revy(profil, n, fin, **k):
    """Revolution autour de la jambe ; profil [(Y, rayon)]."""
    return revolution(profil, n, fin, **k).T(AXEY)


# ================================================================== fonderies : aretes nettes, mastic bossele
def _aretes(f, V, F, pas, tours=3):
    """Ramene les sommets voisins d'une arete vive sur cette arete : point le plus proche des plans tangents des faces voisines."""
    n = len(V)
    for _ in range(tours):
        C = fd._projette(f, V[F].mean(1), 2, pas); N = fd.gradient(f, C, .003); d = (N * C).sum(1); A = np.zeros((n, 3, 3)); b = np.zeros((n, 3)); k = np.bincount(F.ravel(), minlength=n).astype(float)
        for i in range(3):
            for p in range(3):
                b[:, p] += np.bincount(F[:, i], N[:, p] * d, n)
                for q in range(3): A[:, p, q] += np.bincount(F[:, i], N[:, p] * N[:, q], n)
        l = .02 * np.maximum(k, 1); A[:, [0, 1, 2], [0, 1, 2]] += l[:, None]; W = np.linalg.solve(A, (b + l[:, None] * V)[..., None])[..., 0]; D = W - V; m = np.linalg.norm(D, axis=1, keepdims=True); V = V + D * np.minimum(1, .7 * pas / np.maximum(m, 1e-9))
    return V


def _calque(V, F, R, brut, trous):
    """Au bord des petits trous perces dans une toile, reprend l'ombrage qu'elle avait avant le percage : sinon les longs triangles qui partent du trou font des trainees ; la paroi du trou recoit ses normales exactes. trous : [(centre, axe, rayon)]."""
    from mathutils.kdtree import KDTree
    V0, F0 = brut; v = F.ravel(); a, b = KDTree(len(V0)), KDTree(len(V))
    for i, q in enumerate(V0): a.insert(q, i)
    for i, q in enumerate(V): b.insert(q, i)
    a.balance(); b.balance(); T = V0[F0]; N0 = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N0 /= np.maximum(np.linalg.norm(N0, axis=1, keepdims=True), 1e-12)
    G = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-12)
    for c, u, q in trous:
        c, u = np.array(c, float), np.array(u, float); d = V - c; d = np.abs(np.linalg.norm(d - np.outer(d @ u, u), axis=1) - q)
        for i in np.nonzero(d < .02)[0]:
            if a.find(V[i])[2] < 1e-4: continue
            e = c - V[i]; e -= (e @ u) * u; e /= max(np.linalg.norm(e), 1e-9)
            for l in np.nonzero(v == i)[0]:
                h = float(G[l // 3] @ u)
                if abs(h) < .9: R[l] = e * math.sqrt(1 - h * h) + u * h; continue
                k = np.nonzero(N0 @ R[l] > .5)[0]; A, e1, e2 = T[k, 0], T[k, 1] - T[k, 0], T[k, 2] - T[k, 0]; p = V[i] - A; g11, g12, g22 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1); p1, p2 = (p * e1).sum(1), (p * e2).sum(1); D = np.maximum(g11 * g22 - g12 * g12, 1e-15)
                s, t = (g22 * p1 - g12 * p2) / D, (g11 * p2 - g12 * p1) / D; h = np.abs((p * N0[k]).sum(1)) + np.maximum(0, np.maximum(-np.minimum(s, t), s + t - 1)); j = int(h.argmin()); w = np.clip([1 - s[j] - t[j], s[j], t[j]], 0, 1); n = np.zeros(3)
                for x, y in zip(w, F0[k[j]]):
                    z = np.nonzero(v == b.find(V0[y])[1])[0]; n += x * R[z[(R[z] @ N0[k[j]]).argmax()]]
                R[l] = n / max(np.linalg.norm(n), 1e-12)


def _normales(o, f, M, vif=.022, angle=50, plat=True, brut=None, trous=()):
    """Normales relues sur le champ un peu a l'interieur de chaque face, puis moyennees autour de chaque sommet entre faces qui font moins de angle degres ; plat : les faces larges commandent, les petits pans prennent le degrade ; sinon moyenne par aires, pour les formes souples."""
    me = o.data; W = np.diag([IN, IN, IN, 1.0]) @ np.array(VERS_BLENDER) @ np.array(M, float); I = np.linalg.inv(W); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3) @ I[:3, :3].T + I[:3, 3]
    F = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", F); F = F.reshape(-1, 3); C = V[F].mean(1); d = C[:, None] - V[F]; l = np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-9)
    N = fd.gradient(f, fd._projette(f, (V[F] + d * np.minimum(vif / l, .34)).reshape(-1, 3), 1, .03), .003); a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; G = np.cross(b - a, c - a); A = np.linalg.norm(G, axis=1); G = np.repeat(G / np.maximum(A, 1e-12)[:, None], 3, 0); h = A / np.maximum(np.linalg.norm(np.stack([b - a, c - b, a - c]), axis=2).max(0), 1e-9); A = np.repeat(A * (h * h + 1e-6) if plat else A, 3)
    k = (N * G).sum(1) < .35; N[k] = G[k]; R = N.copy(); v = F.ravel(); o1 = np.lexsort((-A, v)); deb = np.r_[0, np.nonzero(np.diff(v[o1]))[0] + 1, len(v)]; seuil = math.cos(math.radians(angle))
    for i, j in zip(deb[:-1], deb[1:]):
        t = o1[i:j]; Q = N[t]; reste = np.ones(len(t), bool)
        while reste.any():
            q = np.nonzero(reste)[0]; g = q[Q[q] @ Q[q[0]] > seuil]; g = g if len(g) else q[:1]; m = (Q[g] * (A[t[g]] + 1e-15)[:, None]).sum(0); R[t[g]] = m / max(np.linalg.norm(m), 1e-12); reste[g] = False
    if len(trous): _calque(V, F, R, brut, trous)
    RN = W[:3, :3] / IN; me.normals_split_custom_set((R @ RN.T).tolist()); me.update(); return o


def _maille(m, g, lo, hi, pas):
    """Maillage ferme du champ g : si la grille tombe mal et qu'une face d'aire nulle s'est perdue, elle est decalee d'une fraction de maille."""
    for k in range(6):
        V, F = m(g, np.asarray(lo, float) - .29 * k * pas, hi, pas); E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
        if (np.unique(E[:, 0] * (F.max() + 1) + E[:, 1], return_counts=True)[1] == 2).all(): break
    return V, F


def _coque(V, F):
    """Garde les grandes coques d'un maillage : un copeau laisse entre deux coupes disparait."""
    e = np.arange(len(V))
    while True:
        m = np.repeat(e[F].min(1), 3); q = e.copy(); np.minimum.at(q, F.ravel(), m); q = q[q]
        if (q == e).all(): break
        e = q
    c = e[F[:, 0]]; u, n = np.unique(c, return_counts=True); F = F[np.isin(c, u[n > .03 * n.max()])]; g = np.unique(F); t = np.zeros(len(V), np.int64); t[g] = np.arange(len(g)); return V[g], t[F]


def _reduit(V, F, n, soin=(), force=.002):
    """Reduction d'un maillage ferme a n triangles ; soin : boules [(centre, rayon)] dont les petits contours sont menages."""
    if n >= len(F): return V, F
    me = bpy.data.meshes.new("r"); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new("r", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("d", "DECIMATE"); m.ratio = n / len(F); m.use_collapse_triangulate = True
    if len(soin):
        g = o.vertex_groups.new(name="s"); w = np.ones(len(V))
        for c, q in soin: w = np.minimum(w, np.clip((np.linalg.norm(V - np.array(c, float), axis=1) - q) / (.3 * q), 0, 1) * .5 + .5)
        g.add(np.nonzero(w >= 1)[0].tolist(), 1.0, "REPLACE")
        for i in np.nonzero(w < 1)[0]: g.add([int(i)], float(w[i]), "REPLACE")
        m.vertex_group = "s"; m.vertex_group_factor = force
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); q = o.evaluated_get(dg).to_mesh(); A = np.empty(len(q.vertices) * 3); q.vertices.foreach_get("co", A); q.calc_loop_triangles(); B = np.empty(len(q.loop_triangles) * 3, np.int32); q.loop_triangles.foreach_get("vertices", B); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return A.reshape(-1, 3), B.reshape(-1, 3).astype(np.int64)


def _defroisse(f, V, F, seuil=.35, tours=60):
    """Defait les plis que laisse la reduction. Chaque face couchee ou retournee par rapport au champ est corrigee par la meilleure de ces operations : basculer une de ses aretes, ou fondre deux de ses sommets en un seul, pose sur la surface."""
    V, F = [np.array(v, float) for v in V], [tuple(t) for t in np.asarray(F).tolist()]

    def cosinus(T):
        G = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(G, axis=1); return (fd.gradient(f, fd._projette(f, T.mean(1), 1, .03), .003) * G).sum(1) / np.maximum(A, 1e-12), A / 2

    def prix(T):                                                                                      # faces couchees, puis ecart d'orientation et ecart a la surface
        T = np.array(T, float).reshape(-1, 3, 3); q, A = cosinus(T); h = 2 * A / np.maximum(np.linalg.norm(T - np.roll(T, 1, 1), axis=2).max(1), 1e-9); m = np.concatenate([T.mean(1), (T + np.roll(T, 1, 1)).reshape(-1, 3) / 2]); return (q < seuil).sum() + 5 * (A * (1 - q) ** 2).sum() + 3 * np.abs(f(m)).sum() / len(m) * len(T) + .2 * (h < .004).sum()
    vus, faits = set(), 0
    for _ in range(tours):
        q, A = cosinus(np.array(V)[np.array(F)]); L = [k for k in np.argsort(-A * (q < seuil)) if q[k] < seuil and F[k] not in vus]
        if not L: break
        k = int(L[0]); vus.add(F[k]); D = {(t[i], t[(i + 1) % 3]): n for n, t in enumerate(F) for i in range(3)}; tour = {}
        for n, t in enumerate(F):
            for a in t: tour.setdefault(a, set()).add(n)
        mieux = (-1e-4, None, None, None)
        for i in range(3):
            a, b, c = F[k][i], F[k][(i + 1) % 3], F[k][(i + 2) % 3]; g = D.get((b, a))
            if g is None: continue
            d = next(v for v in F[g] if v not in (a, b))
            if (c, d) not in D and (d, c) not in D:                                                   # basculement
                N = [(a, d, c), (d, b, c)]; e = prix([[V[v] for v in t] for t in N]) - prix([[V[v] for v in F[n]] for n in (k, g)])
                if e < mieux[0]: mieux = (e, (k, g), N, None)
            va, vb = ({v for n in tour[u] for v in F[n]} - {a, b} for u in (a, b))
            if va & vb == {c, d}:                                                                     # fusion de a et b
                S = tour[a] | tour[b]; R = [tuple(a if v == b else v for v in F[n]) for n in S if n not in (k, g)]; avant = prix([[V[v] for v in F[n]] for n in S])
                for P in (V[a], V[b], fd._projette(f, (V[a] + V[b])[None] / 2, 2, .05)[0]):
                    e = prix([[P if v == a else V[v] for v in t] for t in R]) - avant
                    if e < mieux[0]: mieux = (e, tuple(S), R, (a, P))
        if mieux[1] is None: continue
        F = [t for n, t in enumerate(F) if n not in set(mieux[1])] + mieux[2]; faits += 1
        if mieux[3]: V[mieux[3][0]] = np.array(mieux[3][1])
    q, A = cosinus(np.array(V)[np.array(F)]); print("      plis : %d corriges, restent %s" % (faits, [(round(float(q[k]), 2), round(float(A[k]), 4), [round(float(x), 2) for x in np.mean([V[v] for v in F[k]], 0)]) for k in np.nonzero(q < seuil)[0]])); F = np.array(F); g = np.unique(F); t = np.zeros(len(V), np.int64); t[g] = np.arange(len(g)); return np.array(V)[g], t[F]


def _triangles(p):
    """Sommets et triangles d'une Piece."""
    from mathutils.geometry import tessellate_polygon
    F = []
    for f in p.f:
        if len(f) == 3: F.append(f); continue
        n = sum((np.cross(p.v[f[i]] - p.v[f[0]], p.v[f[i + 1]] - p.v[f[0]]) for i in range(1, len(f) - 1)), np.zeros(3))
        for t in tessellate_polygon([[tuple(p.v[i]) for i in f]]):
            a, b, c = (f[i] for i in t); F.append((a, b, c) if np.cross(p.v[b] - p.v[a], p.v[c] - p.v[a]) @ n > 0 else (a, c, b))
    return p.v, np.array(F, np.int64)


def _neufs(bm, V, tous):
    """Sommets d'un bmesh absents de la liste V : ceux que les coupes ont crees (ou tous)."""
    if tous: return set(bm.verts)
    from mathutils.kdtree import KDTree
    a = KDTree(len(V))
    for i, v in enumerate(V): a.insert(v, i)
    a.balance(); return {v for v in bm.verts if a.find(v.co)[2] > 1e-4}


def _taille(V, F, outils, epure=True):
    """Retire d'un maillage ferme les outils d'usinage, Pieces fermees : cercles et chanfreins exacts, poses apres la reduction. epure : refond aussi les facettes presque planes loin des coupes."""
    T = []
    for v, t in [(V, F)] + [_triangles(q) for q in outils]:
        me = bpy.data.meshes.new("u"); me.from_pydata(np.asarray(v, float).tolist(), [], np.asarray(t).tolist()); o = bpy.data.objects.new("u", me); bpy.context.scene.collection.objects.link(o); T.append(o)
    booleen(T[0], T[1:]); jette(*T[1:]); me = T[0].data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.004); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.002); k = _neufs(bm, V, epure); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(2.5), verts=list(k), edges=[e for e in bm.edges if e.verts[0] in k or e.verts[1] in k]); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.calc_loop_triangles(); A = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", A); B = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", B); jette(T[0]); return A.reshape(-1, 3), B.reshape(-1, 3).astype(np.int64)


def foret(profil, M, n):
    """Usinage de revolution : profil [(z, rayon)] ferme par l'axe Z du repere M. Rend (Piece, champ)."""
    return revolution(profil, n, "train_blanc").T(M), tourne(profil, M)


def poche(c, M, fond, g, ch=.02, bas=.03, haut=.60, pli=None):
    """Usinage d'une poche : contour c du plan XY de M, fond plat a z = fond, ouverte vers +z a travers la surface g = 0 ; pan coupe au pied, chanfrein du bord qui suit la surface.
    pli : (x, pente) : du cote des x plus petits, le fond remonte de pente (alors sans pan coupe au pied). Rend (Piece, champ)."""
    M = np.array(M, float); C = [tuple(q) for q in c]; C = C if aire(C) > 0 else C[::-1]; I = np.linalg.inv(M); bas = 0.0 if pli else bas
    if pli:                                                                                           # un sommet sur la ligne de pli a chaque passage
        D = []
        for a, b in zip(C, C[1:] + C[:1]):
            D.append(a)
            if (a[0] - pli[0]) * (b[0] - pli[0]) < -1e-9: t = (pli[0] - a[0]) / (b[0] - a[0]); D.append((pli[0], a[1] + t * (b[1] - a[1])))
        C = D
    n = len(C); pol = fd._polygone(C); sol = (lambda x: fond + pli[1] * np.maximum(pli[0] - x, 0)) if pli else (lambda x: fond + 0 * x); inc = 1 / math.hypot(1, pli[1]) if pli else 1.0; Z = fond + np.linspace(0, haut, 121)

    def leve(D, cible):                                                                               # hauteur ou la surface decalee de cible passe au-dessus de chaque point
        H = np.stack([g(np.c_[np.array(D), np.full(n, z)] @ M[:3, :3].T + M[:3, 3]) - cible for z in Z], 1); k = np.clip((H > 0).argmax(1), 1, len(Z) - 1); i = np.arange(n); a, b = H[i, k - 1], H[i, k]; return Z[k - 1] + (Z[k] - Z[k - 1]) * np.clip(-a / np.maximum(b - a, 1e-9), 0, 1)
    D, E = rentre(C, -ch), rentre(C, -3 * ch); z0 = sol(np.array(C)[:, 0]); z1 = np.maximum(leve(C, -ch), z0 + bas + .002); z2 = np.maximum(leve(D, 0.0), z1 + .002); z3 = np.maximum(leve(E, 2 * ch), z2 + .002); e = np.ones(n); zh = float(z3.max()) + .20
    R = ([(rentre(C, bas), z0)] if bas else []) + [(C, z0 + bas), (C, z1), (D, z2), (E, z3), (E, zh * e)]; m = len(R) - 1; V = np.vstack([np.c_[np.array(q), z] for q, z in R]); F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(m) for i in range(n)] + [tuple(m * n + i for i in range(n))]
    if pli:
        x = np.array(C)[:, 0] - pli[0]; F += [tuple(int(i) for i in np.nonzero(w)[0][::-1]) for w in (x > -1e-9, )]; q = np.nonzero(x < 1e-9)[0]; d = int(np.nonzero(np.diff(q) > 1)[0][0]) + 1 if (np.diff(q) > 1).any() else 0; F.append(tuple(int(i) for i in np.r_[q[d:], q[:d]][::-1]))
        q = np.nonzero(x > -1e-9)[0]; d = int(np.nonzero(np.diff(q) > 1)[0][0]) + 1 if (np.diff(q) > 1).any() else 0; F[-2] = tuple(int(i) for i in np.r_[q[d:], q[:d]][::-1])
    else: F.append(tuple(range(n))[::-1])

    def f(P):
        q = P @ I[:3, :3].T + I[:3, 3]; d, z = pol(q[:, :2]), q[:, 2]; u = (sol(q[:, 0]) - z) * inc; p = np.maximum(d, u); p = np.maximum(p, (d + bas + fond - z) * .7071) if bas else p; return np.maximum(np.minimum(p, np.maximum((d - ch - g(P)) * .7071, u)), z - zh)
    return Piece().ajoute(V, F, [[(0.0, 0.0)] * len(q) for q in F], "train_blanc").T(M), f


def coulee(L, nom, fin="train_blanc", M=None, pas=.045, zones=(), nettes=True, plaques=(), soin=(), force=.006, biais=None, outils=(), angle=50, plat=True, epure=True, trous=()):
    """Piece de fonderie en un ou plusieurs volumes : [(champ, lo, hi, triangles)]. Chaque volume a sa boite et son budget ; outils : usinages exacts [(Piece, champ)] retires au premier volume apres sa reduction ; trous : [(centre, axe, rayon)] des petits percages, pour l'ombrage ; plaques : [(Piece, champ)] ajoutees telles quelles. Aretes usinees nettes.
    biais : matrice 3x3 qui incline la grille de calcul pour qu'elle suive une nervure oblique (triangles longs et reguliers)."""
    m0 = fd.maille; M = K.T2H if M is None else M; brut = []; f = union(moins(L[0][0], *[q[1] for q in outils]), *[q[0] for q in L[1:]], *[q[1] for q in plaques])

    def m1(*_):
        V, F, k = [], [], 0
        for g, lo, hi, n in L:
            if biais is None: v, t = _maille(m0, g, lo, hi, pas)
            else:
                S = np.array(biais, float); q = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) @ np.linalg.inv(S).T; v, t = _maille(m0, lambda Q, g=g: g(Q @ S.T), q.min(0), q.max(0), pas); v = v @ S.T
            v, t = _coque(v, t); v, t = _reduit(_aretes(g, v, t, pas) if nettes else v, t, n, soin, force); v, t = _defroisse(g, v, t); brut.append((v, t)); v, t = _taille(v, t, [q for q, _g in outils], epure) if outils and not k else (v, t); V.append(v); F.append(t + k); k += len(v)
        for q, _g in plaques:
            v, t = _triangles(q); V.append(v); F.append(t + k); k += len(v)
        return np.vstack(V), np.vstack(F)
    fd.maille = m1
    try:
        return _normales(coule(f, None, None, nom, 0, fin, M, pas, zones=zones, vif=.03), f, M, angle=angle, plat=plat, brut=brut and brut[0], trous=trous)
    finally:
        fd.maille = m0


def _onde(P, k, g):
    x, y, z = (np.asarray(P, float) * k).T
    return np.sin(x + 1.3 * np.sin(.9 * y + g) + g) * np.sin(1.1 * y + .7 * np.sin(1.3 * z + 2 * g) + .5 * g) + .6 * np.sin(1.9 * z + .8 * np.sin(1.7 * x) + 3 * g) * np.sin(2.1 * x + 1.1 * y + g)


def bosse(f, a, k, g=0.0):
    """Surface irreguliere, posee a la spatule : f deplacee de a pouces environ, k = frequence (radians par pouce), g = graine."""
    return lambda P: f(P) - a * _onde(P, k, g)


def froisse(p, a, k, g, fixe=None):
    """Deplace les sommets d'une revolution par la meme onde (cordons de joint)."""
    n = p.v - (p.v * [0, 1, 0]); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); w = _onde(p.v, k, g)[:, None]; m = np.ones(len(p.v)) if fixe is None else (~fixe(p.v)).astype(float); p.v = p.v + (n * w * a + np.array([0, 1.0, 0]) * a * .8 * _onde(p.v, k * 1.1, g + 2)[:, None]) * m[:, None]; return p


def colonne(contour, niveaux, fins):
    """Prisme a chanfreins le long de Z : contour convexe du plan XY, niveaux [(z, retrait)], une finition par etage ; ferme par deux couvercles."""
    C = [tuple(q) for q in contour]; C = C if aire(C) > 0 else C[::-1]; m = len(C); V, F, UV, M = [], [], [], []; h = 0.0
    for z, d in niveaux:
        V += [(x, y, z) for x, y in (rentre(C, d) if d else C)]
    for k in range(len(niveaux) - 1):
        dz = max(abs(niveaux[k + 1][0] - niveaux[k][0]), abs(niveaux[k + 1][1] - niveaux[k][1])); arc = 0.0
        for i in range(m):
            j = (i + 1) % m; l = math.dist(C[i], C[j]); F.append((k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i)); UV.append([(arc, h), (arc + l, h), (arc + l, h + dz), (arc, h + dz)]); M.append(fins[k]); arc += l
        h += dz
    n = (len(niveaux) - 1) * m; F.append(tuple(range(m))[::-1]); UV.append([(50 - V[i][0], V[i][1]) for i in F[-1]]); M.append(fins[0]); F.append(tuple(n + i for i in range(m))); UV.append([(80 + V[i][0], V[i][1]) for i in F[-1]]); M.append(fins[-1])
    return Piece().ajoute(V, F, UV, M)


# ================================================================== 1. tube tournant, 2. collier, index, joint, 3. tube chrome
def tube_tournant():
    """Tube interieur du collier 22554 : gris clair, deux portees de bronze, quatre trous de fixation de la bague de tete (caches dans le corps)."""
    r = K.TUBE_TOURNANT["r"]; y0, y1 = K.TUBE_TOURNANT["y"]; e = .012; b0, b1 = (14.60, 16.50), (27.20, 28.75)      # portees de bronze
    P = [(y0, 1.05), (y0, r), (b0[0], r), (b0[0], r + e), (b0[1], r + e), (b0[1], r), (b1[0], r), (b1[0], r + e), (b1[1], r + e), (b1[1], r), (y1 - .03, r), (y1, r - .03), (y1, 1.05)]
    fins = ["bronze" if (abs(P[i][1] - r - e) < 1e-6 and abs(P[(i + 1) % len(P)][1] - r - e) < 1e-6) else "alu_brut" for i in range(len(P))]
    o = objet(revy(P, 16, "alu_brut", ferme=True, fins=fins).T(K.T2H), "tube"); T = [objet(tige(-2, 2, .25, 8, "alu_brut").T(K.T2H @ repere((0, 29.2, 0), (math.cos(a), 0, math.sin(a)))), "t%d" % i) for i, a in enumerate((math.pi / 4, 3 * math.pi / 4))]
    booleen(o, T); jette(*T); nettoie(o); deplie(o); return o


BRIDE_Y, R_FOND, R_BRIDE = 14.395, 1.80, 1.925     # bride du collier, logee dans la bouche de la jupe, dont le bord est a 14,50 : elle en sort de .105, dont .09 de tranche sombre visible de profil (F-HAHF : .10 environ [P]) ; de dessous, fond blanc jusqu'a 1,78 puis bord rouille jusqu'a 1,93 [P] 6prd11


def bride():
    """Tranche de la bride : bord du dessous rouille, chanfrein et flanc bruns, la fine ligne sombre qu'on voit de profil entre la jupe et le collier [P]. Piece et champ."""
    P = [(BRIDE_Y + .012, R_FOND - .024), (BRIDE_Y - .008, R_FOND - .018), (BRIDE_Y + .014, 1.895), (BRIDE_Y + .040, R_BRIDE), (BRIDE_Y + .205, R_BRIDE)]; return revy(P, 40, "train_blanc", ferme=True), tourne(P, AXEY)


def champ_collier():
    """Collier, bride cachee dans la jupe, patte avant du compas superieur : bloc central, epaules courbes, bouts de barillet."""
    f = union(cylindre((0, Y0C, 0), (0, BRIDE_Y + .15, 0), R_COLLIER, .05), cylindre((0, BRIDE_Y, 0), (0, BRIDE_Y + .15, 0), R_FOND, .012), r=.07)
    haut, av = YH + .82, ZH + .88                                                                                                     # dessus de la patte sous la jupe ; face avant [C]
    c = adouci([(haut, .5), (haut, av), (YH - .23, av), (YH - .72, ZH + .29), (YH - .72, .5)], [0, .06, .30, .30, 0], 15)
    patte = prisme(c, PYZ, -.79, .79, .035); baril = cylindre((-X_PATTE, YH, ZH), (X_PATTE, YH, ZH), .655, .035)
    face = adouci([(-X_PATTE, YH - .50), (X_PATTE, YH - .50), (X_PATTE, haut - .03), (-X_PATTE, haut - .03)], [.05, .05, .30, .30], 12)            # epaules vues de face : grand rayon en haut
    prof = adouci([(YH - .60, .4), (haut - .03, .4), (haut - .03, ZH + .48), (YH + .55, ZH + .67), (YH - .20, ZH + .67), (YH - .60, ZH + .1)], [0, 0, .15, .2, .2, .1], 15)
    ailes = inter(prisme(face, np.eye(4), .3, 3.0, .02), prisme(prof, PYZ, -1.2, 1.2, .02), r=.05)
    p = union(union(patte, ailes, r=.045), baril, r=.05); return union(f, p, r=.20)


PRESSION = dict(y=13.45, z=-.14, l=1.93, h=.93)      # etiquette de pression, cote droit du collier [P]


_az = math.radians(16.0); GONFLAGE = dict(y=13.40, z=0.0, l=1.968, h=1.20, n=(math.cos(_az), -math.sin(_az)), x=(-math.sin(_az), -math.cos(_az)))      # tableau de gonflage, cote gauche, tourne de 16 degres vers l'arriere : place, taille et disposition lues sur le film d'un 960 de 2025 [V]


def support_etiquette(E=PRESSION):
    """Mince support cylindrique sous l'etiquette, facettes aux colonnes de la grille du decor : l'etiquette ne s'enfonce nulle part. n, x : normale et sens de lecture dans le plan (X, Z). Piece et champ."""
    (nx, nz), (xx, xz) = E.get("n", (-1.0, 0.0)), E.get("x", (0.0, 1.0)); n = max(2, round(E["l"] / .28)); z = [E["z"] + (i / n - .5) * (E["l"] - .006) for i in range(n + 1)]; z = [z[0] - .012] + z + [z[-1] + .012]; y0, y1 = (E["y"] + c * (E["h"] / 2 + .010) for c in (-1, 1))
    arc = lambda q, Z: [(nx * math.sqrt(q * q - a * a) + xx * a, -(nz * math.sqrt(q * q - a * a) + xz * a)) for a in Z]; c = arc(R_COLLIER + .012, z) + arc(R_COLLIER - .03, z[::-1]); return extrusion(c, y0, y1, fin="train_blanc").T(AXEY), prisme(c, AXEY, y0, y1, 0)


def collier():
    f = champ_collier()
    f = moins(f, cylindre((0, 10, 0), (0, 16, 0), 1.05, 0), cylindre((0, 10, 0), (0, Y0C + .18, 0), 1.345, 0), r=.012)
    f = moins(f, cylindre((-3, YH, ZH), (3, YH, ZH), R_AXE + .012, 0))
    for s in (1, -1):                                                                                                                  # deux fentes de la clef centrale, remplies de mastic
        f = moins(f, pave(repere((s * .395, 13.8, ZH + .88), UZ, UX), .225, 1.62, .24, .02), r=.015)
    rouille, brun = (lambda P, r=r, y=y: np.maximum(r - np.hypot(P[:, 0], P[:, 2]), BRIDE_Y + y - P[:, 1]) for r, y in ((1.79, -.05), (1.875, .015)))          # bord du dessous, puis chanfrein et flanc de la bride
    return coulee([(f, (-1.98, 12.45, -1.98), (1.98, 14.65, 3.08), 2760)], "BAS_COLLIER", plaques=[support_etiquette(), support_etiquette(GONFLAGE), bride()], zones=[(rouille, "ruban_brun"), (brun, "joint_brun")])


def index():
    """Butee mobile : la seule face avant est peinte en rouge, sur .56 de haut ; flancs et arriere en metal gras brun-gris (147, 130, 105 a cote d'un blanc a 237, 231, 207), pied noirci sur .10, dessus blanc [P] 7b222a [V] film de 2025.
    Haut lu a 14,92 sur la photo de face du TBM 960 (cotes : 15,25)."""
    x, z0, z1, y0, y1 = .315, 2.53, 2.97, 14.15, 15.17; c = rect(2 * x, z1 - z0, .018, 0, -(z0 + z1) / 2, 45)
    p = colonne(c, [(y0, 0), (14.37, 0), (y1 - .56, 0), (y1 - .03, 0), (y1, .03)], ["acier_phosphate", "acier_chaud", "acier_chaud", "train_blanc"]); g = [p.v[list(f)] for f in p.f]
    p.m = [("rouge_vif" if q[:, 2].min() > y1 - .57 else "train_blanc") if q[:, 1].max() < .032 - z1 and np.ptp(q[:, 2]) > 0 else m for q, m in zip(g, p.m)]; return p.T(AXEY)


def joint_noir():
    """Joint racleur sous le collier : mastic noir irregulier au ras du bord, levre claire contre le tube chrome."""
    a = revy([(12.64, 1.325), (12.51, 1.325), (12.455, 1.27), (12.40, 1.17), (12.395, 1.07), (12.45, 1.0), (12.64, 1.0)], 32, "mastic_noir", ferme=True)
    a = froisse(a, .013, 7.5, .4, lambda v: v[:, 1] > 12.6); b = froisse(revy([(12.60, .985), (12.435, .985), (12.415, .965), (12.43, RT + .012), (12.60, RT + .012)], 28, "mastic_creme", ferme=True), .004, 6, 1.0, lambda v: v[:, 1] > 12.58)
    return a + b


def piston():
    """Tube chrome de l'amortisseur ; son fond clair affleure sous la tete de fourche."""
    y0, y1 = K.PISTON_Y; P = [(Y0F + .012, 0), (Y0F + .012, .64), (y0, .64), (y0, RT), (y1, RT), (y1, 0)]
    return revy(P, 48, "chrome", fins=["train_blanc"] + ["alu_brut"] * 2 + ["chrome"] * 2)      # le fond a la couleur de la fourche : (152, 143, 137) contre (150, 146, 144) [P] ia07gt


# ================================================================== 4 et 5. compas
def repere_compas(P, G):
    """Repere d'une branche : x = X, y = s vers le genou, z = w, cote des pastilles (dessous)."""
    s = norme(np.array(G) - np.array(P)); return repere(P, (0, -s[2], s[1]), UX)


MB, MH = repere_compas(K.COMPAS_BAS_T, K.COMPAS_GENOU_T), repere_compas(K.COMPAS_HAUT_T, K.COMPAS_GENOU_T)
LB, LH = (float(np.linalg.norm(np.array(K.COMPAS_GENOU_T) - np.array(P))) for P in (K.COMPAS_BAS_T, K.COMPAS_HAUT_T))
R_OEIL = .52                                      # oeil du genou [P]
TROU = (-.605, 2.92)                              # trou de l'ame ou passe le collier de la tresse [P]
S_E = [.7, 1.1, 1.9, 2.6, 3.2, 6]                 # abscisses ou sont donnees les demi-epaisseurs des bords, comptees depuis le plan des axes [P] flancs deplies sur trois photos nettes
E_BAS = ([.42, .42, .43, .44, .435, .44], [.32, .315, .295, .28, .275, .275])          # compas inferieur : devant, derriere
E_HAUT = ([.30, .30, .29, .285, .28, .28], [.45, .46, .465, .45, .445, .44])          # compas superieur : dessus, dessous
MINCE = [.12, .11, .03, .005, 0, 0]               # amincissement du dessous du compas superieur au milieu, entre les pieds [E]
EP, WC, AME = .095, .015, .105                    # ceinture de bavure du compas inferieur : demi-largeur ; decalage de la ceinture et de l'ame vers l'avant [P] ; demi-epaisseur de l'ame [E]
EPH, WCH = .088, .05                              # la meme sur le compas superieur : decalage vers le dessous [P]
ARCHE = [(-1.21, .50), (-1.206, .70), (-1.185, .84), (-1.155, .95), (-1.10, 1.035), (-1.03, 1.085), (-.95, 1.108), (-.85, 1.13), (-.72, 1.205), (-.50, 1.285), (-.35, 1.330), (-.20, 1.385), (.04, 1.42), (.28, 1.360), (.40, 1.310), (.60, 1.248), (.77, 1.171), (.85, 1.140), (.95, 1.112), (1.03, 1.085), (1.10, 1.035), (1.155, .95), (1.185, .84), (1.206, .70), (1.21, .50)]      # passage entre les pieds du compas inferieur, bord releve sur la photo de face [P]
ARCHE_H = [(-1.185, .50), (-1.184, .72), (-1.176, .85), (-1.15, .94), (-1.09, .995), (-1.0, 1.035), (-.85, 1.09), (-.50, 1.215), (-.20, 1.315), (.04, 1.34), (.28, 1.315), (.60, 1.185), (.88, 1.075), (1.0, 1.035), (1.09, .995), (1.15, .94), (1.176, .85), (1.184, .72), (1.185, .50)]      # le meme sur le compas superieur [P]
OEIL_B, OEIL_H = (-.64, -.12), (.055, .60)                                                                                              # yeux du genou, suivant X [P]


X_TRESSE = .42                                    # la tresse passe le genou sous l'oeil du compas superieur [P] [E]
EPAUL = .74                                       # epaulement du compas superieur devant l'ecrou du genou : distance a l'axe [P]
PASTILLE = (.25, .56, .312)                       # grandes pastilles du compas inferieur : s et w du dessus, rayon [P]


def chant(gauche, L):
    """Bord oblique d'une branche, du pied (s = 1,47) au genou : presque droit, puis il se redresse devant la rondelle [P]. Rend les abscisses s et les x."""
    g = lambda s: gauche + (gauche + 1.885) / 2.95 * (s - 4.42); return [1.47, L - 1.5, L - .86, L - .70, 5.2], [-1.885, g(L - 1.5) - .012, g(L - .86) - .040, g(L - .70) - .022, g(L - .70) - .016]


def _i2r(a, b, r):
    """Intersection arrondie, rayon variable d'un point a l'autre."""
    return np.minimum(-r, np.maximum(a, b)) + np.hypot(np.maximum(r + a, 0), np.maximum(r + b, 0))


def arche(ang, haut=False):
    """Courbe lisse du passage entre les pieds, un sommet tous les ang degres."""
    return [(x, y) for x, y, _ in allege(souple([(x, y, 0.0) for x, y in (ARCHE_H if haut else ARCHE)], .04), ang)]


def forge(L, oeil, col, gauche, ep, em, wc, dc, plaque, pied=(.51, .585, 0, -.12), ra=R_AXE_B, pave_=False, haut=False, xi=X_PIED[0]):
    """Forgeage commun aux deux branches, decrit pour l'inferieure (la superieure est la meme piece retournee d'un demi-tour autour de s) : plaque en A a bords releves en boudin des deux cotes, section en I. Rend le champ du corps et le contour de la ceinture de bavure.
    L : entraxe ; oeil : bouts de l'oeil du genou ; col : bord vertical du col ; gauche : x du bord oblique a s = 4,42 ; ep, em : hauteur des bords du cote w > 0 et du cote w < 0 ; wc, dc : plan et demi-largeur de la ceinture ; plaque : dessus des deux plaques sous l'oeil (w < 0, w > 0) ;
    pied : rayon du bossage du cote w > 0, puis rayon et centre (s, w) du cote oppose ; ra : rayon de l'axe ; xi : |x| de la face interieure des pieds."""
    SG, XG = chant(gauche, L); g = lambda s: float(np.interp(s, SG, XG)); cote = [(g(s), s) for s in SG[3:0:-1]]; D = 3.49                                                      # bord gauche presque droit ; diagonale x + s = 3,49
    E = [(X_PIED[1], -.30), (1.94, 1.55), (col, D - col), (col, 5.2), (g(5.2), 5.2)] + cote + [(-1.885, 1.47), (-X_PIED[1], -.30), (-xi, -.30)] + arche(5, haut) + [(xi, -.30)]
    RE = [0, 1.3, .40, 0, 0, .15, .30, 2.0, .7] + [0] * (len(E) - 9); ext = fd._polygone(adouci(E, RE, 7)); plein = fd._polygone(adouci(E[:10], RE[:9] + [0], 7)); vide = fd._polygone([(-xi, -1.5)] + arche(5, haut) + [(xi, -1.5)])      # plein : contour sans le passage ; vide : le passage
    u0, u1, v = L - .615, L - (EPAUL + .003 if haut else .50), X_TRESSE; bout = [(col, u0), (.12 - v, u0), (.12 - v, L - .69), (-.12 - v, L - .69), (-.12 - v, u1 - .04), (g(u1) + .10, u1 - .04), (g(u1) + .10, u1), (g(u1), u1)] if haut else [(col, L - .52), (col - .045, L - .52), (col - .045, u0), (g(u1) + .14, u0), (g(u1) + .14, u1), (g(u1), u1)]                       # encoche devant la rainure de la tresse
    C = [(1.905, .47), (1.94, 1.55), (col, D - col)] + bout + cote[int(haut):] + [(-1.885, 1.47), (-1.89, .47), (-1.26, .47)] + [q for q in arche(9.5, haut) if q[1] > .70] + [(1.26, .47)]; ceinture = adouci(C, [0, 1.3, .40] + [0] * len(bout) + [.15, .30, 2.0, .7][int(haut):] + [0] * (len(C) - 7 + int(haut) - len(bout)), 9)
    d, d2 = (.42, .325) if haut else (.325, .325); xp = col - (.13 if haut else .16); t = L - .72; fond = [(1.05, 1.300), (.88, 1.375), (.62, 1.460), (.30, 1.580), (0, 1.635), (-.30, 1.590), (-.72, 1.425), (-.91, 1.335), (-1.12, 1.262)]                 # poche : bord releve sur la photo de face, dans le plan des levres ; bouts ronds au-dessus des pieds [P]
    haut_g = [(-.665, L - .985), (-.44, t)]; Q = [(xp, t), (xp, D - d - xp), (1.505, D - d2 - 1.505), (1.505, 1.240)] + fond + [(-1.555, 1.235), (-1.55, 1.75)] + haut_g; poche = devant = fd._polygone(adouci(Q, [.05, .30, .34, .25] + [.30] * 9 + [.42, .14, .10, .08], 8))
    if haut:                                                                                                                           # dessus du compas superieur : la levre file jusqu'au flanc et l'avant du pied descend dans la poche [P]
        Q = [(xp, t), (xp, D - d - xp), (2.10, D - d2 - 2.10), (2.10, .33), (1.08, .33), (1.08, .62), (1.25, .76), (1.25, 1.06), (1.14, 1.175), (1.02, 1.225), (.70, 1.368), (.30, 1.565), (0, 1.625), (-.30, 1.58), (-.756, 1.396), (-1.02, 1.225), (-1.14, 1.175), (-1.25, 1.06), (-1.25, .76), (-1.08, .62), (-1.08, .33), (-2.10, .33), (-2.10, .97), (-1.55, 1.78)] + haut_g; devant = fd._polygone(adouci(Q, [.05, .30, 0, 0, 0, .06, .08, .10, .10] + [.30] * 7 + [.10, .10, .08, .06, 0, 0, 0, .20, .10, .08], 8))
    tan, td = math.tan(math.radians(14.0)), math.tan(math.radians(22.0))                                                               # depouille des flancs, depouille des poches [P]

    def dedans(P):                                                                                                                     # pas de depouille sur la face interieure des pieds : la levre du passage en part droit [P]
        x = np.abs(P[:, 0]); return 1 - np.clip((x - .85) / .20, 0, 1) * np.clip((1.60 - x) / .10, 0, 1) * np.clip((1.35 - P[:, 1]) / .20, 0, 1)

    def flanc(P, fin=.64, e=ext):                                                                                                             # flancs en depouille, en retrait de la ceinture de bavure, qui se fond dans le bossage des pieds ; fin : abscisse ou la depouille est entiere [P]
        q, k = (t * t * (3 - 2 * t) for t in (np.clip((P[:, 1] - .50) / (u - .50), 0, 1) for u in (.64, fin))); k = k * (1 - np.clip((P[:, 1] - L + 1.02) / .28, 0, 1) * np.clip((-.35 - P[:, 0]) / .15, 0, 1)); return (e(P[:, :2]) - .004 + (.026 * q + tan * k * np.maximum(np.abs(P[:, 2] - wc) - dc, 0)) * dedans(P)) / np.hypot(1, tan * k)

    def pente(P):                                                                                                                      # avant des pieds du compas superieur : il descend dans la poche, plus vite du cote du passage, ou il rejoint la levre [P]
        t = lambda v: (lambda k: k * k * (3 - 2 * k))(np.clip(v, 0, 1)); return .90 * (P[:, 2] - .56 + .4417 * np.maximum(P[:, 1] - .42, 0) + .15 * t((1.72 - np.abs(P[:, 0])) / .56) * t((P[:, 1] - .20) / .66))

    def dessous(x, s):                                                                                                                 # hauteur du bord oppose ; sur le compas superieur il s'amincit entre les pieds, ou loge la tresse amortisseur ecrase [E]
        e = np.interp(s, S_E, em); k = np.clip((1.30 - np.abs(x)) / .35, 0, 1); return e - k * k * (3 - 2 * k) * np.interp(s, S_E, MINCE) if haut else e

    def corps(P):
        x, s, w = P.T; eb = dessous(x, s); a = np.abs(w - wc); G = np.stack([x, s], 1); lat = flanc(P); vif = haut & (w > wc); hd = np.interp(s, S_E, ep) - (.038 * np.clip((1.50 - np.abs(x)) / .25, 0, 1) * np.clip((1.20 - s) / .15, 0, 1) if haut else 0); dalle = _i2r(lat, np.maximum(w - hd, -w - eb), np.where(vif, .06, .14 - (0 if haut else .085) * np.clip((1.34 - np.abs(x)) / .12, 0, 1) * np.clip((1.60 - s) / .12, 0, 1) - (0 if haut else .09) * np.clip((s - L + 1.0) / .20, 0, 1) * np.clip((-.45 - x) / .10, 0, 1)))      # bords en boudin, plus vifs sur le dessus du compas superieur et, sur l'inferieur, autour du passage entre les pieds [P]
        h = np.where(w > wc, hd - wc, eb + wc); dp = (np.where(w > wc, devant(G), poche(G)) + td * np.maximum(h - a, 0)) / math.hypot(1, td); return _i2r(dalle, -fd._i2(dp, AME - a, .18), np.where(vif, .05, .09))                                         # la poche existe des deux cotes de l'ame
    f = corps; x0, x1 = xi, X_PIED[1]; xm = sum(X_PIED) / 2; r1, rp, sp, wp = pied; plaques = []
    for c in (1, -1):                                                                                                                  # pieds : bossage rond autour de l'axe, une grande pastille ronde usinee du cote w > 0 [P]
        xa = x0 - .12; dedans_ = lambda P: x0 - np.abs(P[:, 0]); bos = inter(union(cylindre((c * xa, 0, 0), (c * x1, 0, 0), r1, .06), cylindre((c * xa, sp, wp), (c * x1, sp, wp), rp, .06), r=.05), dedans_, r=.06 if haut else .03); dehors = lambda P: flanc(P, .98 if haut else 1.0, plein)      # face interieure usinee [P]
        if haut:
            bos = inter(bos, plan((0, -.692 * .60, -.722 * .60), (0, -.692, -.722)), r=.03); a, b = sorted((c * xa, c * (x1 + .02)))                              # arriere dans le prolongement de l'oreille
            large = lambda P: flanc(P, .98); f = inter(union(f, inter(inter(inter(prisme([(0, 0), (1.62, 0), (1.62, .7), (0, .7)], PYZ, a, b, 0), pente, r=.08), dehors, r=.10), dedans_, r=.06), r=.10), large, r=.012); f = union(f, bos, r=.14); s0, w0, n = .13, .582, 26; q = .265
        else:
            a, b = sorted((c * xa, c * x1)); large = lambda P: flanc(P, 1.0); f = inter(union(f, inter(prisme([(0, 0), (1.0, 0), (1.0, ep[1] - .01), (0, .42)], PYZ, a, b, .05), dehors, r=.06), r=.10), large, r=.012); f = union(f, bos, r=.14); s0, w0, q = PASTILLE; n = 28
            f = (lambda A, B: lambda P: (lambda u, v, k: np.maximum(k, np.minimum(u, v)) - np.hypot(np.maximum(k - u, 0), np.maximum(k - v, 0)))(A(P), B(P), np.interp(P[:, 1], [s0 - .05, s0 + .15], [.02, .11])))(f, cylindre((c * xm, s0, .1), (c * xm, s0, w0 - .012), q - .004, 0))       # conge au-dessus de la pastille, arete nette dessous
        z = w0 - .05; plaques.append((revolution([(z, 0), (z, q), (w0 - .012, q), (w0, q - .012), (w0, 0)], n, "train_blanc", seuil=30).T(repere((c * xm, s0, 0), UZ, UX)), cylindre((c * xm, s0, z), (c * xm, s0, w0), q, .0)))
    f = inter(f, lambda P: -vide(P[:, :2]), r=.012); ox = (oeil[0] + oeil[1]) / 2; f = union(f, cylindre((oeil[0], L, 0), (oeil[1], L, 0), R_OEIL, .03), r=.06)
    a, b = oeil[0] + (.01 if haut else -.005), oeil[1] - .05
    c = enveloppe([(a + .15, L - .42, .15), (b - .15, L - .42, .15), (b - .23, L - .78, .17), (a + .175, L - .785, .165)], 20); f = union(f, prisme([(x - .07 * (x < a + .16), y) for x, y in c] if haut else c, np.eye(4), plaque[0], 0, .04), r=.03); z, z1 = wc + AME - .02, plaque[1]                      # plaque plate sous l'oeil, en relief sur les deux faces, plus etroite et plus ronde du bas [P]
    plaques.append((colonne(c, ([(ep[-1] - .035, .04), (ep[-1] - .010, 0)] if haut else [(z, 0)]) + [(z1 - .034, 0), (z1 - .010, .010), (z1, .034)], ["train_blanc"] * (4 if haut else 3)), prisme(c, np.eye(4), z, z1, .034)))
    if pave_:
        c, z = rect(1.04, .68, .08, -.485, 2.235, 45), wc + AME - .012; plaques.append((colonne(c, [(z, 0), (PAVE, .062)], ["train_blanc"]), prisme(c, np.eye(4), z, PAVE, 0, 1.0)))                                       # pave de la marque de forge, bords en pente douce [P]
    if haut:                                                                                                                           # trace du plan de joint des matrices au bout de l'oeil, un filet ou la salete s'accroche [P]
        q = math.sqrt(R_OEIL * R_OEIL - wc * wc) + .0045; c = [(L + .49, wc - .010), (L + q, wc - .007), (L + q, wc + .007), (L + .49, wc + .010)]; a, b = oeil[0] + .012, oeil[1] - .018; plaques.append((extrusion(c, a, b, fin="plaque_grise").T(PYZ), prisme(c, PYZ, a, b, 0)))
    for a, b, q in ((-3.0, oeil[0] - .085, .49), (oeil[0] - .085, oeil[0], .545), (oeil[1], .04, .515), (.04, 3.0, .60)):              # degagement autour des rondelles, des joints du genou et de l'oeil de l'autre branche
        f = moins(f, cylindre((a, L, 0), (b, L, 0), q, 0), r=.015)
    if haut:                                                                                                                           # face d'appui de l'ecrou, fraisee droite jusqu'a l'epaulement du bras [P]
        f = moins(f, prisme(adouci([(-3, L - EPAUL), (oeil[0], L - EPAUL), (oeil[0], L + 1), (-3, L + 1)], [0, .05, 0, 0], 10), np.eye(4), -2, 2, 0), r=.018)
    f = moins(f, cylindre((-3, 0, 0), (3, 0, 0), ra + .012, 0), cylindre((-3, L, 0), (3, L, 0), .30, 0))
    return f, ceinture, plaques


PAVE = WC + AME + .05                             # dessus du pave qui porte la marque de forge


def ceinture(C, haut=False):
    """Plaque de la ceinture de bavure, qui depasse des flancs de 0,022 : piece et champ. Son trou, plus large que le lamage, se referme au milieu de l'ame : il reste cache."""
    S, c, e = (np.diag([-1.0, 1, -1, 1]), -WCH, EPH) if haut else (np.eye(4), WC, EP); q, x = .30, (-TROU[0] if haut else TROU[0]); p = extrusion(C, c - e, c + e, [cercle(*TROU, q, 12)], "train_blanc")
    k = np.abs(np.hypot(p.v[:, 0] - TROU[0], p.v[:, 1] - TROU[1]) - q) < 1e-6; p.v[k, 2] = c + .1 * (p.v[k, 2] - c); return p.T(S), moins(prisme(C, S, c - e, c + e, 0), cylindre((x, TROU[1], -1), (x, TROU[1], 1), q, 0))


def dresse(f, xi=X_PIED[0]):
    """Faces des pieds usinees planes autour des axes, dehors et dedans."""
    return lambda P: np.maximum(np.maximum(f(P), np.abs(P[:, 0]) - X_FACE - .07 * np.maximum(P[:, 1] - .52, 0)), xi - .004 - np.abs(P[:, 0]) - 1.5 * np.maximum(P[:, 1] - .50, 0))


def champ_bas():
    f, C, q = forge(LB, OEIL_B, -.035, -.93, *E_BAS, WC, EP, (-.345, .50), pave_=True); return dresse(f), [ceinture(C)] + q




def champ_haut():
    m, C, q = forge(LH, (-OEIL_H[1], -OEIL_H[0]), -.01, -.88, *E_HAUT, -WCH, EPH, (-.475, .445), (.552, .64, -.045, -.07), R_AXE, haut=True, xi=XI_H); S = np.diag([-1.0, 1, -1, 1]); f = lambda P: m(P * [-1.0, 1.0, -1.0])                 # demi-tour autour de s : grandes pastilles dessus
    o = inter(prisme(enveloppe([(0, 0, .595), (.53, .42, .195), (.44, .83, .30)], 40), PYZ, 1.47, X_PIED[1], .035), plan((0, 0, 0), (0, 0, -1)))              # oreille percee, dans le prolongement du pied gauche seulement [P]
    f = union(f, o, r=.26); f = moins(f, cylindre((-3, 0, 0), (3, 0, 0), R_AXE + .012, 0))

    def rainure(P):                                                                                                                    # gorge derriere l'oeil : la tresse y tourne autour du boulon quand le genou se ferme [E]
        x, s, w = P.T; u = LH - s; return np.maximum(np.maximum(np.abs(x - X_TRESSE) - .085, np.abs(np.hypot(u, w) - .584) - .050), -(w * .809 + u * .588))
    return dresse(moins(f, rainure, r=.012), XI_H), [ceinture(C, True)] + [(a.T(S), place(b, S)) for a, b in q]


COINS = ((OEIL_B[0] - .030, OEIL_B[0] - .006, -.245, -.495), (OEIL_B[1] + .012, OEIL_B[1] + .002, .40, -.480))      # coins ouverts : x de la pointe, x du bord cote oeil, pente du bord cote fourche, s - LB du fond [P]


def usinages_genou():
    """Outils poses apres la reduction au bout du compas inferieur : bout de fourche dresse a plat, nervure abaissee en pente douce devant la tete du boulon, deux coins ouverts, etroits et profonds, entre l'oeil et la fourche, que le mastic comble [P]. Rend [(Piece, champ)]."""
    a = OEIL_B[0]; w0, h, sb, xb, sc, g, x0 = .35, .45, LB - .715, a - .069, LB + .30, -1.5, a - .186; n = norme((sc - sb, xb - x0, 0)); ub, ud = math.radians(35), math.radians(42)      # fond plat, pentes du bas et du cote de l'oeil
    k = n[0] * xb + n[1] * sb + h / math.tan(ud); s1 = sb - h / math.tan(ub); bas, haut = [(g, sb), (xb, sb), (x0, sc), (g, sc)], [(g, s1), ((k - n[1] * s1) / n[0], s1), ((k - n[1] * sc) / n[0], sc), (g, sc)]
    F = [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]; T = [(Piece().ajoute(np.array([(x, y, w0) for x, y in bas] + [(x, y, w0 + h) for x, y in haut]), F, [[(0.0, 0.0)] * 4] * 6, "train_blanc"),
        inter(plan((0, 0, w0), (0, 0, -1)), plan((0, sb, w0), (0, -math.sin(ub), -math.cos(ub))), plan((xb, sb, w0), (n[0] * math.sin(ud), n[1] * math.sin(ud), -math.cos(ud))), r=.05))]
    L = [([(-1.3, LB - .36), (a - .006, LB - .36), (a - .006, LB + .3), (-1.3, LB + .3)], .30, .95)] + [([(x, LB + f), (e, LB + f), (e, LB + .7), (x + (.7 - f) * k, LB + .7)], .12, .95) for x, e, k, f in COINS]
    return T + [(extrusion(c, u, v, fin="train_blanc"), prisme(c, np.eye(4), u, v, 0)) for c, u, v in L]


R_TROU = .105; R_LAMAGE = .254                      # trou, et lamage peu profond qui l'entoure devant le compas inferieur : anneau clair en bas, sombre en haut sur la photo de face [P], profondeur estimee [E]


def percages(haut):
    """Trous perces apres la reduction : celui de l'ame, ou passe le collier de la tresse, et celui de l'oreille du compas superieur [P]."""
    c, o = cercle(-TROU[0] if haut else TROU[0], TROU[1], R_TROU, 16), cercle(.43, .82, .115, 18); T = [(extrusion(c, -.45, .45, fin="train_blanc"), prisme(c, np.eye(4), -.45, .45, 0))]
    if not haut:
        z = WC + AME; T.append(foret([(z - .016, 0), (z - .016, R_LAMAGE - .022), (z + .032, R_LAMAGE + .044), (z + .032, 0)], repere((*TROU, 0), UZ, UX), 22))
    return T + [(extrusion(o, 1.2, 2.2, fin="train_blanc").T(PYZ), prisme(o, PYZ, 1.2, 2.2, 0))] if haut else T


def compas(haut):
    f, q = champ_haut() if haut else champ_bas(); L, w = (LH, -1) if haut else (LB, 1); k = w * .33 / 1.33; soin = [((-w * .80, L - .66, w * .20), .34)] + ([((1.68, .43, .85), .36), ((X_TRESSE, LH - .45, .15), .22), ((1.16, .95, -.25), .20), ((-1.16, .95, -.25), .20), ((1.86, 1.0, -.28), .15), ((-1.86, 1.0, -.28), .15)] if haut else [((1.40, 1.46, .36), .28), ((-1.42, 1.46, .36), .28), ((-.67, LB - .45, .30), .20), ((-.09, LB - .45, .30), .16)])
    return coulee([(f, (-1.97, -.78, -.80), (1.97, L + .58, 1.22 if haut else .60), 2820 if haut else 2860)], "BAS_COMPAS_HAUT" if haut else "BAS_COMPAS_BAS", M=K.T2H @ (MH if haut else MB), plaques=q, soin=soin, outils=percages(haut) + ([] if haut else usinages_genou()), trous=[((w * TROU[0], TROU[1], 0), (0, 0, 1), R_TROU), ((1.5, .43, .82), (1, 0, 0), .115) if haut else ((*TROU, 0), (0, 0, 1), R_LAMAGE - .008)], epure=False, biais=[[1, k, 0], [0, 1 / 1.33, 0], [0, 0, 1]], plat=False)


# ================================================================== 6. boulons des compas
def axe_pivot(y, z, ra, x0, x1, xi, xe, rj, off, rc, pas, bord, clair=()):
    """Axe creux d'un pivot : bouts a deux diametres, seule la tranche du bout reste claire, le lamage et le trou sont brun-noir (71, 62, 45 a 45, 35, 26) [P] N330KT [V] film de 2025 ; mastic au ras de la face ; entre les pieds (faces a xe) et la piece centrale (demi-largeur xi), rondelle d'acier entre deux cordons noirs (rayon rj, decales de off).
    ra : rayon de l'axe ; rc : rayon du mastic ; pas : profondeur du premier diametre ; bord : (retrait, rayon) de l'arete du mastic au bout de l'axe. Releve sur la photo de cote la plus nette.
    clair : [(angle au-dessus de l'horizontale avant, demi-ouverture)] : le mastic laisse voir la rondelle par endroits seulement [P]."""
    m, a, n = "mastic_noir", "acier_nu", "joint_brun"; ri = ra - .065; t = .212
    p = revx([(x0 + .5, 0), (x0 + .5, t), (x0 + pas, t), (x0 + pas, ri - .008), (x0, ri), (x0, ra - .025), (x0 + .025, ra), (x1 - .025, ra), (x1, ra - .025), (x1, ri), (x1 - pas, ri - .008), (x1 - pas, t), (x1 - .5, t), (x1 - .5, 0)], y, z, 32, a, fins=["interieur_noir"] + [n] * 3 + [a] * 5 + [n] * 3 + ["interieur_noir"])      # trous et lamages brun sombre, fond noir : aucun graisseur ne s'y voit [P] N330KT [V]
    b0, b1 = xi + .008, xe - .008; d = b1 - b0
    P = [(b0, ra + .01), (b0, rj), (b0 + .34 * d, rj - .026), (b0 + .66 * d, rj - .026), (b1, rj - .004), (b1, ra + .01)]
    for c in (1, -1):
        j = revx([(c * u, q) for u, q in P][::c], y, z, 28, m, ferme=True, fins=[m, m, a, m, m, m]); e = j.v - [0, y, z]; R = np.hypot(e[:, 1], e[:, 2]); g = np.degrees(np.arctan2(e[:, 1], e[:, 2])); u = np.abs(e[:, 0]); o = .055 + .05 * _onde(j.v, 5.0, 2 * c + z)
        for t, l in clair: o = np.maximum(o, l * np.clip(1.2 - np.abs((g - t + 180) % 360 - 180) / 20, 0, 1))
        k = np.abs(R - rj + .026) < 1e-6; q = np.sign(u - b0 - d / 2); j.v[k, 0] = (c * (b0 + d * np.clip(.5 + .16 * c * np.sin(np.radians(3 * g + 40)) + q * o, .10 + .05 * q, .90 + .05 * q)))[k]; h = R > ra + .04; w = 1 + np.where(h, .014 * _onde(j.v, 9.0, c + y), 0)
        j.v = np.stack([j.v[:, 0], y + e[:, 1] * w + h * off[0], z + e[:, 2] * w + h * off[1]], 1); p = p + j
        u1 = max(X_FACE + .008, (x1 if c > 0 else -x0) + bord[0]); p = p + revx([(c * u, q) for u, q in ((X_FACE - .018, rc), (X_FACE + .006, rc - .003), (u1, bord[1]), (u1, bord[1] - .02))][::c], y, z, 32, m, ferme=True)
    return p


def boulon_haut(): return axe_pivot(YH, ZH, R_AXE, -X_FACE - .012, 2.01, X_PATTE, XI_H, .67, (0, 0), .50, .10, (-.03, R_AXE + .004), [(33, .40), (150, .3), (-100, .25)])


def boulon_bas(): return axe_pivot(YB, ZB, R_AXE_B, -X_FACE - .012, 1.945, X_NEZ, X_PIED[0], .60, (.078, -.045), .425, .04, (.004, R_AXE_B - .012), [(0, .13), (130, .3), (-110, .25)])


def ecrou6(plat, h, fin, n=6):
    """Six pans plein, ferme, arete haute cassee."""
    R = plat / math.sqrt(3); return colonne([polaire(R, 60 * i) for i in range(n)], [(0, 0), (h - .04, 0), (h, .04)], [fin] * 2)


def joint_genou(xo, qo, xr, qr, g, haut=0.0):
    """Cordon de mastic entre le bout d'un oeil du genou (xo, rayon qo) et une rondelle (xr, rayon qr), aux bords irreguliers ; haut : debord sur la rondelle, au sommet [P]."""
    c = 1 if xr > xo else -1; j = revx([(xo, .43), (xo, qo), (xr, qr)][::c], YG, ZG, 24, "mastic_noir", ferme=True); o = np.abs(j.v[:, 0] - xo) < 1e-6; e = j.v - [0, YG, ZG]; R = np.hypot(e[:, 1], e[:, 2]); h = R > .45
    d = np.where(o, -.010 * c * _onde(j.v, 6.0, g), .010 * c * _onde(j.v, 6.0, g + 3) + c * haut * np.clip((e[:, 1] / R - .78) / .12, 0, 1)); w = 1 + h * .006 * _onde(j.v, 9.0, g + 1); j.v = np.stack([j.v[:, 0] + h * d, YG + e[:, 1] * w, ZG + e[:, 2] * w], 1); return j


def boulon_genou():
    """Boulon commun : tete ronde a droite, bague entre les deux yeux, rondelle et ecrou a gauche, dont le bout est noye dans le mastic ; cordons de mastic aux bouts des yeux [P]."""
    p = revx([(-.875, 0), (-.875, .40), (-.85, .43), (-.755, .43), (-.755, .475), (-.70, .475), (-.70, .28), (.665, .28), (.665, .455), (.748, .455), (.753, .43), (.757, .415), (.845, .415), (.856, .342), (.90, .335), (1.00, .24), (1.00, 0)], YG, ZG, 26, "acier_nu", seuil=20)
    p = p + revx([(-.088, .285), (-.088, .475), (.022, .475), (.022, .285)], YG, ZG, 26, "acier_nu", ferme=True)
    return p + joint_genou(-.617, .540, -.722, .490, .2) + joint_genou(-.140, .540, -.076, .490, 1.1) + joint_genou(.070, .540, .010, .490, 1.9) + joint_genou(.592, .540, .674, .472, 2.6, .05)


# ================================================================== 7. demi-fourche
XB = K.FOURCHE["bras_x"] + .19; RB = K.FOURCHE["bras_d"] / 2 + .015; X0M, X1M = K.MOYEU["entretoise_x"][1] + .01, K.FOURCHE["bout_x"]; R_MOYEU = 1.025      # moyeu long de 2,68 : ses deux bouts affleurent le rebord de jante et la fourche [P]
BOULON_AR = (0.0, 8.92)                           # boulon a l'arriere de la tete [P] [V]
FENETRE = [(-.533, 8.750), (.553, 8.750), (.553, 9.290), (-.533, 9.290)], [.115, .215, .235, .100], 2.900      # poche avant de la tete : coins, rayons, fond ; contour releve a la camera de face [P], profondeur [E]


def ligne_bras(n=16):
    """Ligne moyenne du bras, du centre de la tete au moyeu, et ses rayons."""
    A = np.array([(0, 8.86, 0), (1.15, 8.86, 0), (1.50, 8.875, 0), (1.90, 8.90, 0), (2.44, 8.80, 0), (3.06, 8.48, .0), (3.46, 8.09, .01), (3.70, 7.69, .02), (3.86, 7.23, .03), (XB - .02, 6.75, .045), (XB, 6.2, .07), (XB, 5.0, .14), (XB, 3.4, .21), (XB, 1.7, .27), (XB, .75, ZE)]); r = [1.0, 1.0, 1.0, 1.0, .985, .955, .945, .94, .94, .935, .935, RB, RB, RB, RB]
    P = souple(A, .22); L0, L = longueur(A), longueur(P); return P, np.interp(L / L[-1], L0 / L0[-1], r)


GORGE = .13                                       # profondeur de la gorge sombre entre l'arrondi du barillet et le croissant : nette sur q49cpv [P], sa profondeur est estimee a l'ombre [E]


def champ_fourche():
    """Corps moule de la demi-fourche ; percages et poches rondes sont retires ensuite, exacts."""
    tete = inter(cylindre((0, Y0F, 0), (0, Y1F + 1, 0), R_TETE, .06), cylindre((0, Y0F - 1, 0), (0, Y1F, 0), R_TETE + .001, .27)); a = np.radians(np.arange(100, -1, -14)); y0, yg = 8.258, 8.258 + GORGE                        # dessous du nez : gorge en retrait derriere l'arrondi du barillet [P]
    nez = adouci([(Y1F - .02, .4), (Y1F - .04, .95), (9.64, 2.42), (9.36, 2.95)] + [(YB - (YB - y0) * math.cos(t), ZB + .63 * math.sin(t)) for t in a] + [(y0 + .005, 2.41), (yg, 2.25), (yg, .4)], [0, .3, .32, .35] + [0] * len(a) + [.04, .06, 0], 12)
    bec = prisme(enveloppe([(0, 0, R_TETE - .01), (1.43, 0, .24)], 44), AXEY, Y0F, Y0F + .40, .06)                                       # la face du dessous finit en pointe sous le bras [P]
    t2, cn = union(tete, bec, r=.03), prisme(nez, PYZ, -3, 3, 0); nz = lambda P: _i2r(np.abs(P[:, 0]) - X_NEZ, cn(P), np.interp(P[:, 1], [9.15, 9.6], [.04, .15]))              # aretes nettes en bas, tres adoucies sur le dessus [P]

    def f(Q):                                                                                                                          # le nez : petit conge sur ses flancs, raccord vif sous le croissant [P]
        a, b = t2(Q), nz(Q); q = .045 * np.clip((Q[:, 1] - 8.30) / .12, 0, 1) + .12 * np.clip((Q[:, 1] - 9.2) / .5, 0, 1); return np.maximum(q, np.minimum(a, b)) - np.hypot(np.maximum(q - a, 0), np.maximum(q - b, 0))
    P, r = ligne_bras(); g, bras = f, boudin(P, r)

    def f(Q):                                                                                                                          # raccord du bras : vallee nette devant, large conge derriere et dessus [P]
        a, b = g(Q), bras(Q); q = np.interp(.82 * -Q[:, 2] + .57 * (Q[:, 1] - 8.9), [-.35, .45], [.12, .40]); u = np.maximum(q, np.minimum(a, b)) - np.hypot(np.maximum(q - a, 0), np.maximum(q - b, 0)); return np.maximum(u, Q[:, 1] - Y1F)        # rase au plan du dessus
    evase = capsule((XB, 3.6, .20), (XB + .08, .85, ZE), RB - .02, .97)                                                                   # le bras s'elargit vers l'exterieur au-dessus du moyeu
    evase = inter(evase, plan((0, 0, ZE + .925), (0, 0, 1)), r=.0); f = union(f, evase, r=.0)
    f = union(f, cylindre((X0M, YE, ZE), (X1M + .3, YE, ZE), R_MOYEU, .03), r=.52)
    f = union(f, pave(repere((3.01, YE - .03, ZE + .84), UZ, UX), 1.22, .65, .42, .03), r=.015)                                          # meplat en relief, deux lignes de texte
    f = moins(f, plan((X1M, YE - .90, 0), (-.09, .996, 0)), r=.10)                                                                       # meplat sous le bout du moyeu : 0,90 in sous l'axe [V] film a 1088 s, camera calee
    f = moins(f, plan((X1M, 0, 0), (-1, 0, 0)), r=.035)                                                                                 # face usinee du bout
    f = moins(f, inter(plan((X0M, 0, 0), (1, 0, 0)), plan((0, 1.36, 0), (0, 1, 0))), r=.025)
    return f


def croissant():
    """Portee plate en croissant sous le nez de la tete, entre la paroi et l'arrondi du barillet : son rebord en arc, chanfreine, borde la gorge [P] q49cpv : piece et champ."""
    c = [(1.095 * math.cos(t), 1.28 + 1.095 * math.sin(t)) for t in np.radians(np.linspace(-14, 194, 27))]; M = np.array([[1.0, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]]); return colonne(c, [(-8.36 - GORGE, 0), (-8.250, 0), (-8.235, .015)], ["train_blanc"] * 2).T(M), prisme(c, M, -8.36 - GORGE, -8.235, 0)


def fourche():
    g = champ_fourche(); c, rc, zf = FENETRE; c = adouci(c, rc, 15); ra = K.MOYEU["axe_r"] + .015; AXEX = repere((0, YE, ZE), UX, UY); fond = prisme(rentre(c, .01), np.eye(4), zf - .02, zf + .015, 0)
    x, y = BOULON_AR; e = [(.285 * math.cos(t) - x, y + .285 * math.sin(t)) for t in np.radians(np.arange(-105, 91, 15))]; e = adouci(e + [(-x - .20, y + .272), (-x - .41, y + .03), (-x - .17, y - .245)], [0] * len(e) + [.09, .13, .09], 15)
    outils = [poche(e, repere(O, (0, 0, -1.0), (-1.0, 0, 0)), 1.24, g, .018, haut=.45, pli=(-x - .10, .71)),                             # logement de l'ecrou arriere : rond, ouvert en pente du cote du bras [P]
              poche(c, np.eye(4), zf, g, .02, .045),                                                                                    # fenetre du boulon de tete
              foret([(Y0F - .3, 0), (Y0F - .3, 1.00), (Y0F + .30, 1.00), (Y0F + .30, 0)], AXEY, 32),                                     # dessous ouvert, bord noye sous l'anneau noir
              foret([(Y1F - .55, 0), (Y1F - .55, RT + .02), (Y1F - .17, RT + .02), (Y1F - .17, 1.03), (Y1F - .13, 1.03), (Y1F, 1.285), (Y1F + .30, 1.875), (Y1F + .30, 0)], AXEY, 32),                                            # cuvette conique autour du tube, ou se loge le joint racleur en butee [P]
              foret([(X0M - .3, 0), (X0M - .3, ra + .32), (X0M + .02, ra), (X1M - .02, ra), (X1M + .3, ra + .32), (X1M + .3, 0)], AXEX, 26),          # alesage de l'essieu
              poche([(4.47 + .425 * math.cos(t), YE + .04 + .425 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 26, endpoint=False)], np.eye(4), ZE + .965, g, .015, .02)]      # lamage du boulon d'essieu
    return coulee([(g, (-1.613, YE - R_MOYEU - .037, -1.587), (X1M + .02, Y1F + .05, 3.18), 3900)], "BAS_FOURCHE", pas=.05, plaques=[croissant()], outils=outils, force=.012, zones=[(fond, "soute_blanc")], angle=72)


def boulon_tete():
    """Boulon traversant de la tete : ecrou et rondelle dans le creux arriere."""
    x, y = BOULON_AR; M = repere((x, y, -1.24), (0, 0, -1.0), UX)
    fil = cable([(x + .17, y + .05, -1.40), (x + .30, y + .02, -1.47), (x + .38, y - .03, -1.38)], .016, 5, "inox", .1)
    return tige(-.02, .05, .27, 20, "acier_nu").T(M) + ecrou6(.40, .17, "acier_phosphate").T(M @ tra(0, 0, .045) @ rot("Z", 12)) + tige(.2, .345, .10, 10, "acier_nu").T(M) + fil


# ================================================================== 8. essieu
def essieu():
    """Essieu tubulaire fixe, ouvert de part en part. Cote fourche, son bout tourne a 1,00 de diametre reste a .14 en retrait de l'oeil ; autour, un jeu sombre de .13 tapisse d'une bague mince [P] N330KT [V]."""
    r = K.MOYEU["axe_r"]; a, b = K.MOYEU["axe_x"]; n = "acier_phosphate"
    p = revx([(a + .10, .47), (a + .10, r - .03), (a + .13, r), (b - .44, r), (b - .42, .505), (b - .17, .505), (b - .14, .480), (b - .14, .430), (b - .32, .430), (b - .34, .47)], YE, ZE, 36, "acier_nu", ferme=True, fins=["acier_nu"] * 3 + ["gris_boitier"] * 2 + ["acier_nu"] * 2 + ["soute_gris"] * 2 + ["soute_gris"])      # alesage peint en gris : il s'eclaire du cote du ciel, la levre reste en metal [V]
    return p + revx([(b - .43, .606), (b - .43, .634), (b - .035, .634), (b - .050, .606)], YE, ZE, 36, "acier_chaud", ferme=True)


def entretoise():
    """Entretoise doree : collerette contre le moyeu de la fourche, fut contre le roulement [P] piece demontee, raccourcie a la place laissee par la roue."""
    e = X0M - .015; ri = K.MOYEU["axe_r"] + .012
    return revx([(1.895, ri), (1.895, .70), (1.955, .71), (1.99, .76), (e - .15, .955), (e - .135, .985), (e - .02, .985), (e, .965), (e, ri)], YE, ZE, 20, "acier_phosphate", ferme=True)


def ecrou_essieu():
    """Ecrou d'aluminium en coupelle, deux crans, vis de blocage dans l'un d'eux [P] piece demontee ; memes cercles sur N961PG vu de droite."""
    a = K.MOYEU["axe_x"][0]; ri = K.MOYEU["axe_r"] + .012; t0 = .6
    o = objet(revx([(-1.925, ri), (-1.925, .85), (-2.06, .85), (-2.075, .82), (-2.09, 1.075), (-2.105, 1.09), (a + .02, 1.09), (a, 1.07), (a, .97), (a + .21, .96), (a + .21, .70), (a + .17, .69), (a + .17, ri)], YE, ZE, 36, "alu_brut", ferme=True).T(K.T2H), "BAS_ECROU_ESSIEU")
    R = [K.T2H @ repere((0, YE, ZE), (0, math.sin(t), math.cos(t)), UX) for t in (t0, t0 + math.pi)]
    T = [objet(boite((a - .1, a + .19), (-.15, .15), (.80, 1.2), "alu_brut").T(m), "c%d" % i) for i, m in enumerate(R)]; booleen(o, T); jette(*T)
    v = objet((tige(.80, 1.045, .075, 10, "visserie") + ecrou6(.20, .05, "visserie").T(tra(0, 0, 1.035))).T(R[0] @ tra(a + .10, 0, 0)), "v"); booleen(o, [v], "UNION"); jette(v); nettoie(o); deplie(o, 20.0); return o


def boulon_essieu():
    """Boulon qui retient l'essieu, a l'avant du moyeu, noye sous un dome de mastic sombre."""
    M = repere((4.47, YE + .04, ZE + .90), UZ, UX); f = inter(cylindre((0, 0, 0), (0, 0, .42), .41, .02), boule((0, 0, -.60), 1.01), r=.06)
    return coulee([(bosse(f, .010, 6.0, 1.0), (-.50, -.50, -.05), (.50, .50, .48), 380)], "BAS_BOULON_ESSIEU", "mastic_gris", K.T2H @ M, .035, nettes=False)


def tige_essieu():
    """Le meme boulon traverse l'alesage de l'essieu : tige cadmiee, couleur laiton, vue dans la moitie haute du trou, a 0,5 in du bord ; son ecrou, a l'arriere du moyeu, est noye sous un dome de mastic noir [V] film a 1088 s, camera calee."""
    M = repere((4.47, YE + .04, ZE), UZ, UX); d = [(0, .345), (.055, .350), (.11, .325), (.19, .27), (.245, .18), (.27, 0)]
    return tige(-.90, .90, .145, 16, "cadmium_clair").T(M) + revolution([(-.04, 0)] + [(-.04, .345)] + d, 18, "mastic_noir", seuil=80).T(repere((4.47, YE + .04, ZE - .955), (0, 0, -1.0), UX))


# ================================================================== mastic noir
def mastic_collier():
    """Mastic noir du groupe tournant : dome plisse sur le boulon de l'index, cordons des deux fentes."""
    e = lambda P: (np.linalg.norm((P - [0.01, 13.935, 3.09]) / [.365, .295, .33], axis=1) - 1) * .30
    dome = bosse(bosse(inter(e, plan((0, 0, 2.98), (0, 0, -1)), r=.02), .020, 7.5, .7), .011, 17.0, 1.7); L = [dome]
    for c in (1, -1): L.append(bosse(pave(repere((c * .395, 13.65, 2.985), UZ, UX), .235, 1.16, .13, .03), .012, 11.0, 1.1 + c))
    return coulee([(union(*L, r=.03), (-.62, 12.8, 2.8), (.62, 14.6, 3.5), 900)], "BAS_MASTIC_COLLIER", "mastic_noir", pas=.03, nettes=False)


def mastic_genou():
    """Cone de mastic noir bossele sur le bout de l'ecrou du genou."""
    y, z = YG, ZG; d = .55; droit = tourne([(.880, 0), (.880, .352), (.905, .357), (.962, .345), (1.048, .312), (1.139, .300), (1.215, .266), (1.27, .222), (1.33, .182), (1.37, .155), (1.41, .10), (1.433, 0)], repere((0, y, z), UX, UY), .0)
    cone = lambda P: droit(P - np.stack([0 * P[:, 0], np.interp(P[:, 0], [.88, .97, 1.15, 1.36], [.010, .022, 0, -.045]), 0 * P[:, 0]], 1))                                     # il releve la base et pique du nez [P]
    bossele = lambda P: cone(P) - (.016 * _onde(P, 6.5, 3.1) + .007 * _onde(P, 13.0, 2.2)) * np.clip((P[:, 0] - .885) / .10, 0, 1)      # la base reste ronde et nette
    return coulee([(bossele, (.78, y - d, z - d), (1.50, y + d, z + d), 480)], "BAS_MASTIC_GENOU", "mastic_noir", pas=.025, nettes=False)


def dechire(f):
    """Bords irreguliers d'un anneau de mastic pose a la main autour de la jambe : le bord exterieur ondule de .02, le bord interieur mord de 0 a .05 sur le fond clair [P] ia07gt, q49cpv."""
    def g(P):
        r = np.maximum(np.hypot(P[:, 0], P[:, 2]), 1e-6); t = np.arctan2(P[:, 0], P[:, 2]); n = lambda p: np.clip(.50 * np.sin(3 * t + p) + .46 * np.sin(7 * t + 2.3 * p + .6) + .34 * np.sin(12 * t + 4.1 * p), -1, 1)
        s = np.clip((r - .70) / .20, 0, 1); k = 1 - (s * (-.004 + .022 * n(1.9)) - (1 - s) * (.020 + .026 * n(.7))) / r; return f(np.stack([P[:, 0] * k, P[:, 1], P[:, 2] * k], 1))
    return g


def mastic_tete():
    """Mastic noir du groupe coulissant : boulon noye dans la fenetre de la tete, anneau du dessous autour du fond clair, coulure du nez, cordon du dessus autour du tube."""
    e = inter(lambda P: (np.linalg.norm((P - [.012, 9.015, 3.06]) / [.338, .315, .33], axis=1) - 1) * .29, plan((0, 8.722, 0), (0, -1.0, .0)), plan((0, 0, 2.89), (0, 0, -1.0)), r=.05)               # arase au bas de la fenetre [P]
    dome = bosse(union(e, cylindre((.012, 9.0, 2.885), (.012, 9.0, 3.05), .24, .0), r=.04), .014, 7.0, .5); dome = bosse(dome, .005, 16.0, 2.9); cos = bosse(union(boule((.15, 9.44, 2.985), .135), boule((-.05, 9.45, 2.98), .105), r=.03), .022, 14.0, .9)
    an = bosse(bosse(dechire(tourne([(Y0F - .016, .84), (Y0F - .024, .74), (Y0F - .012, .65), (Y0F + .008, .585), (Y0F + .035, .553), (Y0F + .095, .545), (Y0F + .095, 1.045), (Y0F - .010, 1.052), (Y0F - .024, 1.02), (Y0F - .028, .95)], AXEY, .0)), .011, 6.5, 1.2), .006, 13.0, .5)
    goutte = bosse(boudin([(1.072, 8.553, 2.994), (1.080, 8.394, 2.860), (1.077, 8.264, 2.687)], [.035, .037, .052]), .010, 14.0, .2); fil = boudin([(-1.077, 8.564, 2.994), (-1.080, 8.429, 2.896), (-1.076, 8.322, 2.782)], [.037, .036, .032])
    cordon = bosse(tourne([(Y1F - .19, RT + .006), (Y1F - .19, 1.045), (Y1F - .135, 1.035), (Y1F - .115, .985), (Y1F - .115, RT + .006)], AXEY, .0), .004, 6.0, .4)
    return coulee([(union(dome, cos, r=.02), (-.45, 8.55, 2.8), (.5, 9.6, 3.5), 620), (an, (-1.18, Y0F - .07, -1.18), (1.18, Y0F + .15, 1.18), 800), (goutte, (1.0, 8.15, 2.55), (1.2, 8.65, 3.1), 88), (fil, (-1.2, 8.2, 2.6), (-1.0, 8.65, 3.1), 60), (cordon, (-1.1, Y1F - .28, -1.1), (1.1, Y1F - .05, 1.1), 180)], "BAS_MASTIC_TETE", "mastic_noir", pas=.03, nettes=False)


# ================================================================== 9. tresse de masse
def tresse(points, l=.12, e=.045, tol=.0065, n=6, k=None):
    """Tresse plate etamee : section aplatie le long d'une courbe lisse, grand axe suivant X au depart ; les points qui n'apportent rien sont retires. k : grossissement a chaque point donne. Milieu clair, lisieres sombres [P]."""
    P = souple(points, .10); garde = [0, len(P) - 1]; pile = [(0, len(P) - 1)]
    while pile:
        a, b = pile.pop()
        if b - a < 2: continue
        t = norme(P[b] - P[a]); q = P[a + 1:b] - P[a]; d = np.linalg.norm(q - np.outer(q @ t, t), axis=1); i = int(d.argmax())
        if d[i] > tol: garde.append(a + 1 + i); pile += [(a, a + 1 + i), (a + 1 + i, b)]
    garde = sorted(garde); a, b = longueur(np.array(points, float)), longueur(P); p = balaye(P[garde], 1.0 if k is None else np.interp(b[garde] / b[-1], a / a[-1], k), n, TRESSE, aplat=(l / 2, e / 2, UX))
    p.m = [m if len(f) == 4 and i % n in (1, 4) else LISIERE for i, (f, m) in enumerate(zip(p.f, p.m))]; return p


def ame(p, c, a0, a1, f=.8, n=6):
    """Prolongement d'une tresse a l'interieur de sa voisine p : les anneaux de p compris entre deux angles autour du pivot c = (Y, Z), resserres de f. Les deux glissent l'une dans l'autre quand le pivot tourne."""
    V = p.v.reshape(-1, n, 3); q = V.mean(1); g = np.degrees(np.arctan2(q[:, 1] - c[0], q[:, 2] - c[1])); k = np.nonzero((g > a0) & (g < a1) & (np.hypot(q[:, 1] - c[0], q[:, 2] - c[1]) < 1.13))[0]; V = q[k][:, None] + (V[k] - q[k][:, None]) * f; m = len(k)
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple((m - 1) * n + j for j in range(n))]
    return Piece().ajoute(V.reshape(-1, 3), F, [[(.02 * i, .02 * (i // 2)) for i in range(len(x))] for x in F], [TRESSE if len(x) == 4 and i % n in (1, 4) else LISIERE for i, x in enumerate(F)])


def arc_t(c, q, a0, a1, x, n):
    """Arc autour d'un pivot c = (Y, Z) de la jambe ; angles au-dessus de l'horizontale, vers l'avant."""
    return [(x, c[0] + q * math.sin(a), c[1] + q * math.cos(a)) for a in np.radians(np.linspace(a0, a1, n))]


def cosse(p, u, n, l=.42, d=.10, fin=COSSE, lf=.165, hf=.185, creux=((-.035, 0, .030, .105), (.035, 0, .030, .105))):
    """Cosse sertie : anneau autour du boulon p, fut serti suivant u, large de lf et haut de hf, posee sur un plan de normale n ; creux : empreintes sombres du fut (x, y, largeur, hauteur) [P]."""
    M = repere(p, n, u); c = l * .55 + .12; q = extrusion(enveloppe([(0, 0, .15), (l * .55, 0, .07)], 16), 0, .035, [cercle(0, 0, d, 12)], fin)
    s = colonne(rect(hf, lf, .025, c, 0, 45), [(-.012, .01), (.0, 0), (.078, 0), (.098, .024)], [fin] * 3)
    return (q + s + somme([boite((c + y - h / 2, c + y + h / 2), (x - w / 2, x + w / 2), (.09, .1005), LISIERE) for x, y, w, h in creux])).T(M)


def arc_n(c, q, a0, a1, x, n):
    """Comme arc_t, avec la normale de chaque point."""
    return [((x, c[0] + q * math.sin(a), c[1] + q * math.cos(a)), (0, math.sin(a), math.cos(a))) for a in np.radians(np.linspace(a0, a1, n))]


def torons(A, l, e=.045, pas=.12):
    """Tresse vue de pres, a la sortie d'une cosse : trois torons clairs separes par des creux sombres [P]. A : [(point, normale)] ; l : largeurs."""
    S = [(.5, 0), (.43, .5), (.21, .5), (.14, .05), (.075, .5), (-.09, .5), (-.155, .05), (-.225, .5), (-.43, .5), (-.5, 0), (-.41, -.5), (.41, -.5)]; c, o = TRESSE, LISIERE
    return ruban([a for a, _ in A], [n for _, n in A], l, e, [o, c, o, o, c, o, o, c, o, o, c, o], pas, S)


# La tresse est faite de quatre morceaux rigides, un par groupe. Autour de chaque pivot et du genou, deux morceaux voisins suivent le meme arc, centre sur l'axe, celui de la piece fixe se resserre et se loge dans l'autre : elle reste continue sur toute la course.
def tresse_collier():
    """Depart de la tresse : cosse sous l'ecrou noye de l'index, puis arc devant la patte, centre sur le pivot superieur."""
    return revolution([(0, 0), (0, .16), (.09, .16), (.11, .14), (.11, 0)], 14, "acier_phosphate").T(repere((0, 13.64, 3.02), UZ, UX)) + cosse((0, 13.80, 3.12), (0, -1.0, 0), UZ) + torons([((.0, 13.50, 3.163), UZ), ((.0, 13.355, 3.166), UZ)] + arc_n((YH, ZH), 1.085, -14, -20, .04, 2), [.115, .125, .15, .15], [.045, .045, .045, .034]) + ame(tresse_haut(), (YH, ZH), -66, -17)


def ph(x, s, w): return tuple((MH @ np.array([x, s, w, 1.0]))[:3])
def pb(x, s, w): return tuple((MB @ np.array([x, s, w, 1.0]))[:3])


def _oeil(L, x, f, q=.55, bas=False):
    """Point de la tresse autour du genou, a l'angle f (degres) mesure depuis la branche, du cote de l'autre branche."""
    a = math.radians(f); return pb(x, L - q * math.cos(a), -q * math.sin(a)) if bas else ph(x, L - q * math.cos(a), q * math.sin(a))


def tresse_haut():
    """Tresse sous le compas superieur : arc du pivot, ventre, collier translucide du bras gauche, puis retour en biais derriere le genou."""
    a = [ph(.04, 1.085 * math.cos(t), 1.085 * math.sin(t)) for t in np.radians(np.linspace(0, 44, 6))]
    return tresse(a + [ph(.06, .78, .87), ph(.08, .88, .96), ph(.09, 1.05, 1.0), ph(.14, 1.35, .98), ph(.24, 1.70, .84), ph(.40, 2.05, .66), ph(.62, 2.42, .43), ph(.80, 2.75, .31), ph(.92, 3.03, .265), ph(.86, 3.30, .24), ph(.72, 3.56, .22), ph(.56, 3.83, .26), ph(.44, 4.04, .38), ph(.36, 4.24, .51), ph(X_TRESSE, 4.50, .522), ph(X_TRESSE, 4.76, .522)] + [_oeil(LH, X_TRESSE, f, .565) for f in (60, 67)], e=.036, k=[1.5] * 6 + [1.4, 1.35, 1.3, 1.2, 1.1] + [1.0] * 13)


def tresse_bas(boucle=False):
    """Suite de la tresse : du genou elle descend en biais derriere le compas inferieur jusqu'au collier du bord droit, puis forme une boucle gainee de noir et revient devant la tete de fourche, en arc autour du pivot inferieur."""
    x = X_TRESSE; a = np.radians([56, 40, 24, 8, -8, -22, -34]); A = [((x, LB - .5535 * math.cos(t), -.5535 * math.sin(t)), (0, -math.cos(t), -math.sin(t))) for t in a]                       # arc autour du genou
    A += [((x, LB - u, w), n) for x, u, w, n in ((.32, .585, .285, (0, -.924, .377)), (.207, .705, .25, (0, -.998, .003)), (.085, .845, .195, (0, -.913, -.404)), (-.010, .970, .137, (0, -.695, -.716)),
        (-.018, 1.07, .050, (-.75, -.45, -.48)), (-.030, 1.20, -.07, (-1, -.1, -.1)), (-.045, 1.32, -.16, (-1, 0, 0)), (-.062, 1.42, -.215, (-1, 0, 0)), (-.112, 1.55, -.258, (-.7, 0, .7)), (-.22, 1.64, -.303, (0, 0, 1)), (-.30, 1.68, -.30, (0, 0, 1)), (-.38, 1.70, -.262, (0, 0, 1)))]      # vue par la tranche au bas de l'oeil, de face au bord du col [P], puis glissee le long du col, passe derriere lui
    R = MB[:3, :3]
    G = [pb(*q) for q in ((-.33, 3.77, -.285), (-.46, 3.60, -.218), (-.66, 3.36, -.203), (-.86, 3.16, -.228), (-1.04, 3.03, -.315), (-1.22, 2.93, -.372), (-1.385, 2.80, -.375), (-1.46, 2.64, -.372), (-1.43, 2.46, -.385), (-1.30, 2.27, -.46), (-1.12, 2.08, -.62), (-.93, 1.90, -.84), (-.76, 1.72, -1.04), (-.62, 1.55, -1.19), (-.49, 1.40, -1.27))]
    F = [pb(*q) for q in ((-.55, 1.47, -1.235), (-.41, 1.31, -1.285), (-.30, 1.15, -1.25), (-.21, .97, -1.18), (-.13, .80, -1.11), (-.055, .685, -1.01), (-.005, .635, -.895))] + [pb(.03, 1.018 * math.cos(t), -1.018 * math.sin(t)) for t in np.radians(np.linspace(50.3, 22.3, 5))]
    l = [.11] * 7 + [.105, .12, .135, .14, .13] + [.11] * 7; c, o = TRESSE, LISIERE; q = ruban([pb(*q) for q, _ in A], [R @ np.array(n, float) for _, n in A], l, .032, [o, c, o, o, c, o], .10, [(.5, 0), (.27, .5), (-.27, .5), (-.5, 0), (-.27, -.5), (.27, -.5)], 11)
    F = tresse(F, e=.036, k=[1.0] * 5 + [1.06, 1.14] + [1.22] * 5)
    return F if boucle else q + F + balaye(allege(souple(G, .10), 9, .5), .092, 8, "caoutchouc_noir")


def tresse_tete():
    """Arrivee de la tresse : seconde cosse, sur l'ecrou noye dans la fenetre de la tete, et arc centre sur le pivot inferieur."""
    F = tresse_bas(True); V = F.v.reshape(-1, 6, 3); q, p = V[-1].mean(0), V[-2].mean(0); d = norme(p - q); n = np.cross(d, norme(V[-1][0] - V[-1][3])); n = n if n[2] > 0 else -n; y = np.array([0, .1, 1.0])      # bout de la boucle : point, direction et normale du ruban
    A = [((.03, 9.36, 3.105), y), ((.03, 9.47, 3.110), y), ((.03, 9.575, 3.116), norme(2 * norme(y) + n)), (q - .012 * d, n), (q + .05 * d, n)]
    return cosse((.03, 9.06, 3.09), (0, 1.0, -.10), (0, .10, 1.0), lf=.19, hf=.24, creux=((0, .055, .115, .07),)) + torons(A, [.12, .12, .122, .124, .10], [.045, .045, .042, .036, .022], .06) + ame(F, (YB, ZB), 47, 89)


# ================================================================== 10. petites pieces : colliers translucides, graisseurs, freinage
def graisseur(p, d, fin="cadmium_jaune"):
    """Graisseur droit."""
    return revolution([(0, 0), (0, .115), (.05, .115), (.05, .075), (.12, .075), (.14, .055), (.17, .06), (.20, .045), (.215, 0)], 8, fin, seuil=25).T(repere(p, d))


def ruban(P, N, l, e, fins, pas=.17, S=None, ang=None):
    """Ruban souple : points de sa ligne moyenne et normales de la surface qui le porte ; largeur l et epaisseur e, fixes ou donnees a chaque point ; S : section (u, v) pour une largeur et une epaisseur de 1 ; fins : une finition, ou une par cote ;
    ang : retire les points ou il tourne de moins de ang degres."""
    S = S or [(.5, -.10), (.40, .5), (-.40, .5), (-.5, -.10), (-.42, -.5), (.42, -.5)]; P, N = np.array(P, float), np.array(N, float); Q = souple(P, pas); Q = Q if ang is None else allege(Q, ang, .32)
    a, b = longueur(P), longueur(Q); t = lambda y: np.interp(b / b[-1], a / a[-1], np.broadcast_to(np.asarray(y, float), len(P))); N = np.stack([t(N[:, i]) for i in range(3)], 1); l, e = t(l), t(e)
    T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N -= (N * T).sum(1)[:, None] * T; N /= np.linalg.norm(N, axis=1)[:, None]; U = np.cross(N, T); V = [q + u * l[i] * U[i] + v * e[i] * N[i] for i, q in enumerate(Q) for u, v in S]; m, n = len(S), len(Q)
    s = [(u * l.mean(), v * e.mean()) for u, v in S]; arc = np.r_[0, np.cumsum([math.dist(s[i], s[(i + 1) % m]) for i in range(m)])]; fins = [fins] * m if isinstance(fins, str) else fins; F, UV, M = [], [], []
    for k in range(n - 1):
        for i in range(m):
            j = (i + 1) % m; F.append((k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i)); UV.append([(arc[i], b[k]), (arc[i + 1], b[k]), (arc[i + 1], b[k + 1]), (arc[i], b[k + 1])]); M.append(fins[i])
    for k, sens in ((0, -1), (n - 1, 1)):
        F.append(tuple(k * m + i for i in range(m))[::sens]); UV.append([(20 + 5 * k + s[i % m][0], s[i % m][1]) for i in F[-1]]); M.append(fins[0])
    return Piece().ajoute([tuple(v) for v in V], F, UV, M)


def pose(champ, L, e):
    """Trajet d'une bande serree autour d'un forgeage : [(point, normale)] ; normale None : point ramene sur la surface, une demi-epaisseur au-dessus."""
    A = []
    for q, n in L:
        q = np.array(q, float)
        if n is None: P = fd._projette(champ, q[None], 14, .05); n = fd.gradient(champ, P, .03)[0]; q = P[0] + n * (e / 2 + .003)
        A.append((q, norme(n)))
    return A


def bord(s, haut=False):
    """|x| du bord exterieur du bras oblique, a l'abscisse s."""
    return -float(np.interp(s, *chant(-.88 if haut else -.93, LH if haut else LB)))


def colliers_haut():
    """Collier translucide du compas superieur : il sort du trou de l'ame, passe sur le bras gauche et serre la tresse contre l'ame ; grosse tete ronde a l'exterieur [P]."""
    c, C = champ_haut(); c = union(c, C[0][1]); x = bord(3.22, True); xs, ys = -TROU[0], TROU[1]
    A = pose(c, [((xs, ys, .05), (-1, 0, 0)), ((xs + .035, ys + .012, -.10), (-.6, .3, -.8)), ((.78, 3.02, -.255), (-.35, .5, -.8)), ((.97, 3.10, -.335), (-.1, .5, -.85)), ((1.12, 3.155, -.335), (.15, .4, -.9)), ((1.26, 3.21, -.24), None),
        ((bord(3.25, True) + .038, 3.25, .05), (.947, .3225, 0)), ((1.24, 3.27, .41), None), ((1.09, 3.24, .47), None), ((.90, 3.16, .472), (0, 0, 1)), ((.72, 3.045, .37), (-.45, 0, .9)), ((xs + .035, ys + .012, .20), (-.8, 0, .6)), ((xs, ys, .08), (-1, 0, 0))], .05)
    tete = revolution([(0, 0), (0, .10), (.05, .15), (.12, .155), (.18, .11), (.21, 0)], 12, "nylon_beige", seuil=60).T(repere((x + .01, 3.23, -.13), (.93, .33, -.10), UZ)); return (ruban([a for a, _ in A], [n for _, n in A], .094, .05, "nylon_beige", .05, None, 10) + tete).T(MH)      # bande : 22 px sur 6prd11, contre 36 pour .15 [P]


def colliers_bas():
    """Collier translucide du compas inferieur : du trou de l'ame, la bande traverse la poche, monte sur le bord droit, longe son chant en tournant, puis passe derriere et serre la tresse gainee [P]."""
    c, C = champ_bas(); c = union(c, C[0][1]); g = lambda s: -bord(s); xs, ys = TROU
    A = pose(c, [((xs, ys, -.01), (1, 0, 0)), ((xs - .03, ys + .01, .13), (.7, 0, .7)), ((-.78, 3.02, .27), (.4, -.1, .9)), ((-1.0, 3.125, .42), None), ((-1.13, 3.20, .43), None), ((g(3.275) + .055, 3.275, .38), None), ((g(3.40) - .034, 3.40, .03), (-.951, .308, 0)),
        ((g(3.49) + .05, 3.49, -.25), None), ((g(3.50) + .16, 3.50, -.312), (0, 0, -1)), ((-.93, 3.48, -.342), (0, 0, -1)), ((-.79, 3.42, -.352), (0, 0, -1)), ((-.675, 3.305, -.342), (0, 0, -1)), ((-.60, 3.155, -.29), (0, 0, -1)), ((-.565, 3.02, -.18), (0, -.45, -.9)), ((xs, ys + .005, -.05), (0, -1, -.1))], .05)
    return (ruban([a for a, _ in A], [n for _, n in A], .118, .05, "nylon_beige", .05, None, 10) + bloc(rect(.24, .20, .03), 0, .12, .02, "nylon_beige").T(repere((-.735, 3.35, -.395), (0, 0, -1.0), (.74, -.67, 0)))).T(MB)


def coins_genou():
    """Mastic qui comble les deux coins ouverts du compas inferieur, de part et d'autre de l'oeil : bourrelets lisses au doigt, qui couvrent l'arrondi de la plaque et rejoignent le cordon [P].
    Sections successives (s - LB, x et w au bord cote fourche ; s - LB, x et w au bord cote oeil ; bombe), de la pointe vers le cordon ; le dessous est noye dans le metal."""
    T = []
    for A in ([(-.505, -.670, .385, -.485, -.646, .385, .002), (-.470, -.685, .398, -.375, -.622, .506, .016), (-.420, -.698, .398, -.320, -.613, .518, .020), (-.350, -.711, .395, -.270, -.607, .512, .020), (-.250, -.705, .420, -.210, -.612, .480, .010)],
              [(-.485, -.106, .390, -.485, -.120, .390, .001), (-.430, -.093, .418, -.425, -.128, .430, .006), (-.385, -.078, .420, -.380, -.139, .442, .012), (-.325, -.050, .405, -.315, -.160, .452, .018), (-.260, -.070, .390, -.245, -.152, .470, .008)]):
        V = []
        for sf, xf, wf, so, xo, wo, b in A:
            V += [(xf, LB + sf, math.sqrt(max(.25 - sf * sf, .0225)))] + [(xf + (xo - xf) * t, LB + sf + (so - sf) * t, wf + (wo - wf) * t + 4 * b * t * (1 - t)) for t in (0, .25, .5, .75, 1)] + [(xo, LB + so, math.sqrt(max(.25 - so * so, .0225)))]
        m, n = 7, len(A); F = [(k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i) for k in range(n - 1) for i in range(m)] + [tuple(range(m))[::-1], tuple((n - 1) * m + i for i in range(m))]; V = np.array(V); S = V.reshape(n, m, 3)[n // 2]; c = np.r_[0, np.cumsum(np.linalg.norm(np.roll(S, -1, 0) - S, axis=1))]; UV = [[(float(c[i + a]), float(V[(k + b) * m + (i + a) % m, 1])) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))] for k in range(n - 1) for i in range(m)] + [[(float(V[i, 0]) + o, float(V[i, 2])) for i in f] for o, f in ((5.0, F[-2]), (8.0, F[-1]))]; q = Piece().ajoute(V, F, UV, "mastic_noir"); v, t = _triangles(q)
        T.append(q if (np.cross(v[t[:, 0]], v[t[:, 1]]) * v[t[:, 2]]).sum() > 0 else Piece().ajoute(V, [f[::-1] for f in F], [u[::-1] for u in UV], "mastic_noir"))
    return (T[0] + T[1]).T(MB)


_A = [((0, 0), (.022, 0), (.034, .037), (.078, .037), (.090, 0), (.112, 0), (.068, .13), (.044, .13)), ((.041, .057), (.071, .057), (.056, .105))]
_R = [((0, 0), (.022, 0), (.022, .052), (.045, .052), (.078, 0), (.104, 0), (.068, .056), (.090, .070), (.096, .092), (.088, .117), (.066, .13), (0, .13)), ((.022, .072), (.060, .072), (.073, .083), (.073, .100), (.060, .111), (.022, .111))]
_7 = [((.018, 0), (.042, 0), (.086, .112), (.086, .13), (0, .13), (0, .110), (.060, .110))]


def marque_forge():
    """« AR77 » en relief sur le pave du compas inferieur, lu la tete en bas de l'avion [P]."""
    p = Piece()
    for u, G in ((0, _A), (.125, _R), (.245, _7), (.350, _7)):
        p = p + extrusion([(x + u - .218, y - .065) for x, y in G[0]], -.02, .013, [[(x + u - .218, y - .065) for x, y in h] for h in G[1:]], "train_blanc")
    return p.T(MB @ repere((-.475, 2.31, PAVE), UZ, (-1.0, 0, 0)))


# ================================================================== liste des pieces
def pieces():
    T, H, B, C = "TOURNANT", "COMPAS_HAUT", "COMPAS_BAS", "COULISSANT"
    L = [
        ("BAS_TUBE_TOURNANT", T, tube_tournant(), "Tube tournant : il transmet le braquage du collier à la bague de tête, dans le corps", "[C] [E]", (0, -9, 0), dict(densite=.6, niv=2)),
        ("BAS_COLLIER", T, collier(), "Collier tournant et sa patte, où s'articule le compas supérieur", "[P] [C]", (0, -7.5, 0), dict(densite=1.2)),
        ("BAS_INDEX", T, index(), "Index de braquage : sa face avant rouge montre la butée à ne pas dépasser au tractage", "[P] [V]", (0, -5.5, 4), dict(densite=1.3)),
        ("BAS_JOINT_NOIR", T, joint_noir(), "Joint racleur : il essuie le tube chromé", "[P]", (0, -9.5, 0), {}),
        ("BAS_MASTIC_COLLIER", T, mastic_collier(), "Mastic d'étanchéité du boulon de l'index et de ses fentes", "[P]", (0, -5.5, 7), {}),
        ("BAS_PISTON", C, piston(), "Tige chromée de l'amortisseur, et son fond visible sous la tête de fourche", "[P] [C]", (0, -12, 0), dict(densite=.8)),
        ("BAS_COMPAS_HAUT", H, compas(True), "Compas supérieur, forgé : il empêche la fourche de tourner dans le corps", "[P] [V] [E]", (0, -4, 11), dict(densite=1.2)),
        ("BAS_COMPAS_BAS", B, compas(False), "Compas inférieur, forgé, articulé sur la tête de fourche", "[P]", (0, -13, 11), dict(densite=1.2)),
        ("BAS_BOULON_HAUT", T, boulon_haut(), "Axe creux du compas supérieur et ses joints", "[P] [C]", (6, -7.5, 0), {}),
        ("BAS_BOULON_GENOU", H, boulon_genou(), "Boulon du genou, commun aux deux compas, et ses joints de mastic", "[P]", (-5, -8, 13), {}),
        ("BAS_BOULON_BAS", C, boulon_bas(), "Axe creux du compas inférieur et ses joints", "[P]", (6, -15, 0), {}),
        ("BAS_MASTIC_GENOU", H, mastic_genou(), "Mastic d'étanchéité de l'écrou du genou", "[P]", (4, -8, 13), {}),
        ("BAS_FOURCHE", C, fourche(), "Demi-fourche : un seul bras, à gauche de la roue", "[P]", (0, -15, 0), dict(densite=1.1)),
        ("BAS_BOULON_TETE", C, boulon_tete(), "Boulon qui fixe la tige chromée dans la tête de fourche", "[P] [V]", (0, -15, -5), {}),
        ("BAS_MASTIC_TETE", C, mastic_tete(), "Mastic d'étanchéité de la tête de fourche", "[P]", (0, -15, 5), {}),
        ("BAS_ESSIEU", C, essieu(), "Essieu fixe : la roue tourne autour, sur ses deux roulements", "[P] [C]", (-9, -15, 0), {}),
        ("BAS_ENTRETOISE", C, entretoise(), "Entretoise, entre la fourche et le roulement gauche", "[P] [E]", (-3, -15, 0), {}),
        ("BAS_ECROU_ESSIEU", C, ecrou_essieu(), "Écrou d'essieu à crans et sa vis de blocage", "[P]", (-13, -15, 0), {}),
        ("BAS_BOULON_ESSIEU", C, boulon_essieu(), "Boulon qui retient l'essieu dans la fourche", "[P] [V]", (0, -15, 4), dict(densite=1.3)),
        ("BAS_TIGE_ESSIEU", C, tige_essieu(), "Tige du boulon qui traverse l'essieu, et son écrou sous mastic à l'arrière", "[V]", (0, -15, -4), dict(densite=1.3)),
        ("BAS_TRESSE_COLLIER", T, tresse_collier(), "Tresse de masse : cosse sur l'index", "[P]", (0, -5.5, 9), dict(niv=1)),
        ("BAS_TRESSE_HAUT", H, tresse_haut(), "Tresse de masse, portée par le compas supérieur", "[P] [E]", (0, -7, 11), dict(niv=1)),
        ("BAS_TRESSE_BAS", B, tresse_bas(), "Tresse de masse, portée par le compas inférieur", "[P] [V] [E]", (0, -11, 9), dict(niv=1)),
        ("BAS_TRESSE_TETE", C, tresse_tete(), "Tresse de masse : cosse sur la tête de fourche", "[P]", (0, -14, 7), dict(niv=1)),
        ("BAS_FREINAGE_HAUT", H, colliers_haut(), "Collier translucide du compas supérieur, qui tient la tresse", "[P] [E]", (0, -4, 13), dict(niv=1)),
        ("BAS_FREINAGE_BAS", B, colliers_bas() + marque_forge() + coins_genou(), "Collier translucide, marque de forge et mastic du compas inférieur", "[P] [E]", (0, -13, 13), dict(niv=1)),
    ]
    return [dict(dict(p=p.T(K.T2H) if isinstance(p, Piece) else p, nom=n, os_=g, libelle=l, ref=r, eclate=e), **k) for n, g, p, l, r, e, k in L]


# ================================================================== etiquettes
DECORS = [
    dict(nom="bas_pression", sur="BAS_COLLIER", o=K.t(-R_COLLIER, PRESSION["y"], PRESSION["z"]), n=K.dt(-1, 0, 0), x=K.dt(0, 0, 1), l=PRESSION["l"], h=PRESSION["h"], forme="rect", libelle="Étiquette de pression du pneu", ref="[P] [C]"),
    dict(nom="bas_gonflage", sur="BAS_COLLIER", o=K.t(R_COLLIER * GONFLAGE["n"][0], GONFLAGE["y"], R_COLLIER * GONFLAGE["n"][1]), n=K.dt(GONFLAGE["n"][0], 0, GONFLAGE["n"][1]), x=K.dt(GONFLAGE["x"][0], 0, GONFLAGE["x"][1]), l=GONFLAGE["l"], h=GONFLAGE["h"], forme="rect",
         libelle="Tableau de gonflage du pneu : pressions sur roues et sur vérins", ref="[V] place et disposition, film d'un 960 de 2025 ; texte du manuel du TBM 980, même étiquette ; 98 psi (6,7 bar) et 94 psi (6,5 bar) sont aussi au manuel du 960 ; chiffres illisibles sur le film [E]"),
    dict(nom="bas_reference", sur="BAS_FOURCHE", o=K.t(XB + .20, 4.50, ZE + .85), n=K.dt(.22, 0, 1), x=K.dt(0, -1, 0), l=1.04, h=.17, pose=.004, forme="rect", rug=.33, libelle="Référence de la demi-fourche, écrite au feutre", ref="[P]"),
]

# -*- coding: utf-8 -*-
"""Module corps du train avant : fonderie principale, axe chrome, tourillons, butees, joint de jupe, bras a galet, graisseurs, plaques.
Tout est decrit dans le repere T de la jambe (X gauche de l'avion, Y le long de la jambe vers le haut, Z vers l'avant), en pouces.
Formes relevees sur la fonderie demontee d'un TBM 700 photographiee sous six angles (cameras calees), puis recalees sur les photos du TBM 960."""
import math
import numpy as np
from geo import *
from formes import *
import fonte as fd
from fonte import boule, capsule, cylindre, pave, prisme, tourne, plan, boudin, union, moins, inter, gonfle, place, coule
import cotes_train as K
import atlas as AT
import bpy, bmesh

UX, UY, UZ = (1.0, 0, 0), (0, 1.0, 0), (0, 0, 1.0); O = (0.0, 0, 0)
AXEY = repere(O, UY, UX)                          # revolution autour de la jambe : z local = Y
PYZ = repere(O, UX, UY)                           # contour (Y, Z) extrude suivant X
PXZ = repere(O, UY, UZ)                           # contour (Z, X) extrude suivant Y
Y0, Z0 = K.PIVOT_T[1], K.PIVOT_T[2]               # axe des tourillons
YB, ZB = 27.30, 1.75; DY, DZ = Y0 - YB, Z0 - ZB    # les bras et l'ame sont decrits autour de (YB, ZB), l'axe du premier releve, puis portes d'un bloc a leur place
YA, ZA = K.Y_AXE_AVANT, K.Z_AXE_AVANT             # axe chrome


def _aretes(f, V, F, pas, tours=3):
    """Ramene les sommets voisins d'une arete vive sur cette arete : point le plus proche des plans tangents des faces voisines (la grille seule la crenelle)."""
    n = len(V)
    for _ in range(tours):
        C = fd._projette(f, V[F].mean(1), 2, pas); N = fd.gradient(f, C, .003); d = (N * C).sum(1); A = np.zeros((n, 3, 3)); b = np.zeros((n, 3)); k = np.bincount(F.ravel(), minlength=n).astype(float)
        for i in range(3):
            for p in range(3):
                b[:, p] += np.bincount(F[:, i], N[:, p] * d, n)
                for q in range(3): A[:, p, q] += np.bincount(F[:, i], N[:, p] * N[:, q], n)
        l = .02 * np.maximum(k, 1); A[:, [0, 1, 2], [0, 1, 2]] += l[:, None]; W = np.linalg.solve(A, (b + l[:, None] * V)[..., None])[..., 0]; D = W - V; m = np.linalg.norm(D, axis=1, keepdims=True); V = V + D * np.minimum(1, .7 * pas / np.maximum(m, 1e-9))
    return V


def _ferme(V, F):
    """fonte.maille retire les facettes nulles, ce qui fend la coque : soude les deux levres de chaque fente, puis rebouche ce qui reste."""
    def bord(F):
        E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); m = len(V); return E[~np.isin(E[:, 0] * m + E[:, 1], E[:, 1] * m + E[:, 0])]
    L = bord(F)
    if len(L):
        B = np.unique(L); d = np.linalg.norm(V[B][:, None] - V[B][None], axis=2); k = np.arange(len(V)); k[B] = B[(d < 1e-3).argmax(1)]; F = k[k][F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]
    suite = {int(q): int(p) for p, q in bord(F)}; R = []
    while suite:
        a, p = suite.popitem(); B = [a]
        while p is not None and p != a: B.append(p); p = suite.pop(p, None)
        R += [(B[0], B[n], B[n + 1]) for n in range(1, len(B) - 1)]
    F = np.vstack([F, np.array(R, F.dtype)]) if R else F; u, F = np.unique(F, return_inverse=True); return V[u], F.reshape(-1, 3)


def _reduit(f, V, F, n):
    """Reduction par fusion d'aretes, puis sommets ramenes sur le champ."""
    if not n or n >= len(F): return V, F
    me = bpy.data.meshes.new("reduit"); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new("reduit", me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("d", "DECIMATE"); m.ratio = n / len(F); m.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    bm = bmesh.new(); bm.from_mesh(m2); bpy.data.meshes.remove(m2); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update()
    V, F = np.array([v.co for v in bm.verts], float), np.array([[v.index for v in q.verts] for q in bm.faces], np.int64); bm.free(); return fd._projette(f, V, 2, .02), F


def _repare(f, V, F, tours=16):
    """La reduction laisse des aiguilles en travers des aretes : bascule une arete, fond un sommet dans son voisin ou le recentre tant que les faces suivent mieux le champ ensuite."""
    def cout(T):
        G = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n = np.linalg.norm(G, axis=1); L = np.linalg.norm(np.roll(T, -1, 1) - T, axis=2).max(1); C = T.mean(1); e = np.abs(fd._par_paquets(f, C))
        return L * (np.maximum(.93 - (G * fd.gradient(f, C, .003)).sum(1) / np.maximum(n, 1e-12), 0) + 8 * np.maximum(e - .012, 0) + .6 * np.maximum(1 - n / np.maximum(L, 1e-9) / .008, 0))
    F = [tuple(int(v) for v in t) for t in F]; c = list(cout(V[np.array(F)])); n0 = len(F)
    for _ in range(tours):
        bord = {(t[k], t[(k + 1) % 3]): i for i, t in enumerate(F) if t for k in range(3)}; tour = {}
        for i, t in enumerate(F):
            for v in t or (): tour.setdefault(v, []).append(i)
        voisins = lambda u: {v for i in tour[u] for v in F[i]} - {u}; L = {}; X = []; nv = len(V)
        for i in range(len(F)):
            if F[i] is None or c[i] < .012: continue
            for u in F[i]:
                if (u, -2) not in L: L[u, -2] = (tuple(tour[u]), tuple(tuple(nv + len(X) if q == u else q for q in F[m]) for m in tour[u]), (u, *voisins(u))); X.append(V[list(voisins(u))].mean(0))
            for k in range(3):
                a, b, o = F[i][k], F[i][(k + 1) % 3], F[i][(k + 2) % 3]; j = bord.get((b, a))
                if j is None: continue
                d = next(v for v in F[j] if v != a and v != b)
                if (o, d) not in bord and (d, o) not in bord: L[min(a, b), max(a, b), -1] = ((i, j), ((o, a, d), (d, b, o)), (a, b, o, d))
                if np.linalg.norm(V[a] - V[b]) < .20 and voisins(a) & voisins(b) == {o, d}:
                    for u, v in ((a, b), (b, a)): L[u, v, 0] = (tuple(tour[u]), tuple(tuple(v if q == u else q for q in F[m]) for m in tour[u] if v not in F[m]), (u, v, o, d))
                    if (min(a, b), max(a, b), 1) not in L: t = tuple(dict.fromkeys(tour[a] + tour[b])); L[min(a, b), max(a, b), 1] = (t, tuple(tuple(nv + len(X) if q in (a, b) else q for q in F[m]) for m in t if not (a in F[m] and b in F[m])), (a, b, o, d)); X.append((V[a] + V[b]) / 2)
        if not L: break
        V = np.vstack([V, fd._projette(f, np.array(X), 3, .03)]); L = list(L.values()); T = [t for q in L for t in q[1]]; e = cout(V[np.array(T)]); p = np.cumsum([0] + [len(q[1]) for q in L]); gain = np.array([sum(c[i] for i in q[0]) - e[p[k]:p[k + 1]].sum() for k, q in enumerate(L)]); pris = set(); fait = 0
        for k in np.argsort(-gain):
            if gain[k] < .002: break
            vieux, neuf, som = L[k]; autour = {i for v in som for i in tour[v]} | set(vieux)
            if autour & pris: continue
            pris |= autour; fait += 1; vieux = list(vieux)
            for m, i in enumerate(vieux): F[i], c[i] = (neuf[m], e[p[k] + m]) if m < len(neuf) else (None, 0)
        if not fait: break
    F = np.array([t for t in F if t], np.int64); print("   fonte reparee : %d faces ramenees a %d, ecart restant %.2f" % (n0, len(F), sum(c)), flush=True); u, F = np.unique(F, return_inverse=True); return V[u], F.reshape(-1, 3)


def _arrondit(V, F, ronds):
    """La reduction laisse les bords des trous et des lamages a neuf ou dix cotes : recoupe leurs cordes trop longues sur le vrai cercle. ronds = [(a, b, rayon, cotes voulus)]."""
    V = [np.array(v, float) for v in V]; F = [tuple(int(v) for v in t) for t in F]; n0 = len(F); rate = 0
    for a, b, r, N in ronds:
        a, b = np.array(a, float), np.array(b, float); lg = np.linalg.norm(b - a); u = (b - a) / lg; P = np.array(V); h = (P - a) @ u; q = P - a - h[:, None] * u; d = np.linalg.norm(q, axis=1); sur = {int(i) for i in np.nonzero((abs(d - r) < .014) & (h > -.05) & (h < lg + .05))[0]}
        for i in sur: V[i] = P[i] + q[i] * (r / d[i] - 1)
        def norm(t): return np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]])
        def paroi(t): n = norm(t); return all(v in sur for v in t) and abs(n @ u) < .5 * np.linalg.norm(n)
        bord = {(t[k], t[(k + 1) % 3]): i for i, t in enumerate(F) for k in range(3)}; mur = {i for i, t in enumerate(F) if sur.issuperset(t) and paroi(t)}
        for i, j in [e for e in bord if bord[e] in mur and bord.get((e[1], e[0]), -1) not in mur and (e[1], e[0]) in bord]:
            p, s = V[i] - a, V[j] - a; hp, hs = p @ u, s @ u; p, s = p - hp * u, s - hs * u; w = math.atan2(np.cross(p, s) @ u, p @ s); k = math.ceil(abs(w) * N / (2 * math.pi) - .3)
            if k < 2: continue
            m, o = bord[i, j], bord[j, i]; c, e = (next(v for v in F[x] if v not in (i, j)) for x in (m, o)); X = [a + (hp + (hs - hp) * y / k) * u + p * math.cos(w * y / k) + np.cross(u, p) * math.sin(w * y / k) for y in range(1, k)]
            n = norm(F[o]); n = n / np.linalg.norm(n); S = [V[i], *X, V[j]]
            if min((np.cross(S[y] - S[y + 1], V[e] - S[y + 1]) @ n) / np.linalg.norm(S[y] - S[y + 1]) for y in range(k)) < .004: rate += 1; continue
            I = [i, *range(len(V), len(V) + k - 1), j]; V += X; sur |= set(I); F[m], F[o] = (I[0], I[1], c), (I[1], I[0], e)
            for y in range(1, k): mur.add(len(F)); F += [(I[y], I[y + 1], c), (I[y + 1], I[y], e)]
            for x in (m, o, *range(len(F) - 2 * k + 2, len(F))):
                for z in range(3): bord[F[x][z], F[x][(z + 1) % 3]] = x
    print("   bords ronds : %d faces de plus, %d cordes gardees" % (len(F) - n0, rate), flush=True); return np.array(V), np.array(F, np.int64)


def _bords(f, V, F, y, r, tol=.007):
    """Bords courbes d'une face usinee d'altitude y, a plus de r de l'axe : coupe chaque corde dont le milieu s'ecarte du vrai contour de plus que tol."""
    V = [np.array(v, float) for v in V]; F = [tuple(int(v) for v in t) for t in F]; n0 = len(F)
    for _ in range(3):
        haut = lambda t: all(abs(V[v][1] - y) < .004 for v in t); bord = {(t[k], t[(k + 1) % 3]): i for i, t in enumerate(F) for k in range(3)}; E = [e for e, i in bord.items() if haut(F[i]) and (e[1], e[0]) in bord and not haut(F[bord[e[1], e[0]]]) and min(math.hypot(V[v][0], V[v][2]) for v in e) > r]
        if not E: break
        M = np.array([(V[i] + V[j]) / 2 for i, j in E]); Q = M.copy(); Q[:, 1] = y - .02
        for _ in range(4): d = f(Q); g = fd.gradient(f, Q, .003); g[:, 1] = 0; q = (g * g).sum(1); Q -= g * (d / np.maximum(q, .3))[:, None]
        e = np.linalg.norm((Q - M)[:, [0, 2]], axis=1); lg = np.array([np.linalg.norm(V[i] - V[j]) for i, j in E]); Q[:, 1] = y; pris = set(); fait = 0
        for k in np.nonzero((e > tol) & (e < .25 * lg) & (lg > .08))[0]:
            i, j = E[k]; m, o = bord[i, j], bord[j, i]
            if m in pris or o in pris: continue
            a, b = (next(v for v in F[x] if v not in (i, j)) for x in (m, o)); n = len(V)
            if min(np.cross(Q[k] - V[i], V[a] - V[i])[1], np.cross(V[j] - Q[k], V[a] - V[j])[1]) < 1e-4: continue
            V.append(Q[k]); F[m], F[o] = (i, n, a), (n, i, b); F += [(n, j, a), (j, n, b)]; pris |= {m, o}; fait += 1
        if not fait: break
    print("   bords courbes : %d faces de plus" % (len(F) - n0), flush=True); return np.array(V), np.array(F, np.int64)


def _plats(f, V, F, n, tours=2):
    """Coupe les longues aretes la ou la surface cesse d'etre plane : une face plane s'arrete a la ligne ou son conge commence, au lieu de deborder dedans par un long triangle dont l'ombre dessine une fausse arete. n = faces a ajouter au plus."""
    V = [np.array(v, float) for v in V]; F = [tuple(int(v) for v in t) for t in F]; n0 = len(F)
    def normale(P): return fd.gradient(f, fd._projette(f, P, 1, .03), .003)
    for tour in range(tours):
        bord = {(t[k], t[(k + 1) % 3]): i for i, t in enumerate(F) for k in range(3)}; P = np.array(V); E = np.array([e for e in bord if (e[1], e[0]) in bord]); A, B = P[E[:, 0]], P[E[:, 1]]; lg = np.linalg.norm(B - A, axis=1); m = lg > .22; E, A, B, lg = E[m], A[m], B[m], lg[m]
        T = np.arange(1, 9) / 9; G = normale((A[:, None] + (B - A)[:, None] * T[:, None]).reshape(-1, 3)).reshape(-1, 8, 3); c = (G * G[:, :1]).sum(2); plat = np.cumprod(c > math.cos(math.radians(.8)), axis=1).sum(1); fin = np.degrees(np.arccos(np.clip(c[:, -1], -1, 1)))
        m = (plat >= 3) & (plat < 8) & (fin > 3) & (fin < 75); E, A, B, lg, G, plat, fin = E[m], A[m], B[m], lg[m], G[m], plat[m], fin[m]; a, b = T[plat - 1], T[np.minimum(plat, 7)]
        for _ in range(4): x = (a + b) / 2; ok = (normale(A + (B - A) * x[:, None]) * G[:, 0]).sum(1) > math.cos(math.radians(.8)); a, b = np.where(ok, x, a), np.where(ok, b, x)
        X = fd._projette(f, A + (B - A) * a[:, None], 2, .02); fait = 0; note = lg * a * np.minimum(fin, 15)
        for k in np.argsort(-note):
            i, j = (int(v) for v in E[k])
            if len(F) - n0 >= n * (tour + 1) / tours or note[k] < 1.2: break
            if (i, j) not in bord or (j, i) not in bord or lg[k] * (1 - a[k]) < .05: continue
            p, q = bord[i, j], bord[j, i]; u, v = (next(w for w in F[t] if w not in (i, j)) for t in (p, q)); d = (B[k] - A[k]) / lg[k]
            if min(np.linalg.norm(np.cross(V[w] - A[k], d)) for w in (u, v)) < .03: continue                 # aiguille : la couper n'arrange rien
            w = len(V); V.append(X[k]); F[p], F[q] = (i, w, u), (w, i, v); F += [(w, j, u), (j, w, v)]; fait += 1
            for t in (p, q, len(F) - 2, len(F) - 1):
                for z in range(3): bord[F[t][z], F[t][(z + 1) % 3]] = t
        if not fait: break
    print("   faces planes arretees a leur conge : %d faces de plus" % (len(F) - n0), flush=True); return np.array(V), np.array(F, np.int64)


def fonderie(f, lo, hi, nom, triangles, fin="train_blanc", pas=.05, zones=(), vif=.035, ronds=(), plat=None, plats=0, separe=False):
    """Comme fonte.coule, avec des aretes usinees nettes, une coque sans fente et une reduction sans aiguilles en travers."""
    m0 = fd.maille

    def m1(f_, lo_, hi_, pas_=.05):
        V, F = _ferme(*m0(f_, lo_, hi_, pas_)); V, F = _arrondit(*_repare(f_, *_reduit(f_, _aretes(f_, V, F, pas_), F, triangles)), ronds)
        V, F = _plats(f_, V, F, plats) if plats else (V, F); return _bords(f_, V, F, *plat) if plat else (V, F)
    fd.maille = m1
    try:
        return coule(f, lo, hi, nom, None, fin, K.T2H, pas, zones=zones, vif=vif, separe=separe)
    finally:
        fd.maille = m0


def plates(o, angle):
    """Pour une piece a grandes faces planes : normales ponderees par l'aire a la place de celles du champ, qui bavent sur les longs triangles des plats."""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.normal_update()
    for e in bm.edges: e.smooth = e.calc_face_angle(0) < math.radians(angle)
    if "custom_normal" in me.attributes: me.attributes.remove(me.attributes["custom_normal"])
    vif = [not e.smooth for e in bm.edges]; bm.free(); a = me.attributes.get("sharp_edge") or me.attributes.new("sharp_edge", "BOOLEAN", "EDGE"); a.data.foreach_set("value", vif); me.update(); AT.normales_ponderees(o); return o


def fondues(o, angle=50.0, tours=2, f=None):
    """Normales de coin lues sur le champ, fondues entre faces voisines d'un meme sommet : poids de l'aire, donc les plats restent plats et les conges n'ont plus de facettes ; au-dela de l'angle, l'arete reste vive."""
    champ = f; me = o.data; m = len(me.loops); v = np.empty(m, np.int32); me.loops.foreach_get("vertex_index", v); N = np.empty(m * 3, np.float32); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3).astype(float); f = np.repeat(np.arange(m // 3), 3)
    C = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", C); C = C.reshape(-1, 3); T = C[v].reshape(-1, 3, 3); G = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(G, axis=1)
    ang = np.stack([np.arccos(np.clip(((T[:, (i + 1) % 3] - T[:, i]) * (T[:, (i + 2) % 3] - T[:, i])).sum(1) / np.maximum(np.linalg.norm(T[:, (i + 1) % 3] - T[:, i], axis=1) * np.linalg.norm(T[:, (i + 2) % 3] - T[:, i], axis=1), 1e-18), -1, 1)) for i in range(3)], 1).ravel()
    w = A[f] * ang; tri = np.argsort(v, kind="stable"); vt = v[tri]; c = math.cos(math.radians(angle))
    # triangles en aiguille dont un coin a pris la normale d'une paroi voisine : normales de la face qui partage leur grand cote
    F = v.reshape(-1, 3); g = G / np.maximum(A, 1e-18)[:, None]; L = np.linalg.norm(np.roll(T, -1, 1) - T, axis=2); h = A / L.max(1); bord = {(F[i, k], F[i, (k + 1) % 3]): (i, k) for i in range(len(F)) for k in range(3)}
    faux = np.nonzero((h < .02 * IN) & (L.max(1) > 12 * h) & ((N.reshape(-1, 3, 3) * g[:, None]).sum(2).min(1) < .7))[0]
    for i in faux[np.argsort(-h[faux])]:
        k = int(L[i].argmax()); j = bord.get((F[i, (k + 1) % 3], F[i, k]))
        if j and g[i] @ g[j[0]] > .7:
            na, nb = N[3 * j[0] + (j[1] + 1) % 3], N[3 * j[0] + j[1]]; N[3 * i + k], N[3 * i + (k + 1) % 3], N[3 * i + (k + 2) % 3] = na, nb, na + nb
        else: N[3 * i:3 * i + 3] = g[i]
    if champ:
        W = np.diag([IN, IN, IN, 1.0]) @ fd.VERS_BLENDER @ K.T2H; J = np.linalg.inv(W); X = T @ J[:3, :3].T + J[:3, 3]; m = X.mean(1)[:, None]; Q = np.concatenate([m, .3 * m + .7 * X], 1).reshape(-1, 3); q = (fd.gradient(champ, Q, .003) @ (W[:3, :3] / IN).T).reshape(-1, 4, 3)
        plan_ = np.nonzero(((q * g[:, None]).sum(2).min(1) > math.cos(math.radians(1.5))) & (h > .02 * IN) & (A > .015 * IN * IN))[0]; i = (3 * plan_[:, None] + np.arange(3)).ravel(); N[i] = np.repeat(g[plan_], 3, 0); w[i] *= 8; print("   %d faces planes" % len(plan_), flush=True)
    for _ in range(tours):
        S = N * w[:, None]
        for k in range(1, 24):
            i = np.nonzero(vt[k:] == vt[:-k])[0]
            if not len(i): break
            a, b = tri[i], tri[i + k]; ok = (N[a] * N[b]).sum(1) > c; a, b = a[ok], b[ok]; np.add.at(S, a, N[b] * w[b][:, None]); np.add.at(S, b, N[a] * w[a][:, None])
        N = S / np.maximum(np.linalg.norm(S, axis=1, keepdims=True), 1e-18)
    me.normals_split_custom_set(N.tolist()); me.update(); return o


def galbe(z0, r0, z1, r1, n=8):
    """Raccord en S entre deux rayons, pour un profil de revolution."""
    return [(z0 + (z1 - z0) * k / n, r0 + (r1 - r0) * (.5 - .5 * math.cos(math.pi * k / n))) for k in range(n + 1)]


# ================================================================== 1. fonderie
R_OREILLE_D, R_OREILLE_G = 1.14, .86              # bouts ronds des deux oreilles ; leurs bords s'ecartent ensuite vers le fut [C]
X_OREILLE_D, X_OREILLE_G = (-2.78, -1.52), (.47, 1.45)      # joues : a droite face exterieure lue a -2,78 sur le 960 [P] et -2,65 sur la fonderie [C]
Y_BORD = K.Y_JUPE + .30                           # bord bas de la jupe : 1,90 sous le boulon bas du phare, sur la face du 960 recalee avec la fonderie [P] [C]
R_BOUCHE = 2.30                                   # ouverture de la jupe
# Rayon exterieur de la jupe selon l'angle (0 devant, + a gauche), lu par triangulation sur la fonderie demontee [C] et ramene au 960 [P] :
# (angle, ventre rond, paroi basse, haut et bas de l'evasement, evasement residuel par pouce jusqu'au bord). Devant, la paroi laisse .04 a l'index du collier tournant.
JUPE = [(-180, 2.12, 2.39, 15.70, 15.00, 0), (-160, 2.11, 2.39, 15.72, 15.00, .02), (-140, 2.09, 2.40, 15.80, 15.02, .05), (-120, 2.06, 2.39, 15.92, 15.12, .10), (-103, 2.035, 2.35, 16.00, 15.25, .12), (-88, 2.02, 2.345, 16.00, 15.30, .12),
        (-64, 2.06, 2.46, 16.10, 15.15, .04), (-45, 2.09, 2.49, 16.15, 15.15, 0), (-30, 2.09, 2.49, 16.25, 15.22, 0), (0, 2.09, 2.49, 16.20, 15.22, 0), (30, 2.09, 2.49, 16.25, 15.22, 0), (45, 2.09, 2.49, 16.15, 15.15, 0),
        (64, 2.07, 2.50, 16.10, 15.10, 0), (100, 2.05, 2.52, 15.78, 15.00, 0), (112, 2.06, 2.52, 15.72, 15.02, 0), (128, 2.08, 2.47, 15.68, 15.03, 0), (146, 2.10, 2.41, 15.68, 15.00, 0), (160, 2.11, 2.39, 15.70, 15.00, 0)]


def _s(t):
    """Transition douce de 0 a 1 et sa derivee."""
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t), 6 * t * (1 - t)


def _corne(r, d, s=1):
    """Point (Z, X) d'une corne de butee : r le long du flanc de l'index braque a 28 degres, d = ecart a ce flanc. s = cote."""
    return -.148 + .883 * r - .469 * d, s * (.278 + .469 * r + .883 * d)


def _i2v(a, b, r):
    """fonte._i2 avec un rayon d'arete qui varie d'un point a l'autre."""
    return np.minimum(-r, np.maximum(a, b)) + np.hypot(np.maximum(r + a, 0), np.maximum(r + b, 0))


def _u2v(a, b, r):
    """fonte._u2 avec un rayon de conge qui varie d'un point a l'autre."""
    return np.maximum(r, np.minimum(a, b)) - np.hypot(np.maximum(r - a, 0), np.maximum(r - b, 0))


def _conge(a, b, r, c):
    """Reunion par un conge circulaire, c = cosinus entre les deux normales : il s'efface de lui-meme la ou les surfaces deviennent tangentes, quand fonte._u2 les gonflerait de .3 r."""
    p, q = r - a, r - b; return np.where((p > c * q) & (q > c * p), r - np.sqrt(np.maximum(p * p + q * q - 2 * c * p * q, 0) / np.maximum(1 - c * c, 1e-6)), np.minimum(a, b))


def _pres(f, lo, hi, m=.8):
    """f n'est calcule que pres de sa boite lo-hi ; plus loin que m, la distance a la boite suffit."""
    lo, hi = np.array(lo, float), np.array(hi, float)

    def g(P):
        q = np.maximum(np.maximum(lo - P, P - hi), 0); d = np.sqrt((q * q).sum(1)); n = d < m
        if n.any(): d[n] = f(P[n])
        return d
    return g


_ANGLES = np.arange(-180.0, 181.0)


def _tables():
    """Colonnes de JUPE sur une grille d'un degre, lissees sur une quinzaine de degres."""
    T = np.array(JUPE, float); a = np.r_[T[:, 0] - 360, T[:, 0], T[:, 0] + 360]; g = np.arange(-24.0, 25.0); w = np.exp(-(g / 7.0) ** 2 / 2); w /= w.sum()
    return [np.convolve(np.interp(np.arange(-204.0, 205.0), a, np.tile(c, 3)), w, "valid") for c in T.T[1:]]


_JUPE = _tables()


# evasement du col selon l'angle (0 devant, 180 derriere), part de E_COL : (angle, sous le plateau droit, au-dessus, sous le plateau gauche, au-dessus) ; il s'efface sur les flancs des renfoncements
# et au droit du bord arriere des plateaux, qui file tangent a l'anneau usine [C]
E_COL = .20
COL = ((0, 1, 1, 1, 1), (60, 1, 1, 1, 1), (74, 0, 1, 0, 1), (98, 0, .9, 0, .9), (112, 0, .6, 0, .7), (122, .05, .40, .15, .60), (131, .25, .36, .55, .60), (142, .68, .70, .66, .68), (153, .88, .88, .80, .80), (165, 1, 1, .95, .95), (180, 1, 1, 1, 1))


def _tables_col():
    T = np.array(COL, float); g = np.arange(-12.0, 13.0); w = np.exp(-(g / 4.0) ** 2 / 2); w /= w.sum(); a = np.abs(np.arange(-12.0, 193.0)); a = np.where(a > 180, 360 - a, a); return [np.convolve(np.interp(a, T[:, 0], c), w, "valid") for c in T.T[1:]]


_COL = _tables_col()


def _evase(x, y, z):
    a = np.degrees(np.arctan2(np.abs(x), z)); i = np.arange(181.0); db, dh, gb, gh = (np.interp(a, i, c) for c in _COL); h = _s((y - 27.95 - DY) / .3)[0]; return np.where(x < 0, db + (dh - db) * h, gb + (gh - gb) * h)


def _rayon(P):
    """Rayon exterieur du fut et de la jupe a l'angle et a la hauteur de chaque point, et sa pente suivant Y.
    La jupe part d'un pli net, plus bas devant que sur les flancs, s'arrondit en un ventre, puis s'evase jusqu'a la paroi basse [P] [C]."""
    x, y, z = P.T; v, dv = _s((y - 27.0) / 1.15); c = _evase(x, y, z); R = K.R_CORPS + E_COL * v * c; D = E_COL * dv * c / 1.15; m = y < 18.1
    if m.any():
        x, y, z = x[m], y[m], z[m]; a = np.degrees(np.arctan2(x, z)); rb, rm, ys, yp, k = (np.interp(a, _ANGLES, c) for c in _JUPE); c = np.clip(z / np.maximum(np.hypot(x, z), 1e-6), 0, 1)
        L = .85 - .15 * c * c; t = (17.58 + .28 * (1 - c) - y) / L; q = np.sqrt(t * t + .0064); t, dt = (t + q) / 2, (1 + t / q) / 2; dt = np.where(t < 1, dt, 0); t = np.minimum(t, 1)
        e, de = _s((ys - y) / (ys - yp)); w = yp - y; q = np.sqrt(w * w + .02)
        R[m] += (rb - K.R_CORPS) * t * (2 - t) + (rm - rb) * e + k * (w + q) / 2; D[m] -= (rb - K.R_CORPS) * 2 * (1 - t) * dt / L + (rm - rb) * de / (ys - yp) + k * (1 + w / q) / 2
    return R, D


def _fut(P):
    """Fut et jupe de revolution deformee, fermes en bas et en haut."""
    R, D = _rayon(P); y = P[:, 1]; d = (np.hypot(P[:, 0], P[:, 2]) - R) / np.sqrt(1 + D * D)
    return fd._i2(fd._i2(d, Y_BORD - .5 - y, .05), y - K.Y_SOMMET - .01, .41)


# longerons plats des deux flancs [C], visibles aussi sur la photo officielle [P] : bords arriere et avant (Z) selon la hauteur
BANDE = dict(y=(13.4, 14.4, 15.3, 15.7, 16.4, 17.4, 18.3, 19.5, 21.0, 23.3, 24.0, 26.0),
             d=((.10, .06, -.02, -.05, -.10, -.13, -.15, -.17, -.27, -.33, -.335, -.335), (.66, .64, .59, .51, .42, .38, .38, .37, .29, .235, .225, .225)),
             g=((-.20, -.20, -.20, -.20, -.20, -.20, -.21, -.25, -.30, -.33, -.335, -.335), (.32, .32, .32, .32, .32, .32, .32, .30, .27, .235, .225, .225)))
# dessous des goussets, |X| selon la hauteur : il quitte le flanc par un grand arc et finit tangent au bras ; lu par A x F, A x R et B x R [C], a .1 pres sur le 960 [P]
GOUSSET = ((13.0, 23.45, 23.80, 24.06, 24.28, 24.47, 24.65, 24.85, 25.22, 25.67, 25.90, 26.16, 26.35, 26.46), (1.87, 1.87, 1.885, 1.935, 2.00, 2.09, 2.24, 2.46, 2.93, 3.50, 3.80, 4.20, 4.72, 5.40))


def _avance(y): return DZ * _s((y - 21.3) / 3.0)[0]                       # le longeron rejoint le gousset, qui est un peu plus en avant [C]


def _lisse(v, n=12, e=.06):
    """Filtre une courbe echantillonnee tous les .02 pouce."""
    g = np.exp(-(np.arange(-n, n + 1) * .02 / e) ** 2 / 2); return np.convolve(np.pad(v, n, mode="edge"), g / g.sum(), "valid")


def _bande(s):
    """Longeron d'un flanc : a droite il descend jusqu'au bord en suivant l'evasement ; a gauche il s'ouvre en trompette sur le dessus de la boite [P] ; en haut il devient le dessous du gousset."""
    Y = np.arange(13.4, 26.01, .02); ar, av = BANDE["d" if s < 0 else "g"]
    if s < 0: X = _rayon(np.stack([-np.ones(len(Y)), Y, 0 * Y], 1))[0]; X = (X + 1.87 + np.sqrt((X - 1.87) ** 2 + .0009)) / 2
    else: X = np.interp(Y, (16.1, 16.7, 16.92, 17.12, 17.32, 17.47, 17.62, 17.78), (2.10, 2.12, 2.11, 2.07, 2.02, 1.965, 1.92, 1.90))
    X = _lisse(np.maximum(X, np.interp(Y - DY, *GOUSSET)) - .03 * _s((Y - DY - 23.95) / .3)[0]); pente = np.gradient(X, .02)

    def f(P):
        y = P[:, 1]; x = s * P[:, 0]; v = _avance(y); a, b = np.interp(y, BANDE["y"], ar) + v, np.interp(y, BANDE["y"], av) + v
        d = fd._i2((x - np.interp(y, Y, X)) / np.sqrt(1 + np.interp(y, Y, pente) ** 2), np.abs(P[:, 2] - (a + b) / 2) - (b - a) / 2, .05); d = fd._i2(d, 1.1 - x, .02); return fd._i2(d, y - 24.5 - DY if s < 0 else np.maximum(y - 24.5 - DY, 16.0 - y), .02)
    return f


def _jupe(f):
    """Bas de la jupe : cornes qui portent les butees, boite plate a gauche. Contours en plan (Z, X), vus de dessous ; tout descend trop bas, un seul plan coupe le dessous a la fin."""
    yb = Y_BORD - .5

    def corne(sg, flanc, ray, s0, s1, y0, y1, dessus):
        """Le flanc interieur et la face avant suivent l'index braque a 28 degres, la butee les coiffe ; epaule ronde dehors ; le flanc exterieur, oblique au bord (pente s0), se redresse vers le haut (pente s1) [P]."""
        ct = prisme(adouci([_corne(3.04, .195, sg), _corne(3.04, .675, sg)] + flanc + [(0, sg * .6), (1.5, sg * 1.15), _corne(2.20, .195, sg)], [.03, .14] + ray + [0, .1, 0]), PXZ, yb, 16.2, .0)

        def g(P):
            Q = P.copy(); Q[:, 0] += sg * (s0 - s1) * np.clip((P[:, 1] - y0) / (y1 - y0), 0, 1) * np.clip(2.22 - P[:, 2], 0, 3)
            d = -.469 * (P[:, 2] + .148) + .883 * (np.abs(P[:, 0]) - .278); return _i2v(ct(Q), dessus(P), .12 + .17 * np.clip((d - .33) / .15, 0, 1))
        return g
    rc = lambda P: .06 + .24 * np.clip((P[:, 2] - .45) / .6, 0, 1)
    td = _pres(corne(-1, [(1.2, -2.342), (.05, -2.445), (0, -2.2), (-.2, -1.4)], [.5, .05, .1, 0], .09, .04, 14.6, 15.3, plan((-2.4, 15.26, 2.2), (-.05, 1, .10))), (-2.5, yb, -.3), (0, 15.7, 2.7))
    tg = _pres(corne(1, [(1.04, 2.53), (.7, 2.53), (.2, 1.2)], [.5, .1, 0], .235, .145, 14.8, 15.3, plan((2.2, 15.27, 2.2), (0, 1, .08))), (0, yb, .2), (2.7, 15.8, 2.7))
    # boite : plaque fermee en bas, quatre coins arrondis (.16 a .20) ; bord bas en V, a .26 (avant), .11 (milieu, ou il se perd) et .30 (arriere) du bord de jupe ; flanc arriere droit et arete vive, dessus en dos d'ane ; la corne reste .07 en retrait [P] [C] [V] film de 2025
    pb = prisme(adouci([(1.04, 1.2), (1.04, 2.56), (.30, 2.60), (-.66, 2.60), (-.66, 1.2)], [0, .10, .6, .04, 0]), PXZ, yb, 17.2, .0)
    fb = prisme(adouci([(16.42, -.66), (16.55, -.24), (16.59, .38), (16.55, .85), (16.47, 1.04), (Y_BORD + .26, 1.04), (Y_BORD + .11, .15), (Y_BORD + .30, -.66)], [.16, .4, .5, .15, .16, .18, .5, .20]), PYZ, 0, 3.2, .0)
    boite = union(_pres(inter(pb, fb, r=.05), (0, yb, -1.1), (2.65, 16.65, 1.1)), _bande(1), r=.30); g = f

    def h(P):
        x, y, z = P.T; r = rc(P); d = _u2v(g(P), td(P), r); d = _u2v(d, tg(P), r * (1 - .5 * np.clip((x - 2.1) / .25, 0, 1))); d = _u2v(d, boite(P), .04 + .05 * np.clip((z - .72) / .3, 0, 1))
        return _i2v(d, Y_BORD - y, .05 + .07 * np.clip((np.hypot(x, z) - 2.42) / .12, 0, 1))
    return h


def _courbe(P, n=5):
    """Courbe lisse qui passe par tous les points donnes (Catmull-Rom centripete), n segments par intervalle : un angle rentrant de contour marquerait le conge."""
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); L = [P[0]]
    for i in range(len(P) - 1):
        a, b, c, d = Q[i:i + 4]; t = np.cumsum([0] + [math.sqrt(max(np.linalg.norm(v - u), 1e-6)) for u, v in ((a, b), (b, c), (c, d))])
        for x in np.linspace(t[1], t[2], n + 1)[1:]:
            A = [((t[j + 1] - x) * p + (x - t[j]) * q) / (t[j + 1] - t[j]) for j, (p, q) in enumerate(((a, b), (b, c), (c, d)))]; B = [((t[j + 2] - x) * A[j] + (x - t[j]) * A[j + 1]) / (t[j + 2] - t[j]) for j in (0, 1)]; L.append(((t[2] - x) * B[0] + (x - t[1]) * B[1]) / (t[2] - t[1]))
    return [tuple(p) for p in L]


def _oreilles(f):
    """Joues de l'axe chrome : profil vu de cote x contour vu de dessus ; entre elles, chaque joue rejoint le fut par un grand conge, que les alesages entament [P] [C]."""
    # grande : bout rond, bords qui s'ecartent vers le fut et vers l'interieur ; face exterieure plate devant, puis pan coupe droit jusqu'au fut ; dessous arriere en rampe vers le flanc
    r = R_OREILLE_D; x0, x1 = X_OREILLE_D
    c = [(YA + 1.16, ZA), (YA + 1.215, ZA - .42)] + _courbe([(YA + 1.25, ZA - 1.11), (23.25, .89), (23.45, .56), (23.66, .33), (23.87, .17), (24.05, -.15)]) + [(24.1, -.8), (19.6, -.8), (19.5, .33)] + _courbe([(19.7, .39), (20.0, .41), (20.18, .47), (20.33, .58), (20.45, .72), (20.53, .87), (20.57, 1.05), (YA - 1.23, ZA - 1.02), (YA - 1.17, ZA - .45), (YA - 1.12, ZA)])
    pf = union(prisme(c, PYZ, x0 - .3, .3, 0), cylindre((x0 - .3, YA + .02, ZA), (.3, YA + .02, ZA), r, 0)); pl = prisme([(3.9, x0), (3.9, x1), (-.8, x1), (-.8, x0)], PXZ, 18.5, 24.6, 0)
    biais, rampe = plan((x0, 0, 1.50), (-1, 0, -.53)), plan((-2.165, 20.22, .34), (-1, -.33, -.45))

    def grande(P):
        x, y, z = P.T; Q = P.copy(); Q[:, 1] = YA + (y - YA) / (1 + .065 * np.clip(x - x0, 0, 2.5)); a = .06 + _s((x - x0) / .6)[0] * (.02 + .22 * _s((2.7 - z) / 1.2)[0])
        return fd._i2(fd._i2(_i2v(pf(Q), pl(P), a), biais(P), .05), rampe(P), .10)
    # petite : flanc exterieur fondu dans le fut par un tres grand arc
    r_ = R_OREILLE_G; x0_, x1_ = X_OREILLE_G; y0, z0 = YA + .02, ZA - .10
    cg = [(y0 + r_, z0), (YA + 1.02, ZA - .40), (YA + 1.10, ZA - .75), (YA + 1.2, ZA - 1.3), (YA + 1.2, .3), (YA - 1.1, .3), (YA - 1.08, ZA - 1.3), (YA - 1.0, ZA - .70), (YA - .925, ZA - .36), (y0 - r_, z0)]
    qf = union(prisme(cg, PYZ, -.4, 2.4, 0), cylindre((-.4, y0, z0), (2.4, y0, z0), r_, 0)); cu = [(3.7, x0_), (3.7, x1_)] + [(1.75 - 2.67 * math.sin(t), x1_ + 2.67 * (1 - math.cos(t))) for t in np.linspace(0, .596, 18)] + [(.25, 1.2), (.25, x0_)]
    ql = prisme(cu, PXZ, 20.0, 24.0, 0)
    def petite(P): return _i2v(qf(P), ql(P), .07 + .20 * _s((1.1 - P[:, 0]) / .5)[0] * _s((2.5 - P[:, 2]) / 1.0)[0])
    gd = _pres(grande, (x0, 19.0, -.8), (-.3, 24.2, ZA + r), 1.3); pg = _pres(petite, (-.2, YA - 1.1, .25), (1.95, YA + 1.2, z0 + r_), 1.3); g = f

    def h(P):
        x, y, z = P.T; d = g(P); rho = np.maximum(np.hypot(x, z), 1e-6)
        for o, s, xj, q in ((gd, 1, x1, 1.0), (pg, -1, x0_, .75)):      # bille qui roule entre l'oreille et le fut : rayon q contre la joue interieure, .45 dessous, .30 dessus, plus petit hors de la grande joue
            e = o(P); t = np.minimum(d, e); m = np.nonzero((d < 1.65 * q) & (e < 1.3 * q) & (t > -.3))[0]
            if len(m):
                G = fd.gradient(o, P[m], .003); k = G[:, 0] ** 2; u = np.where(G[:, 0] * s > 0, k, 0); hors = .06 + .28 * np.clip((z[m] - .25) / .6, 0, 1) if s > 0 else .40; v = np.clip((x[m] + 1.75) / .3, 0, 1); r = u * q + (k - u) * hors + (1 - k) * (hors + (np.where(y[m] < YA, .45, .30) - hors) * v)
                cx = (xj + s * q) / (K.R_CORPS + q); nx, nz = u * cx + (1 - u) * x[m] / rho[m], u * math.sqrt(1 - cx * cx) + (1 - u) * z[m] / rho[m]; l = np.hypot(nx, nz); nx, nz = nx / l, nz / l      # normale du fut au point que touche la bille : connue le long de la joue
                c = u * s * cx + np.where((s < 0) & (G[:, 0] > 0), (1 - G[:, 1] ** 2) * (G[:, 0] * x[m] + G[:, 2] * z[m]) / rho[m], 0)      # flanc de la petite : presque tangent au fut
                c = np.clip(c, -.95, 1); t[m] = _conge(d[m] + np.minimum(nx * x[m] + nz * z[m] - rho[m], 0) * _s(4 * (1 - e[m] / (r * (1 - c))))[0], e[m], r, c)      # l'ecart s'efface avant le point de contact, au-dela duquel le fut reste le fut
            d = t
        return d
    return h


def _nervure(f):
    """Nervure du phare : joue usinee, coin haut rond, bas en demi-cercle autour du boulon, prolongee en une cote plus basse ; elle sort d'une embase large d'un pouce, a rebord en U, qui se fond dans la jupe [C] [P]."""
    N = K.NERVURE_PHARE; zf = N["z"][1]; yb, zt = N["trous_y"][1], N["trous_z"]; q = zf - zt
    emb = inter(prisme([(1.2, -.56), (2.02, -.56), (2.13, -.48), (2.25, -.21), (2.25, .21), (2.13, .48), (2.02, .56), (1.2, .56)], PXZ, 15.0, 19.2, .04), prisme(adouci([(-.53, 15.74), (.53, 15.74), (.53, 18.50), (-.24, 18.50), (-.53, 18.20)], [.2, .2, .2, .1, .1]), I4, 1.0, 3.2, 0), r=.06)

    def embase(P): Q = P.copy(); Q[:, 2] -= .11 * _s((16.40 - P[:, 1]) / .55)[0]; return emb(Q)
    c = list(adouci([(18.60, 1.3), (18.56, 2.05), (18.47, zf), (yb, zf)], [0, 0, .30, 0])) + [(yb - q * math.sin(t), zt + q * math.cos(t)) for t in np.linspace(0, math.pi / 2, 7)[1:]]
    c += [(yb - q - .01 - .10 * (1 - math.cos(t)), 2.55 - .10 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 5)] + [(15.80, 2.44), (15.72, 2.39), (15.70, 1.3)]
    e, n = _pres(embase, (-.56, 15.7, 1.2), (.56, 18.5, 2.4)), _pres(prisme(c, PYZ, *N["x"], .03), (N["x"][0], 15.7, 1.3), (N["x"][1], 18.6, zf))

    def h(P): b = np.clip((16.05 - P[:, 1]) / .25, 0, 1); return _u2v(_u2v(f(P), e(P), .10 + .25 * b), n(P), .05 + .10 * b)
    return h


def _patte(f):
    """Dos du bas : patin et patte percee qui portent le bras a galet, puis bossage a face plate ou se visse la valve [C]."""
    dos = repere(O, (0, 0, -1), (-1, 0, 0)); f = union(f, _pres(prisme(rect(1.16, 2.50, .15, 0, 17.25), dos, 1.3, 2.08, .06), (-.58, 16, -2.08), (.58, 18.5, -1.3)), r=.10)
    y = K.BRAS_GALET_T[1][1]; z = K.BRAS_GALET_T[1][2]; q = .37; bas = [(y - q * math.sin(t), z - q * math.cos(t)) for t in np.linspace(0, math.pi / 2, 7)]
    c = list(adouci([(18.47, -1.3), (18.47, z - q), (y, z - q)], [0, .37, 0])) + bas[1:] + [(y - q, -1.3)]; b = [(-.43, 16.3), (-.42, 16.05), (-.29, 15.70)] + [(.28 * math.cos(t), Y_VALVE - .06 + .28 * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 9)] + [(.29, 15.70), (.42, 16.05), (.43, 16.3)]
    f = union(f, _pres(prisme(b, dos, 1.3, Z_VALVE, .09), (-.43, 15.2, -Z_VALVE), (.43, 16.3, -1.3)), r=.18)
    return union(f, _pres(prisme(c, PYZ, -.43, .43, .05), (-.43, 16.0, -2.95), (.43, 18.5, -1.3)), r=.09)


Z_VALVE = 2.54                                    # face du bossage de la valve, derriere la jambe [C]
Y_VALVE = 15.68                                   # axe du raccord rouge : .77 sous le boulon du bas du bras sur lksn93, .65 a .87 sur N330KT, N960DH et le film de 2025 [P] [V]


_YG = np.arange(20.0, 28.61, .02)
_XG = _lisse(np.interp(_YG, *GOUSSET) - .03 * (1 - _s((_YG - 23.6) / .3)[0])); _PG = np.gradient(_XG, .02)                                     # dessous : |X| et sa pente ; sous 23,6 le longeron prend le relais
_FG = _lisse(np.interp(_YG, (20, 24.0, 24.30, 24.50, 24.65, 24.80, 25.0, 28.6), (.225, .225, .205, .215, .26, .375, .56, 3.98))); _QG = np.gradient(_FG, .02)      # bord avant (Z) et sa pente
# peau arriere (Z) de chaque gousset, a |X| = 2,9 a droite et 2,2 a gauche : inclinee, une crete a 26,35, puis elle recule doucement en montant ; elle avance de .18 par pouce vers l'exterieur [C]
_CRETE = lambda bas, haut: _lisse(np.maximum(np.minimum(bas, haut), -.36), 30, .13)
_PA = {-1: _CRETE(.04 + .67 * (_YG - 25.2), .80 - .08 * (_YG - 26.4)), 1: _CRETE(np.minimum(_FG - .47, .09 + 1.2 * (_YG - 25.0)), 1.08 - .36 * (_YG - 26.35))}; _QA = {s: np.gradient(t, .02) for s, t in _PA.items()}
_RA = _s((_YG - 24.35) / .5)[0]                                                                                                            # arrondi entre le dessous et la peau arriere : il nait au bas du gousset
# plateaux : bord arriere en plan (Z a |X| = 3,11 et pente), niveau, bas de la tranche, pente du plafond vers l'avant
PLATEAU = {-1: (.675, 1.15, YB + .985, 28.02, .38), 1: (.53, 1.12, YB + .865, 27.90, .12)}
# dessus des bras [C] : hauteur sur l'axe, normale (Y, Z) et distance du pan avant tangent au tube, dessous, bord arriere vu de dessus (|X|, Z) : une marche douce de .08 au-dessus du plateau, qui meurt le long du col
TABLETTE = {-1: (1.07, (.724, .690), 1.0, 27.80, ((1.90, -.25), (2.03, .16), (2.12, .43), (2.17, .67), (2.22, 1.01), (2.37, 1.24), (2.65, 1.40), (3.0, 1.48), (3.85, 1.57), (5.1, 1.66))),
            1: (.94, (.810, .586), .81, 27.96, ((1.80, .10), (2.35, .80), (2.69, 1.25), (2.95, 1.42), (3.32, 1.46), (3.7, 1.44), (4.2, 1.49), (5.1, 1.55)))}      # a gauche elle ne sort que du flanc droit de la bride
# face de bout du bras gauche [C] : rayon selon l'angle (0 en haut, + vers l'avant) : disque a deux levres, l'une en haut, l'autre en bas vers l'arriere, dans le prolongement du gousset
BOUT_G = ((-176, -172, -166, -160, -155, -151, -146, -136, -126, -116, -106, -97, -85, -72, -61, -51, -42, -32, -23, -16, -11, -7, -3, 0, 6, 12, 17, 26, 39, 50, 63, 76, 88, 102, 114, 127, 139, 147, 156, 163, 172, 179),
          (.93, .99, 1.03, 1.04, 1.02, .97, .90, .84, .84, .86, .87, .88, .88, .89, .92, .94, .95, .95, .97, 1.01, 1.06, 1.06, 1.06, 1.05, 1.03, .97, .94, .93, .92, .91, .89, .87, .86, .85, .85, .86, .86, .85, .86, .87, .86, .89))


def _tour(T, e=3.0):
    """Table (angles, valeurs) sur une grille d'un degre, periodique et lissee."""
    g = np.arange(-12.0, 13.0); w = np.exp(-(g / e) ** 2 / 2); return np.convolve(np.interp(np.arange(-192.0, 193.0), T[0], T[1], period=360), w / w.sum(), "valid")


_RB = _tour(BOUT_G); _DB = np.degrees(np.gradient(_RB)) / _RB


def _bout_gauche(P):
    """Bout du bras gauche : la section a deux levres grandit doucement jusqu'a la face usinee."""
    x, y, z = P.T; y, z = y - YB, z - ZB; t = np.degrees(np.arctan2(z, y)); k = .98 * (.91 + .09 * _s((x - 4.65) / .85)[0])
    return fd._i2(fd._i2((np.hypot(y, z) - k * np.interp(t, _ANGLES, _RB)) / np.sqrt(1 + np.interp(t, _ANGLES, _DB) ** 2), x - K.X_TOURILLON, .04), 2.0 - x, .02)


def _dessous(x, y): return (x - np.interp(y, _YG, _XG)) / np.sqrt(1 + np.interp(y, _YG, _PG) ** 2)


def _coin(P):
    """Pan avant de la tablette, tangent au tube de chaque bras."""
    d = {s: (P[:, 1] - YB) * T[1][0] + (P[:, 2] - ZB) * T[1][1] - T[2] for s, T in TABLETTE.items()}; return d[-1] + (d[1] - d[-1]) * _s(P[:, 0] / .8 + .5)[0]


def _ame(P):
    """Gousset d'un bras : peau avant inclinee, dessous plat qui prolonge le longeron du flanc, peau arriere ; le plateau le coiffe et deborde vers l'arriere jusqu'a un bord droit tangent au col [C]."""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; g = P[:, 0] > 0; yi = lambda T: np.interp(y, _YG, T); m = _s(P[:, 0] / .8 + .5)[0]; ze, pe, ni, pl, kp = (b + (a - b) * m for a, b in zip(PLATEAU[1], PLATEAU[-1])); n = np.sqrt(1 + pe * pe)
    avant = fd._i2((z - yi(_FG)) / np.sqrt(1 + yi(_QG) ** 2), fd._i2(z - (ZB + .62), _coin(P), .10), .5); bord = ze + pe * (x - 3.11)
    # la peau arriere s'efface vers l'exterieur dans l'arriere du tube ; au-dessus de l'axe elle ne depasse pas le bord du plateau
    cote = lambda T: np.where(g, yi(T[1]), yi(T[-1])); fa = np.maximum(cote(_PA) + .18 * np.where(g, _s((y - 26.2) / .4)[0] * (x - 2.2), x - 2.9), -.36); rt = np.where(g, .81, 1.0); t = np.abs(y - YB) / rt
    tube = ZB - rt * np.where(t < .85, np.sqrt(np.clip(1 - t * t, .2, 1)), np.maximum(.527 - 1.6 * (t - .85), 0)); w = _s((x - 3.6) / 1.3)[0]; v = _s((y - 27.15) / .45)[0]
    A, B = w * (np.maximum(tube - fa, 0) + .06), v * np.maximum(np.minimum(bord + .05, tube + .02) - fa, 0); arr = (fa + (A + B + np.sqrt((A - B) ** 2 + .0036) - .06) / 2 - z) / np.sqrt(1.03 + cote(_QA) ** 2 + w * w + 1.4 * v * v * _s((x - 2.4) / 1.2)[0])
    d = fd._i2(fd._i2(y - ni + .10, _dessous(x, y), .07), avant, .10); d = fd._i2(fd._i2(d, x - 4.9, .05), 23.2 - y, .02); d = _i2v(d, arr, .05 + yi(_RA) * (np.where(g, .10, .20) + .45 * _s((x - 3.5) / 1.2)[0]) * (1 - _s((y - 26.9) / .5)[0]))
    e = np.where(x + pe * (z + DZ) > 0, (bord - z) / n, np.hypot(x, z + DZ) - (3.11 * pe - ze - DZ) / n)                                                     # le bord droit, puis le cercle qui le touche
    b = fd._i2(fd._i2(e, y - ni, .11), fd._i2((pl + kp * np.minimum(e, 0) - y) / np.sqrt(1 + kp * kp), fd._i2(avant, x - 4.0, .05), .03), .06); return fd._u2(d, b, .32)


def _tablette(s):
    h, n, d, bas, C = TABLETTE[s]; c = adouci([(z, s * x) for x, z in C] + [(2.4, s * 5.1), (2.4, s * 1.2), (C[0][1] - .1, s * 1.2)], [0] + [9] * (len(C) - 2) + [0] * 4)
    return inter(_pres(prisme(c, PXZ, bas, YB + h, .15), (min(s * 1.2, s * 5.1), bas, -.3), (max(s * 1.2, s * 5.1), YB + h, 2.4)), plan((0, YB + n[0] * d, ZB + n[1] * d), (0, *n)), r=.10)


def _meurt(P):
    """La ou la marche droite s'efface dans le plateau : derriere, le long du col [C]."""
    return (1 - _s((np.hypot(P[:, 0], P[:, 2] + DZ) - 2.1) / .6)[0]) * (1 - _s((P[:, 2] - .9) / .5)[0]) * (P[:, 0] < 0)


def _dessus(f):
    """Pose les deux tablettes sur les bras."""
    d, g = _tablette(-1), _tablette(1); f = union(f, g, r=.12); h = YB + TABLETTE[-1][0]

    def t(P): k = _meurt(P); return _u2v(f(P), np.maximum(d(P), P[:, 1] - h + .11 * k), .12 - .09 * k)
    return t


def _arete(f, g, r):
    """Intersection a arete ronde exacte, quel que soit l'angle des deux faces (fonte.inter creuse quand elles sont presque paralleles)."""
    def h(P):
        a, b = f(P), g(P); t = np.maximum(a, b); m = np.nonzero((np.minimum(a, b) > -2 * r) & (abs(t) < .4))[0]
        if len(m): t[m] = -_conge(-a[m], -b[m], r, np.clip((fd.gradient(f, P[m], .003) * fd.gradient(g, P[m], .003)).sum(1), -.9, .999))
        return t
    return h


N_BRIDE = np.array([(-.2243, -.1426, .9640), (0, -.4226, .9063)])      # face avant de la bride, et sa bascule vers l'axe du bras


def _bride(f):
    """Bride triangulaire de l'amortisseur de shimmy, lue sur la photo de dessus et portee a la place que donne le contrat : coin avant droit rond, flanc droit en S, bords gauche et arriere qui rentrent dans l'anneau ; la face avant bascule vers l'axe du bras et s'y perd, sans dessous visible [C]."""
    c = [(1.45, -.10)] + _courbe([(1.97, .0), (2.16, .13), (2.29, .33), (2.40, .55), (2.53, .78), (2.69, 1.02), (2.84, 1.16), (3.06, 1.27)], 3) + [(3.533, 1.28)] + _courbe([(3.43, 1.88), (3.31, 1.99), (3.23, 2.17), (3.183, 2.33), (3.165, 2.55)], 3) + [(3.165, 3.6), (1.86, 3.6), (.84, 2.07), (1.2, 1.0)]
    avant = _arete(plan((2.48, K.Y_BRIDE, 2.89), N_BRIDE[0]), plan((0, Y0, Z0) + .80 * N_BRIDE[1], N_BRIDE[1]), 1.4)
    c = adouci([(z - .01, x - .38) for x, z in c], [.08 if q in ((3.533, 1.28), (3.43, 1.88)) else 0 for q in c]); b = _pres(inter(_arete(prisme(c, PXZ, 26.92, K.Y_BRIDE, .05), avant, .33), union(plan((0, 28.02, 0), (0, -1, 0)), plan((0, 27.95, 1.05), (0, -1, -.8))), r=.05), (.42, 26.9, -.15), (3.22, K.Y_BRIDE + .1, 2.95))

    def h(P):
        d, e = f(P), b(P); t = np.minimum(d, e); m = np.nonzero((d < .42) & (e < .42) & (t > -.2))[0]
        if len(m): c = np.clip((fd.gradient(f, P[m], .003) * fd.gradient(b, P[m], .003)).sum(1), -.9, 1); t[m] = _conge(d[m], e[m], .22 + .9 * _s((c - .75) / .2)[0], c)      # plus large la ou la facette rase le bras
        return t
    return h


def _entaille(f):
    """Renfoncement gauche : le flanc du fut y est dresse par un plan en legere depouille, qui laisse une arete vive derriere [C]. Sous Y 17,3 son fond remonte en pente douce (l'alesage de la jupe, rayon 1,88, monte jusque-la) et s'efface dans l'evasement de la jupe ; sous Y 17,9 ses bords sont tres adoucis : derriere la boite, la paroi est lisse jusqu'au bord [P] F-HAHF [V] film de 2025."""
    n = np.array([.985, 0, -.174])

    def h(P):
        y = P[:, 1] - DY; t = 17.3 - P[:, 1]; a = f(P); b = -fd._i2(1.82 - .058 * np.clip(y - 24.5, -1, 3.6) + .23 * (t + np.sqrt(t * t + .04)) - P @ n, y - 27.95, .30)
        w = np.clip((17.9 - P[:, 1]) / .5, 0, 1); return fd._i2(a, b, .02) * (1 - w) - _conge(-a, -b, 2.0, .906) * w
    return h


def _borde():
    """Conge entre un plateau et le col, degre par degre, dessous puis dessus : jamais plus grand que ce dont le bord droit depasse du col, sinon le col gonflerait la ou ils se confondent."""
    a = np.arange(181.0); L = []
    for s, H in ((-1, _COL[:2]), (1, _COL[2:])):
        ze, pe = PLATEAU[s][0] + DZ, PLATEAU[s][1]; d0 = (3.11 * pe - ze) / math.sqrt(1 + pe * pe); an = 180 - math.degrees(math.atan(pe)); c = np.cos(np.radians(a - an)); q = np.where(c > .2, d0 / np.maximum(c, .2), 9)
        L += [np.where(a < an, np.clip(1.4 * (q - K.R_CORPS - E_COL * h), .004, .5), .004) for h in H]
    return L


_BORDE = _borde()


def _au_fut(f, g):
    """Raccord des bras et des goussets au fut : grand conge devant comme derriere, aucun la ou le gousset se confond avec le flanc ; plus serre dans l'angle du renfoncement gauche."""
    def h(P):
        x, y, z = P.T; y = y - DY; a = np.degrees(np.arctan2(np.abs(x), z)); i = np.arange(181.0); m = _s((y - 27.45) / .4)[0]; k = _s((y - 27.95) / .3)[0]; db, dh, gb, gh = (np.interp(a, i, c) for c in _BORDE); b = np.where(x < 0, db + (dh - db) * k, gb + (gh - gb) * k)
        r = .50 * np.clip((y - 24.1) / .6, .1, 1) * (1 - .2 * _s((x - .5) / .5)[0] * _s((27.9 - y) / .5)[0] * _s((.5 - z) / .4)[0]); r = r + (np.minimum(np.maximum(b, .12 * (1 - k)), r) - r) * m; r = r + (np.minimum(r, .14) - r) * k * _s((x - .2) / .3)[0] * _s((z - .9) / .4)[0]; d, e = f(P), g(P); c = np.zeros(len(P)); i = np.nonzero((y > 27.5) & (d < r) & (e < r) & (np.minimum(d, e) > -.3))[0]
        if len(i): c[i] = np.clip((fd.gradient(f, P[i], .003) * fd.gradient(g, P[i], .003)).sum(1), 0, 1) * _s((y[i] - 27.5) / .3)[0]
        return _conge(d, e, r, c)
    return h


def _languette(P):
    """Languette derriere la tete : relief de .045 qui epouse le col, un peu penchee, ronde en bas [C]."""
    return fd._i2(_LG(P), _fut(P) - .045, .02)


def _porte(f):
    """Les bras et l'ame, portes sur l'axe des tourillons."""
    D = np.array([0.0, DY, DZ]); return lambda P: f(P - D)


def champ_corps(perce=True):
    """Champ de distance de toute la fonderie ; perce=False : sans les alesages."""
    # bras : a droite tube et collet rond, a gauche tube plus petit et bout a deux levres ; tablette plate dessus [C]
    brd = union(capsule((0, YB, ZB), (-4.9, YB, ZB), 1.0), tourne([(4.45, 0), (4.45, .98)] + galbe(4.70, 1.0, 4.98, K.R_TOURILLON, 5) + [(K.X_TOURILLON - .04, K.R_TOURILLON), (K.X_TOURILLON, K.R_TOURILLON - .04), (K.X_TOURILLON, 0)], repere((0, YB, ZB), (-1, 0, 0), UY)), r=.05)
    brg = union(capsule((0, YB, ZB), (4.6, YB, ZB), .90, .78), _bout_gauche, r=.12)
    bras = union(brd, brg, r=.10); f = union(lambda P: _u2v(bras(P), _ame(P), .06 + .26 * np.maximum(np.clip((P[:, 2] - 1.05) / .45, 0, 1), .7 * np.clip((27.1 - P[:, 1]) / .4, 0, 1))), capsule((0, 25.6, 1.30), (0, 27.1, 2.25), .42), r=.45)
    # sieges des boulons creux qui arretent les axes de tourillon, devant et derriere chaque bras : vrais bossages a gauche, a peine en relief a droite
    for s, (av, ar) in SIEGES.items(): f = union(f, cylindre((s * X_ARRET, Y_ARRET - DY, ZB), (s * X_ARRET, Y_ARRET - DY, av - DZ), .52 if s > 0 else .43, .02, .355 if s > 0 else .43), cylindre((s * X_ARRET, Y_ARRET - DY, ZB), (s * X_ARRET, Y_ARRET - DY, ar - DZ), .52 if s > 0 else .44, .02, .42), r=.10)
    f = _bride(_porte(_dessus(f))); f = _au_fut(f, _entaille(_fut))
    f = union(f, _bande(-1), r=.05)                                        # longeron droit ; le gauche vient avec la boite
    f = _patte(_jupe(_nervure(_oreilles(f))))
    # reliefs de fonderie : pave a numeros sous l'ame, pastille oblongue sur les bras, languette derriere la tete
    f = union(f, inter(prisme(rect(1.40, 1.06, .12, 0, 25.07), I4, 0, 2.4, .04), cylindre((0, 24.0, 0), (0, 26.1, 0), K.R_CORPS + .09, .02), r=.03), r=.04)
    f = union(f, inter(pave(repere((-1.36, 27.50 + DY, 2.6 + DZ), UZ, UX), 1.72, .45, 1.0, .20), cylindre((-3, Y0, Z0), (1, Y0, Z0), 1.05, .02), r=.02), r=.03)
    f = union(f, _pres(_languette, (-.6, 27.9, -2.2), (.7, K.Y_SOMMET, -1.4)), r=.05)
    f = inter(f, plan((0, K.Y_SOMMET, 0), UY))                             # dessus usine d'un seul plan
    if not perce:
        return f
    return moins(f, *percages(), r=.0)


I4 = np.eye(4)
_LG = prisme(rect(.62, 1.5, .28, 0, 0), repere((.10, 28.86, 0), (0, 0, -1), (-math.cos(.21), math.sin(.21), 0)), 1.3, 3, .0)
R_ALESAGE = 1.88                                  # alesage au-dessus du joint : il laisse .1 de paroi derriere
X_ARRET, Y_ARRET = 3.76, 27.44 + DY               # boulons d'arret des tourillons, paralleles a Z [C]
SIEGES = {-1: (2.78 + DZ, .70 + DZ), 1: (2.85 + DZ, .77 + DZ)}        # Z des sieges avant et arriere, par cote
PHI_ARRET, X_AXE_ARRET = 6.0, .92                # boulon d'arret de l'axe chrome, sur le devant de la petite oreille [P] [C]
U_ARRET = (0.0, math.sin(math.radians(PHI_ARRET)), math.cos(math.radians(PHI_ARRET)))
P_ARRET = (X_AXE_ARRET, YA + .02 + .79 * U_ARRET[1], ZA - .10 + .79 * U_ARRET[2])
N_VIS = {s: (s * .883, 0.0, -.469) for s in (1, -1)}                       # vis des butees : perpendiculaires au flanc de contact [P]
Y_BUTEE = (14.53, 15.13); R_VIS, D_VIS = 2.83, .480                          # hauteur des butees ; place des vis le long du flanc, et ecart du siege
P_VIS = {s: (_corne(R_VIS, D_VIS, s)[1], sum(Y_BUTEE) / 2, _corne(R_VIS, D_VIS)[0]) for s in (1, -1)}


def _le_long(p, n, d): return tuple(np.array(p, float) + np.array(n, float) * d)


TROUS_BRIDE = ((2.00, 1.15), (.98, 2.15), (2.42, 2.55))


def percages():
    """Alesages, lamages et trous usines."""
    J = K.ALESAGE_JUPE
    L = [cylindre((0, 13, 0), (0, 31, 0), 1.36, 0), cylindre((0, 13, 0), (0, J["y"], 0), R_ALESAGE, .0), cylindre((0, 13, 0), (0, Y_BORD + .34, 0), R_BOUCHE, 0, R_BOUCHE - .06), cylindre((-3.5, YA, ZA), (2.0, YA, ZA), K.AXE_CHROME["r"] + .012, 0)]
    for s in (1, -1):
        L += [cylindre((s * 3.25, Y0, Z0), (s * 7, Y0, Z0), .535, .04), cylindre((s * X_ARRET, Y_ARRET, -1.0), (s * X_ARRET, Y_ARRET, 4.0), .20, 0)]
        L.append(cylindre(P_VIS[s], _le_long(P_VIS[s], N_VIS[s], .7), .175, 0))
    N = K.NERVURE_PHARE; L += [cylindre((-1, y, N["trous_z"]), (.4, y, N["trous_z"]), .135, 0) for y in N["trous_y"]]
    L += [cylindre((-1, y, z), (1, y, z), .155, 0) for _, y, z in K.BRAS_GALET_T] + [cylindre(P_ARRET, _le_long(P_ARRET, U_ARRET, .5), .35, 0)]
    L += [cylindre((x, 28.2, z), (x, 30, z), .10, 0) for x, z in TROUS_BRIDE] + [cylindre((1.77, K.Y_BRIDE - .40, 1.94), (1.77, 30, 1.94), .50, 0), prisme(enveloppe([(z, x, .315) for x, z in TROUS_BRIDE], 18), PXZ, K.Y_BRIDE, 30, .0)]
    return L


def ronds():
    N, V = K.NERVURE_PHARE, K.Y_SOMMET
    return [(P_ARRET, _le_long(P_ARRET, U_ARRET, .5), .35, 24), ((-3.5, YA, ZA), (2.0, YA, ZA), K.AXE_CHROME["r"] + .012, 26), ((1.77, K.Y_BRIDE - .42, 1.94), (1.77, K.Y_BRIDE + .1, 1.94), .50, 26)] + [(P_VIS[s], _le_long(P_VIS[s], N_VIS[s], .7), .175, 20) for s in (1, -1)] \
        + [((-1, y, N["trous_z"]), (.4, y, N["trous_z"]), .135, 16) for y in N["trous_y"]] + [((x, 28.2, z), (x, K.Y_BRIDE + .1, z), .10, 14) for x, z in TROUS_BRIDE]


def fut():
    nu = union(plan((0, K.Y_SOMMET - .006, 0), (0, -1, 0)), prisme(enveloppe([(z, x, .33) for x, z in TROUS_BRIDE], 18), PXZ, K.Y_BRIDE - .41, 30, .0), cylindre((0, 13, 0), (0, 31, 0), 1.375, 0), cylindre((0, 13, 0), (0, 16.62, 0), R_ALESAGE + .012, 0),
               cylindre((3.2, Y0, Z0), (6, Y0, Z0), .545, 0), cylindre((-6, Y0, Z0), (-3.2, Y0, Z0), .545, 0))
    lam = union(*[cylindre(_le_long(P_VIS[s], N_VIS[s], -.02), _le_long(P_VIS[s], N_VIS[s], .7), .178, 0) for s in (1, -1)])      # lamages des vis de butee : ni peinture ni metal clair, sombres sur la photo [P]
    f = champ_corps(); T = np.radians(np.linspace(26.5, 90.5, 15)); V = [(q * math.sin(t), K.Y_SOMMET + y, q * math.cos(t)) for t in T for q, y in ((1.922, -.02), (1.945, .011), (1.968, -.02))]; n = len(T) - 1; a = 1.95 * T; H = (0, .04, .08, .13)
    F = [(3 * i + k, 3 * i + 3 + k, 3 * i + 3 + (k + 1) % 3, 3 * i + (k + 1) % 3) for i in range(n) for k in range(3)]; UV = [[(a[i], H[k]), (a[i + 1], H[k]), (a[i + 1], H[k + 1]), (a[i], H[k + 1])] for i in range(n) for k in range(3)]
    F += [(0, 1, 2), (3 * n + 2, 3 * n + 1, 3 * n)]; UV += [[(9, 0), (9.02, .03), (9.04, 0)], [(9.1, 0), (9.12, .03), (9.14, 0)]]; filet = Piece().ajoute(V, F, UV, "train_blanc")      # peinture restee entre l'anneau usine et la bride [C]
    return reunit("CORPS_FUT", fondues(fonderie(f, (-6.05, 14.1, -3.0), (6.05, 29.25, 3.95), "CORPS_FUT", 9000, zones=[(nu, "alu_brut"), (lam, "acier_phosphate")], separe=True, ronds=ronds(), plat=(K.Y_SOMMET, 2.02), plats=200), f=f), filet)


# ================================================================== 2. aides des petites pieces
def revx(profil, y, z, n, fin, **k): return revolution(profil, n, fin, **k).T(repere((0, y, z), UX, UY))          # profil [(X, rayon)]
def revy(profil, n, fin, **k): return revolution(profil, n, fin, **k).T(AXEY)                                   # profil [(Y, rayon)]
def revz(profil, x, y, n, fin, **k): return revolution(profil, n, fin, **k).T(repere((x, y, 0), UZ, UY))          # profil [(Z, rayon)]


def rond(z0, z1, r, n, fin, ch=0.0):
    """Rondelle ou entretoise pleine : le trou est cache par la piece qui la traverse."""
    return revolution([(z0, 0), (z0, r - ch), (z0 + ch, r), (z1 - ch, r), (z1, r - ch), (z1, 0)] if ch else [(z0, 0), (z0, r), (z1, r), (z1, 0)], n, fin)


def net(p):
    """Retire les sommets dont aucune face ne se sert (il en reste sous les six pans)."""
    u = np.unique([i for f in p.f for i in f]); k = np.zeros(len(p.v), int); k[u] = np.arange(len(u)); q = Piece(); q.v = p.v[u]; q.f = [tuple(int(k[i]) for i in f) for f in p.f]; q.uv, q.m = p.uv, p.m; return q


def reunit(nom, *L, lisse=50.0):
    """Un seul objet a partir de fonderies et de pieces ; chaque coque garde ses normales."""
    R = []
    for i, p in enumerate(L):
        o = p if hasattr(p, "data") else objet(net(p).T(K.T2H), "%s_%02d" % (nom, i), angle=lisse)
        if o.get("normales") != "champ": AT.normales_ponderees(o)
        R.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in R: o.select_set(True)
    bpy.context.view_layer.objects.active = R[0]
    if len(R) > 1: bpy.ops.object.join()
    R[0]["normales"] = "champ"; R[0].name = nom; return R[0]


def bosse(f, a, k, g=0.0):
    """Surface irreguliere, posee a la spatule : f deplacee de a pouces environ, k = frequence (radians par pouce), g = graine."""
    def h(P):
        x, y, z = (P * k).T
        return f(P) - a * (np.sin(x + 1.3 * np.sin(.9 * y + g) + g) * np.sin(1.1 * y + .7 * np.sin(1.3 * z + 2 * g) + .5 * g) + .6 * np.sin(1.9 * z + .8 * np.sin(1.7 * x) + 3 * g) * np.sin(2.1 * x + 1.1 * y + g))
    return h


def bavure(M, ri, re, h, g=0.0, n=16, a=.16, fin="mastic_noir", bas=-.05):
    """Bourrelet de mastic ecrase autour d'un ecrou : anneau ferme, bord irregulier, pose sur le plan z = 0 du repere M et enfonce dans la fonderie."""
    V, F, UV = [], [], []; R = (ri + re) / 2; l = re - ri; arc = (0, l, l + h * .6 - bas, 1.8 * l + h - bas, 1.8 * l + 2 * h - 2 * bas)
    for i in range(n):
        t = 2 * math.pi * i / n; k = 1 + a * (.62 * math.sin(t + g) + .55 * math.sin(2 * t + 2.1 * g + 1) + .20 * math.sin(3 * t + 3.3 * g)); q = 1 + .5 * a * (math.sin(2 * t + 1.7 * g) + math.sin(3 * t + g))
        e = max(re * k, ri + .06); c, s = math.cos(t), math.sin(t)
        for r, z in ((ri, bas), (e, bas), (ri + (e - ri) * .72, h * .80 * q), (ri, h * q)): V.append((r * c, r * s, z))
    for i in range(n):
        j = (i + 1) % n; u0, u1 = 2 * math.pi * R * i / n, 2 * math.pi * R * (i + 1) / n
        for k in range(4):
            m = (k + 1) % 4; F.append((i * 4 + k, j * 4 + k, j * 4 + m, i * 4 + m)); UV.append([(u0, arc[k]), (u1, arc[k]), (u1, arc[k + 1]), (u0, arc[k + 1])])
    p = Piece().ajoute(V, F, UV, fin); return p.T(M)


def crenele(plat, h, trou, fin="acier_phosphate"):
    """Ecrou a creneaux : six pans, puis couronne fendue six fois ; base en z = 0."""
    hb = .62 * h; r = plat / 2 * .97; ri = trou + .035; w = .16 * plat; C = []; d, e = math.degrees(math.asin(w / 2 / r)), math.degrees(math.asin(min(.95, w / 2 / ri)))
    for i in range(6): C += [polaire(ri, 60 * i + e), polaire(r, 60 * i + d), polaire(r, 60 * i + 30), polaire(r, 60 * i + 60 - d), polaire(ri, 60 * i + 60 - e)]
    return six_pans(plat, hb, trou, fin) + extrusion(C, hb - .02, h, trous=[cercle(0, 0, trou, 12)], fin=fin)


# ================================================================== 3. caracteres en relief venus de fonderie
_G = {"0": [[(.15, 0), (0, .2), (0, .8), (.15, 1), (.45, 1), (.6, .8), (.6, .2), (.45, 0), (.15, 0)]], "1": [[(.08, .78), (.32, 1), (.32, 0)]], "2": [[(0, .8), (.14, 1), (.46, 1), (.6, .8), (.58, .58), (0, 0), (.62, 0)]],
      "3": [[(0, .88), (.16, 1), (.44, 1), (.58, .82), (.56, .62), (.3, .53), (.58, .42), (.6, .18), (.44, 0), (.14, 0), (0, .13)]], "4": [[(.46, 0), (.46, 1), (0, .3), (.64, .3)]],
      "5": [[(.56, 1), (.06, 1), (.02, .55), (.42, .62), (.6, .42), (.58, .16), (.42, 0), (.12, 0), (0, .12)]], "6": [[(.54, .94), (.32, 1), (.08, .76), (0, .3), (.14, 0), (.46, 0), (.6, .2), (.56, .44), (.36, .56), (.03, .42)]],
      "8": [[(.3, .54), (.04, .68), (.06, .9), (.3, 1), (.54, .9), (.56, .68), (.3, .54), (0, .34), (.04, .1), (.3, 0), (.56, .1), (.6, .34), (.3, .54)]],
      "S": [[(.58, .84), (.44, 1), (.14, 1), (0, .8), (.1, .58), (.5, .44), (.6, .2), (.46, 0), (.14, 0), (0, .16)]], "U": [[(0, 1), (0, .2), (.15, 0), (.45, 0), (.6, .2), (.6, 1)]], "-": [[(.1, .5), (.5, .5)]], " ": []}


def relief(texte, l, h, pose, trait=.028, e=.020, ferme=False, fin="train_blanc", bas=-.014):
    """Texte en relief : chaque trait est une arete a section triangulaire. pose(x, y, z) : x le long de la ligne (0 a l), y vers le haut des lettres (0 a h), z hors de la surface -> point du repere T."""
    pas = l / len(texte); lc = min(pas * .72, h * .62); V, F, UV = [], [], []
    for i, c in enumerate(texte):
        for T in _G[c]:
            Q = np.array([(i * pas + x / .6 * lc, y * h) for x, y in T]); m = len(Q); D = np.diff(Q, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; boucle = np.allclose(Q[0], Q[-1]); o = len(V)
            for k in range(m):
                d0 = D[k - 1] if k else (D[-1] if boucle else D[0]); d1 = D[k] if k < m - 1 else (D[0] if boucle else D[-1]); n0, n1 = np.array([-d0[1], d0[0]]), np.array([-d1[1], d1[0]]); b = n0 + n1; b = b / max(np.linalg.norm(b), 1e-9); b = b / max(.62, abs(b @ n0)) * trait / 2
                V += [(*(Q[k] + b), bas), (*Q[k], e), (*(Q[k] - b), bas)]
            for k in range(m - 1):
                a, b = o + 3 * k, o + 3 * (k + 1)
                for q, dec in (((a, a + 1, b + 1, b), 0.0), ((a + 1, a + 2, b + 2, b + 1), 0.0)) + ((((a + 2, a, b, b + 2), 40.0),) if ferme else ()): F.append(q); UV.append([(V[j][0] + dec, V[j][1]) for j in q])
            if not boucle:
                for a, q in ((o, (o, o + 2, o + 1)), (o + 3 * (m - 1), (o + 3 * m - 3, o + 3 * m - 2, o + 3 * m - 1))): F.append(q); UV.append([(80 + V[a][0] + .1 * t, V[a][1] + V[j][2]) for t, j in zip((0, .5, 1), q)])
    return Piece().ajoute([pose(*q) for q in V], F, UV, fin)


def marquages():
    """Reperes de fonderie communs a toutes les pieces de la serie (les numeros propres a la piece photographiee ne sont pas repris)."""
    ro = 1.05

    def oblong(x0, y0): return lambda x, y, z: (x0 + x, Y0 + (y0 + y - Y0) * (1 + z / ro), Z0 + math.sqrt(ro * ro - (y0 + y - Y0) ** 2) * (1 + z / ro))
    # les numeros du pave de face, presque combles par la peinture sur le 960, sont un simple voile : patine.numeros_pave [P]
    return relief("SU4624 342", .89, .095, oblong(-2.02, 27.515 + DY), .022, .016) + relief("22566-000-00", .89, .095, oblong(-2.02, 27.385 + DY), .022, .016)


# ================================================================== 4. bagues creme et mastic
def bague_creme(y, h, g, n=40, creux=None):
    """Cordon de mastic creme lisse au doigt : il suit la surface moulee, a peine saillant, bords irreguliers. creux = (angle, ecart, largeur) : descente locale."""
    coin = lambda k, q: math.degrees(math.atan2(1.86, np.interp(y, BANDE["y"], BANDE[k][q]) + float(_avance(np.array([y]))[0])))
    f = champ_corps(perce=False); T = sorted(set(round(float(v), 2) for v in list(np.arange(n) * 360 / n) + [s * (coin(k, q) + e) % 360 for s, k in ((1, "g"), (-1, "d")) for q in (0, 1) for e in (-2, 0, 2)])); m = len(T); t = np.radians(T); c = y + np.zeros(m)
    if creux:
        d = (np.array(T) - creux[0] + 180) % 360 - 180; c = c + creux[1] * np.exp(-(d / creux[2]) ** 2)
    y0 = c - h / 2 + .010 * np.sin(5 * t + g) + .007 * np.sin(9 * t + 2.3 * g); y1 = c + h / 2 + .010 * np.sin(4 * t + 1.9 * g) + .007 * np.sin(8 * t + .7 * g)
    N = [(y0, -.06), (y0 + .02, .032), (y1 - .02, .032), (y1, -.06)]; S = np.arange(1.60, 3.0, .02); V = []
    for yy, e in N:
        P = np.stack([(np.sin(t)[:, None] * S).ravel(), np.repeat(yy, len(S)), (np.cos(t)[:, None] * S).ravel()], 1); d = f(P).reshape(m, -1); k = np.argmax(d > 0, axis=1); i = np.arange(m); a, b = d[i, k - 1], d[i, k]; r = S[k - 1] - a / (b - a) * .02 + e
        V.append(np.stack([np.sin(t) * r, yy, np.cos(t) * r], 1))
    V = np.stack(V, 1).reshape(-1, 3); F, UV = [], []; H = (0, .10, h + .06, h + .16, 2 * h + .16); nk = len(N)
    for i in range(m):
        j = (i + 1) % m; dec = 0.0 if T[i] < 180 else 30.0; u0 = math.radians(T[i]) * 1.87; u1 = math.radians(T[j] if j else 360.0) * 1.87
        for k in range(nk):
            q = (k + 1) % nk; F.append((i * nk + k, j * nk + k, j * nk + q, i * nk + q)); UV.append([(u0 + dec, H[k]), (u1 + dec, H[k]), (u1 + dec, H[k + 1]), (u0 + dec, H[k + 1])])
    p = Piece().ajoute(V, F, UV, "mastic_creme"); return p


def bagues(): return bague_creme(24.31, .38, .4, creux=(300, -.08, 20)) + bague_creme(19.45, .36, 2.1)


def mastic():
    """Mastic noir : cordon ecrase autour de l'axe chrome contre la grande oreille, avec sa coulure dessous [P] ; bourrelets autour des ecrous des boulons creux [C]."""
    f = union(tourne([(-1.70, 0), (-1.70, .70), (-1.58, .755), (-1.47, .72), (-1.37, .60), (-1.35, 0)], repere((0, YA, ZA), UX, UY)), boudin([(-1.50, YA - .52, ZA - .10), (-1.24, YA - .565, ZA - .16), (-1.04, YA - .565, ZA - .19), (-.91, YA - .53, ZA - .20)], [.17, .155, .14, .085]), r=.10)
    f = moins(bosse(f, .030, 7.0, 1.3), cylindre((-3, YA, ZA), (2, YA, ZA), K.AXE_CHROME["r"] - .03, 0)); f = inter(f, plan((-1.63, 0, 0), (-1, 0, 0)))
    o = fondues(fonderie(f, (-1.75, YA - 1.0, ZA - .95), (-.55, YA + .95, ZA + .95), "mastic_axe", 560, "mastic_noir", .04, vif=.006), 70)
    p = bavure(repere(P_ARRET, U_ARRET, UX), .20, .355, .06, .7, a=.16) + bavure(repere((X_ARRET, Y_ARRET, SIEGES[1][0]), UZ, UY), .24, .335, .05, 2.2, a=.04)
    for s in (1, -1): p = p + bavure(repere((s * X_ARRET, Y_ARRET, SIEGES[s][1]), (0, 0, -1), UY), .24, .40, .08, 1.1 + s, a=.12)
    for k, (_, y, z) in enumerate(K.BRAS_GALET_T):
        p = p + bavure(repere((-X_BRAS, y, z), (-1, 0, 0), UY), .22, .37, .10, 3.1 * k + 4, n=14, a=.13, bas=-.04)
    # filet qui bouche le jour entre le patin du corps et le bord avant du bras, face gauche seulement : .07 de large, il se perd sous le boulon du bas [P] N330KT, N960DH [V] film de 2025 ; rien a droite (lksn93)
    for k, (_, y, z) in enumerate(K.BRAS_GALET_T):                                                                                      # a gauche les tetes sont noyees sous un dome de mastic, de .65 de diametre [P] N330KT, N960DH [V]
        q = revolution([(-.02, 0), (-.02, .330), (.16, .326), (.243, .285), (.290, .13), (.297, 0)], 22, "mastic_noir", seuil=80); t = np.arctan2(q.v[:, 1], q.v[:, 0]); q.v[:, :2] *= (1 + .018 * np.sin(2 * t + 2.3 * k) + .012 * np.sin(3 * t + k))[:, None]; p = p + q.T(repere((X_BRAS, y, z), UX, UY))
    c = adouci([(16.74, -2.150), (16.44, -2.150), (16.08, -2.330), (16.06, -2.430), (16.18, -2.500), (16.50, -2.400), (16.66, -2.300)], [0, .04, .05, .03, 0, 0, 0], 60)                  # le mastic remplit le coin entre le filet et le boulon du bas [V]
    p = p + bloc(c, X_BRAS - .05, X_BRAS + .060, .035, "mastic_noir").T(PYZ)
    p = p + balaye([(.555, 18.13, -2.165), (.555, 17.93, -2.108), (.555, 17.2, -2.112), (.555, 16.62, -2.112), (.555, 16.45, -2.128), (.555, 16.32, -2.186), (.555, 16.18, -2.258), (.555, 16.05, -2.325)], [.028] + [.036] * 5 + [.033, .015], 6, "mastic_noir", aplat=(2.75, 1.0, (1, 0, 0)))
    return reunit("CORPS_MASTIC", o, p, lisse=75.0)


# ================================================================== 5. axe chrome
def axe_chrome():
    """Axe creux qui traverse les deux oreilles et porte l'oeil de la tige du verin ; rondelle creme, rondelle frein et ecrou a encoches cote droit."""
    r = K.AXE_CHROME["r"]; x0 = X_OREILLE_D[0]

    def q(P, n, fin, **k): return revx(P, YA, ZA, n, fin, **k)
    p = q([(-4.80, 0), (-4.80, .38), (-4.76, .42), (-4.36, .42), (-4.36, r), (1.37, r), (1.41, r - .04), (1.41, .33), (1.37, .29), (.60, .29), (.60, 0)], 30, "chrome", fins=["acier_nu"] * 4 + ["chrome", "acier_nu", "acier_nu", "acier_sombre", "acier_sombre", "acier_sombre"])
    p = p + q([(x0 - .28, 0), (x0 - .28, .87), (x0 - .20, .97), (x0, .97), (x0, 0)], 32, "mastic_creme")               # rondelle creme, chanfreinee vers l'oeil
    p = p + q([(-3.284, 0), (-3.284, .64), (x0 - .26, .64), (x0 - .26, 0)], 24, "acier_sombre")                      # entretoises contre la bague interieure de la rotule
    p = p + q([(-4.42, 0), (-4.42, .64), (-4.314, .64), (-4.314, 0)], 24, "acier_sombre")
    p = p + q([(-4.54, 0), (-4.54, .81), (-4.51, .84), (-4.41, .84), (-4.41, 0)], 32, "visserie")            # rondelle frein
    M = repere((-4.53, YA, ZA), (-1, 0, 0), UZ); C = []; re, rf = .675, .59; d, e = math.degrees(math.asin(.085 / re)), math.degrees(math.asin(.085 / rf))      # x local vers l'avant : une encoche visible de face [P]
    for i in range(4): C += [polaire(rf, 90 * i - e), polaire(rf, 90 * i + e)] + [polaire(re, 90 * i + d + (90 - 2 * d) * k / 5) for k in range(6)]
    p = p + bloc(C, 0, .21, .025, "or_verin", trous=[cercle(0, 0, .40, 14)]).T(M)
    # languette relevee de la rondelle frein, au-dessus de l'ecrou [P]
    p = p + boite((-.075, .075), (0, .17), (-.022, .022), "visserie", .012).T(repere((-4.475, YA + .81, ZA + .10), (-1, .12, 0), UZ))
    return p + boite((-.07, .06), (0, .17), (-.022, .022), "visserie", .012).T(repere((-4.485, YA + .955, ZA + .11), (-.86, .5, .12), (0, .15, 1)))


def arret_axe():
    """Boulon a tete ronde creuse, plante dans la petite oreille : il arrete l'axe chrome."""
    n = "acier_phosphate"; p = rond(-.012, .042, .31, 18, n)
    p = p + revolution([(-.62, 0), (-.62, .12), (.03, .12), (.03, .28), (.26, .28), (.30, .24), (.30, .115), (.21, .10), (.21, 0)], 18, n, fins=[n] * 6 + ["acier_nu"] * 2)
    return p.T(repere(P_ARRET, U_ARRET, UX))


# ================================================================== 6. tourillons
def tourillon(s):
    """Axe creux d'acier qui tourne dans la rotule de l'attache, bague d'usure, boulon creux qui l'arrete dans le bras."""
    M = repere((0, Y0, Z0), (s, 0, 0), UY); av, ar = SIEGES[s]; blanc = "train_blanc" if s > 0 else "mastic_creme"
    p = revolution([(3.40, .36), (3.40, .52), (7.35, .52), (7.40, .47), (7.40, .36)], 26, "acier_nu", ferme=True, fins=["acier_nu"] * 4 + ["acier_sombre"]).T(M)
    re = .925 if s < 0 else .80; p = p + revolution([(5.962, .56), (5.962, re), (6.075, re), (6.10, re - .025), (6.10, .56)], 28, "bronze", ferme=True).T(M)
    if s < 0:                                                                                                                          # rondelle creme a plat devant, cote droit [C]
        p = p + revz([(av - .01, .175), (av - .01, .385), (av + .08, .38), (av + .08, .175)], s * X_ARRET, Y_ARRET, 24, "mastic_creme", ferme=True)
    r = .275 if s > 0 else .21; h = .07 if s > 0 else .10                                                                              # tete ronde devant, ecrou rond derriere, perce de part en part
    return p + revz([(ar - .13, .155), (ar - .13, .245), (ar - .10, .275), (ar + .01, .275), (ar + .01, .185), (av - .02, .185), (av - .02, r), (av + h - .03, r), (av + h, r - .03), (av + h, .155)], s * X_ARRET, Y_ARRET, 16, "acier_nu", ferme=True, fins=[blanc] * 4 + ["acier_nu"] + [blanc] * 4 + ["acier_sombre"])


# ================================================================== 7. butees de braquage
def _butee(s):
    """Equerre d'acier qui coiffe la corne [P] : flanc de contact perce d'un trou profond et sombre (7b222a), face avant et son chanfrein peints en rouge."""
    c = adouci([_corne(a, b, s) for a, b in ((2.72, .02), (3.11, .02), (3.172, .082), (3.172, .28), (3.02, .28), (3.02, .225), (2.72, .225))], .012, 95); z, x = _corne(R_VIS, .02, s)
    p = bloc(c, *Y_BUTEE, .015, "acier_nu", bas=.015).T(PXZ); le_long = (np.abs(p.v[:, 0]) - .278) * .469 + (p.v[:, 2] + .148) * .883
    p.m = ["rouge_vif" if min(le_long[i] for i in f) > 3.0 and np.ptp(p.v[list(f), 1]) > .001 else m for f, m in zip(p.f, p.m)]                                          # la tranche exterieure aussi : bande rouge des vues de cote [P] N330KT [V] film de 2025
    b, t = objet(p.T(K.T2H), "butee"), objet(revolution([(-.2, 0), (-.2, .095), (.19, .095), (.19, 0)], 14, fins=["joint_brun", "joint_brun", "interieur_noir"]).T(K.T2H @ repere((x, P_VIS[s][1], z), N_VIS[s], UY)), "trou"); booleen(b, [t]); jette(t); nettoie(b); deplie(b); return b


def butees():
    """Les deux equerres et leurs vis a tete basse, noyees dans un lamage du flanc exterieur."""
    p = Piece(); n = "acier_phosphate"
    for s in (1, -1): p = p + (extrusion(cercle(0, 0, .150, 20), -.02, .125, trous=[cercle(0, 0, .085, 6)], fin=n, fin_cote=n) + rond(-.2, .045, .10, 6, n)).T(repere(P_VIS[s], N_VIS[s], UY))
    return reunit("CORPS_BUTEES", _butee(1), _butee(-1), p)


def reperes():
    """Traces de peinture rouge sur la face de la nervure, a cote des grandes rondelles des boulons du phare [P] : taches minces, base noyee."""
    N = K.NERVURE_PHARE; x0, z = N["x"][0], N["z"][1]; M = repere((x0, 0, z), UZ, UX); p = Piece()
    for y, L in ((N["trous_y"][0], ((.036, .010, .022, .048, 9), (.066, -.004, .012, .015, 4), (.048, -.055, .010, .012, 4), (.086, -.015, .008, .011, 4), (.020, .078, .009, .010, 4))), (N["trous_y"][1], ((.026, .015, .018, .050, 9), (.060, -.010, .013, .012, 4), (.082, .045, .009, .010, 4)))):
        for k, (x, dy, a, b, n) in enumerate(L): p = p + extrusion([(x + a * (1 + .28 * math.sin(2.3 * i + k)) * math.cos(2 * math.pi * i / n + k), y + dy + b * (1 + .28 * math.sin(1.7 * i + 2 * k)) * math.sin(2 * math.pi * i / n + k)) for i in range(n)], -.02, .010, fin="rouge_vif", fin_cote="rouge_vif")
    return p.T(M)


# ================================================================== 8. joint et bague de la jupe
def joint_jupe():
    """Joint a levre dans la bouche de la jupe. De dehors en dedans, sur la photo de dessous (6prd11) : filet noir contre la paroi, face grise de 2,20 a 2,03, creux noir, puis la bride du collier [P]."""
    y, n = Y_BORD, "caoutchouc_noir"; return revy([(y + .022, 2.262), (y + .110, 2.222), (y + .062, 2.196), (y + .052, 2.040), (y + .140, 2.005), (y + .140, 1.945), (y + .328, 1.945), (y + .328, 2.262)], 42, n, ferme=True, fins=[n, n, "joint_brun"] + [n] * 5)


def bague_bronze():
    """Bague a collerette ou tourne le tube : cinq rainures de graisse dans l'alesage [C]."""
    ri, c = 1.362, []
    for i in range(5): c += [polaire(r, 72 * i + a) for r, a in ((ri, 0), (ri + .05, .5), (ri + .05, 6.0), (ri, 6.5))] + [polaire(ri, 72 * i + 6.5 + 65.5 * k / 6) for k in range(1, 6)]
    p = extrusion(cercle(0, 0, 1.850, 40), 14.98, 16.55, trous=[c], fin="bronze", fin_cote="bronze").T(AXEY)
    return p + revy([(14.77, 1.43), (14.77, 1.83), (14.81, 1.862), (15.00, 1.862), (15.00, 1.43)], 40, "bronze", ferme=True, fins=["joint_brun"] + ["bronze"] * 4)


# ================================================================== 9. bras arriere et galet des trappes
X_BRAS, R_RETOUR = .66, .72; YG, ZG = K.GALET_T[1:]; _E = (0.0, -.522, .853)                                                                     # normale a la face avant du bas du bras, vers l'avant et le bas
X_PIED, X_BOSSE, R_BOSSE = 1.56, 1.655, .40       # flanc gauche du pied, puis bossage rond autour de l'axe : le blanc s'arrete a .06 du galet, sans entretoise [P] 6prd11 ; plus mince que le galet, le bossage ne peut pas toucher la came
MOEIL = repere((0, YG, ZG), _E, UX)                                                                                               # repere de l'oeil : x = X, y = de l'oeil vers le haut du bras, z = _E
# contour de cote (Y, Z) et rayon de chaque coin : releve sur l'image a 1086,5 s du film de 2025 (camera affine, ecarts de 1 a 12 px pour 119 px/in) [V]. Devant, une face droite puis un seul grand arc de .9 sous le boulon ; derriere, une courbe tres douce ; pied arrondi, cache par le galet
CONTOUR_BRAS = [((18.16, -2.21), .05), ((17.93, -2.14), .05), ((16.43, -2.16), .08), ((15.88, -2.44), .08), ((15.99, -2.80), .30), ((15.99, -3.32), .90), ((13.701, -4.723), .37), ((14.181, -5.507), .37), ((14.60, -5.255), 1.2), ((15.72, -4.87), 2.0), ((18.17, -3.45), .10), ((18.30, -3.13), .10), ((18.30, -2.50), .10)]


def _oe(x, y, z): return tuple((MOEIL @ np.array([x, y, z, 1.0]))[:3])
def _od(x, y, z): return tuple(MOEIL[:3, :3] @ np.array([x, y, z], float))


def champ_bras():
    """Contour de cote sur toute la largeur du retour, coupe par la forme vue de face : flanc gauche, grand conge et retour vers l'oeil du galet."""
    f = prisme(adouci([p for p, _ in CONTOUR_BRAS], [r for _, r in CONTOUR_BRAS], 6), PYZ, -X_BRAS, X_PIED, .055)
    c = X_BRAS + R_RETOUR; g = [(3, -2), (3, .44)] + [(c - R_RETOUR * math.sin(math.radians(t)), .44 + R_RETOUR - R_RETOUR * math.cos(math.radians(t))) for t in range(0, 91, 6)] + [(X_BRAS, 7), (-3, 7), (-3, -2)]
    f = union(inter(f, prisme(g, MOEIL, -4, 4, 0), r=.055), cylindre((1.4, YG, ZG), (X_BOSSE, YG, ZG), R_BOSSE, .03), r=.03)
    f = moins(union(f, cylindre(_oe(-.12, .05, .2), _oe(-.12, .05, .50), .25, .02), r=.05), cylindre(_oe(-.12, .05, -.42), _oe(-.12, .05, -1.2), .27, 0), r=.03)          # portees planes de la tete et de l'ecrou qui bloquent l'axe
    # fourche avant qui chevauche le patin de la fonderie
    f = moins(f, prisme(adouci([(15.60, -1.5), (15.60, -3.12), (18.9, -3.12), (18.9, -1.5)], .05), PYZ, -.445, .445, .16))
    # poche arriere : ouverte en haut et derriere, fond parallele a la face avant, bout en demi-cercle
    poche = prisme(adouci([(18.9, -3.34), (16.45, -3.34), (15.95, -3.62), (14.9, -4.28), (13.5, -6.2), (18.9, -6.2)], [0, .5, .5, 0, 0, 0], 8), PYZ, -.52, .52, .12)
    return moins(f, inter(poche, union(plan((0, 15.98, 0), (0, -1, 0)), cylindre((0, 15.98, -7), (0, 15.98, -2), .52, 0))))


def bras_galet():
    f = moins(champ_bras(), *[cylindre((-1, y, z), (1, y, z), .155, 0) for _, y, z in K.BRAS_GALET_T], cylindre((-1, YG, ZG), (2, YG, ZG), .20, 0))
    dedans = inter(cylindre((-.47, 17, -2.6), (.47, 17, -2.6), 1.9, 0), plan((0, 0, -3.02), (0, 0, -1)))
    o = fonderie(f, (-.72, 13.6, -5.6), (X_BOSSE + .09, 18.5, -2.0), "CORPS_BRAS_GALET", 2100, pas=.035, zones=[(dedans, "primaire_vert"), (cylindre((-1, YG, ZG), (2, YG, ZG), .21, 0), "primaire_vert")], vif=.015)
    return plates(o, 62)


def boulons_galet():
    """Deux boulons transversaux qui tiennent le bras sur le patin, et le boulon goupille qui bloque l'axe du galet."""
    n, v = "acier_phosphate", "visserie"; p = Piece(); ron = rond(-.012, .048, .30, 18, n)
    for k, (_, y, z) in enumerate(K.BRAS_GALET_T):
        G = repere((X_BRAS, y, z), UX, UY) @ rot("Z", 17 + 23 * k); D = repere((-X_BRAS, y, z), (-1, 0, 0), UY) @ rot("Z", 8 + 31 * k)
        p = p + (six_pans(.50, .20, fin=n, z0=.043) + revolution([(-2 * X_BRAS - .43, 0), (-2 * X_BRAS - .43, .115), (-2 * X_BRAS - .40, .148), (.06, .148), (.06, 0)], 10, n)).T(G) + (ron + six_pans(.50, .29, fin=n, z0=.043)).T(D)
    # boulon de l'axe : tete derriere en haut, ecrou a creneaux et goupille devant en bas [C]
    A = MOEIL @ tra(-.12, .05, .50) @ rot("Z", 10); B = MOEIL @ tra(-.12, .05, -.42) @ rot("X", 180) @ rot("X", -9.6) @ rot("Z", 22); r2 = rond(-.012, .035, .219, 16, n)
    p = p + (r2 + crenele(.375, .27, .095, n).T(tra(0, 0, .035)) + revolution([(-.6, 0), (-.6, .095), (.36, .095), (.385, .07), (.385, 0)], 10, n)).T(A) + (r2 + six_pans(.375, .14, fin=n, z0=.033)).T(B)
    g = balaye([(-.23, 0, .245), (.19, 0, .245), (.235, .0, .28), (.225, .0, .36), (.15, .0, .41), (-.05, .0, .415)], .022, 6, v) + balaye([(.17, .0, .235), (.215, .0, .215), (.235, .0, .16), (.232, .0, .055)], .021, 6, v)
    return p + (g + revolution([(-.022, .018), (-.022, .056), (.022, .056), (.022, .018)], 8, v, ferme=True).T(tra(-.262, 0, .245) @ rot("X", 90))).T(A)


def galet():
    """Galet en tonneau qui pousse les bras de came de l'arbre des trappes ; large tete d'axe claire au bout. Long de .57 et de rayon .445, tete de rayon .30 qui sort de .13, simple trace brune au milieu : 6prd11, a l'echelle de la jambe [P], et vue de gauche [V]."""
    x, R, h, n = K.GALET_T[0], R_GALET, .285, "caoutchouc_noir"
    p = revx([(x - h, .22), (x - h, .362), (x - h + .022, .388), (x - .15, .428), (x - .009, R), (x - .006, R - .005), (x + .006, R - .005), (x + .009, R), (x + .15, .428), (x + h - .022, .388), (x + h, .362), (x + h, .22)], YG, ZG, 30, n, ferme=True, fins=[n] * 4 + ["joint_brun"] * 3 + [n] * 5)
    p = p + revx([(-.61, 0), (-.61, .19), (x + h + .006, .19), (x + h + .006, .290), (x + h + .020, .300), (x + h + .108, .300), (x + h + .130, .278), (x + h + .130, 0)], YG, ZG, 24, "acier_nu", fins=["acier_sombre"] * 2 + ["teflon"] * 5)
    return p + revx([(X_BOSSE - .02, .195), (X_BOSSE - .02, .27), (x - h + .005, .27), (x - h + .005, .195)], YG, ZG, 18, "acier_phosphate", ferme=True)      # bague mince et sombre entre le pied et le galet, a peine visible [P]


R_GALET = .445                                    # 124 px de haut sur 6prd11, contre 136 pour .49 [P]


def valve():
    """Raccord rouge visse dans la paroi arriere de la jupe, sous le bras : embase six pans, corps rond court et embout gris fonce, dirige vers le bas de la jambe. Sur le film de 2025 : .51 du bossage au dos, embase .20 x .40, corps .31 x .37, embout de .20 et long de .19 [V]."""
    x, z = -.03, -Z_VALVE; M = repere((x, Y_VALVE, z), (0, 0, -1), UY); rg = "rouge_vif"; g = "gris_boitier"
    p = (six_pans(.40, .19, fin=rg, z0=-.02).T(rot("Z", 30)) + revolution([(.15, 0), (.15, .150), (.185, .165), (.215, .150), (.225, .130), (.34, .130), (.34, 0)], 12, rg)).T(M)
    b = revolution([(-.170, 0), (-.160, .055), (-.128, .105), (-.075, .143), (0, .157), (.10, .157), (.165, .150), (.192, .128), (.192, 0)], 14, rg, seuil=50)       # corps rond, d'axe parallele a la jambe
    b = b + revolution([(.180, 0), (.180, .098), (.285, .100), (.300, .082), (.322, .082), (.337, .097), (.372, .097), (.385, .080), (.385, 0)], 10, g, fins=[g] * 7 + ["interieur_noir"])
    return p + b.T(repere((x, Y_VALVE, z - .353), (0, -1, 0), UX))


# ================================================================== 10. plaques collees au dos du fut
def _tole(Q, ny, e=.022, bord=.012):
    """Plaque mince collee sur le fut, avec les memes facettes que l'etiquette posee dessus : l'image ne s'enfonce nulle part."""
    f = champ_corps(perce=False); l, h = Q["l"] - .006, Q["h"] - .006; nx = max(2, round(Q["l"] / .28)); X = (np.arange(nx + 1) / nx - .5) * l; Y = Q["y"] + (np.arange(ny + 1) / ny - .5) * h; S = np.arange(-3.0, -.6, .01); R = K.R_CORPS
    Z = np.zeros((ny + 1, nx + 1))
    for j, y in enumerate(Y):
        P = np.stack([np.repeat(X, len(S)), np.full(len(S) * (nx + 1), y), np.tile(S, nx + 1)], 1); d = f(P).reshape(nx + 1, -1); k = np.argmax(d < 0, axis=1); i = np.arange(nx + 1); Z[j] = S[k - 1] + d[i, k - 1] / (d[i, k - 1] - d[i, k]) * .01
    Z = Z - e / np.sqrt(np.maximum(1 - (X / (R + .01)) ** 2, .05)); g = bord / (X[1] - X[0]); Z[:, 0] += (Z[:, 0] - Z[:, 1]) * g; Z[:, -1] += (Z[:, -1] - Z[:, -2]) * g; X = X.copy(); X[0] -= bord; X[-1] += bord; Y = Y.copy(); Y[0] -= bord; Y[-1] += bord
    m = (nx + 1) * (ny + 1); V = [(X[i], Y[j], Z[j, i]) for j in range(ny + 1) for i in range(nx + 1)]; V += [(x, y, z + .045) for x, y, z in V]; I = lambda i, j: j * (nx + 1) + i; F, UV = [], []
    for j in range(ny):
        for i in range(nx):
            q = (I(i, j), I(i, j + 1), I(i + 1, j + 1), I(i + 1, j)); F.append(q); UV.append([(-V[t][0], V[t][1]) for t in q]); q = tuple(t + m for t in q[::-1]); F.append(q); UV.append([(V[t][0] + 10, V[t][1]) for t in q])
    T = [I(i, 0) for i in range(nx + 1)] + [I(nx, j) for j in range(1, ny + 1)] + [I(i, ny) for i in range(nx - 1, -1, -1)] + [I(0, j) for j in range(ny - 1, 0, -1)]; arc = 0.0
    for a, b in zip(T, T[1:] + T[:1]):
        l_ = math.dist(V[a], V[b]); F.append((a, b, b + m, a + m)); UV.append([(20 + arc, 0), (20 + arc + l_, 0), (20 + arc + l_, .045), (20 + arc, .045)]); arc += l_
    return Piece().ajoute(V, F, UV, "plaque_grise")


def plaques():
    a, b = _tole(PLAQUE_H, 3), _tole(PLAQUE_B, 1); b.m = ["joint_brun"] * len(b.m); return a + b


# ================================================================== etiquettes et liste des pieces
PLAQUE_H = dict(y=26.28, l=3.02, h=1.78); PLAQUE_B = dict(y=21.22, l=2.84, h=2.66)      # largeurs de corde ; la plaque epouse le fut
DECORS = [
    dict(nom="corps_amortisseur", sur="CORPS_PLAQUES", o=K.t(0, PLAQUE_H["y"], -K.R_CORPS), n=K.dt(0, 0, -1), x=K.dt(-1, 0, 0), l=PLAQUE_H["l"], h=PLAQUE_H["h"], rug=.36, met=.6, libelle="Plaque métallique : consignes de remplissage et de gonflage de l'amortisseur", ref="[C]"),
    dict(nom="corps_identification", sur="CORPS_PLAQUES", o=K.t(0, PLAQUE_B["y"], -K.R_CORPS), n=K.dt(0, 0, -1), x=K.dt(-1, 0, 0), l=PLAQUE_B["l"], h=PLAQUE_B["h"], libelle="Étiquette d'identification de l'atterrisseur ; la bande jaune indique un fluide à base minérale", ref="[P] [C]"),
]


def _ecl(X=0, Y=0, Z=0): return tuple(round(v, 3) for v in K.dt(X, Y, Z))


def pieces():
    def d(p, nom, libelle, ref, ecl=(0, 0, 0), lisse=50.0, **k): return dict(p=objet(net(p).T(K.T2H), nom, angle=lisse) if isinstance(p, Piece) else p, nom=nom, os_="JAMBE", libelle=libelle, ref=ref, eclate=ecl, atlas="T", **k)
    return [
        d(fut(), "CORPS_FUT", "Corps de l'atterrisseur : la grosse pièce d'alliage léger qui porte toute la jambe", "[P] [C]", coupe=1, niv=5),
        d(marquages(), "CORPS_MARQUAGES", "Références en relief, venues de fonderie", "[C]", niv=1, ouvert=1, densite=4.0),                       # ouvert : la base des lettres est noyee dans la fonderie
        d(bagues(), "CORPS_BAGUES", "Deux cordons de mastic crème qui encadrent le manchon des oreilles", "[P]", lisse=75.0, niv=2),
        d(mastic(), "CORPS_MASTIC", "Mastic d'étanchéité noir autour de l'axe chromé et des écrous", "[P] [C]", niv=2),
        d(axe_chrome(), "CORPS_AXE_CHROME", "Axe chromé où s'accroche la tige du vérin de rentrée, avec ses rondelles et son écrou", "[P]", _ecl(X=-8), densite=1.2, niv=5),
        d(arret_axe(), "CORPS_ARRET_AXE", "Boulon qui empêche l'axe chromé de tourner", "[P] [C]", _ecl(Z=4), densite=1.2, niv=1),
        d(tourillon(1), "CORPS_TOURILLON_G", "Axe creux gauche : la jambe pivote dessus quand elle rentre", "[C] [E]", _ecl(X=5), niv=3),
        d(tourillon(-1), "CORPS_TOURILLON_D", "Axe creux droit : la jambe pivote dessus quand elle rentre", "[C] [E]", _ecl(X=-5), niv=3),
        d(butees(), "CORPS_BUTEES", "Butées de braquage en acier : l'index du collier tournant vient les toucher à 28 degrés", "[P]", _ecl(Z=4), densite=1.3, niv=3),
        d(reperes(), "CORPS_REPERES", "Traces de peinture rouge laissées en marquant les boulons du phare", "[P]", densite=1.3, niv=1),
        d(joint_jupe(), "CORPS_JOINT_JUPE", "Joint à lèvre qui ferme le bas du corps", "[P] [C]", _ecl(Y=-1.2), niv=3),
        d(bague_bronze(), "CORPS_BAGUE_BRONZE", "Bague en bronze où tourne le tube de direction", "[C]", _ecl(Y=-2.4), coupe=1, niv=2),
        d(bras_galet(), "CORPS_BRAS_GALET", "Bras arrière qui porte le galet de commande des trappes", "[P] [C]", _ecl(Z=-5), densite=1.1, coupe=1, niv=4),
        d(boulons_galet(), "CORPS_BOULONS_GALET", "Boulons du bras arrière et de l'axe du galet", "[P] [C]", _ecl(X=2.5, Z=-5), niv=2),
        d(galet(), "CORPS_GALET", "Galet qui ouvre et ferme les trappes en poussant leur arbre", "[P] [C]", _ecl(X=3, Z=-5), densite=1.3, niv=4),
        d(plaques(), "CORPS_PLAQUES", "Plaque métallique et étiquette collées derrière le fût", "[P] [C]", niv=3),
        d(valve(), "CORPS_VALVE", "Raccord rouge du bas du corps", "[P] [C]", _ecl(Y=-1.5, Z=-3), densite=1.2, niv=2),
    ]

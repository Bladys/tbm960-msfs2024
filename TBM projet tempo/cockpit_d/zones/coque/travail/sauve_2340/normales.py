# -*- coding: utf-8 -*-
"""normales.py (Blender) : normales de coin calculees sur la reunion de toutes les pieces fixes, pour que deux nappes voisines (meme de noeuds differents) aient la meme lumiere au bord commun.
Chaque coin = moyenne (aire x angle) des faces qui touchent le meme point et dont la normale est a moins de `angle` de la sienne."""
import numpy as np
GARN = ("COQ_PAROI", "COQ_PLAFOND", "COQ_PIEDS", "COQ_PLANCHER", "COQ_CLOISON", "COQ_CASQUETTE", "COQ_CAPOT", "COQ_ARRIERE")      # garnitures : grands arrondis, 62 degres ; le reste (pieces) : 35 degres
def lit(o):
    me = o.data; nv, nl, nf = len(me.vertices), len(me.loops), len(me.polygons); v = np.zeros(nv * 3, np.float64); me.vertices.foreach_get("co", v); lv = np.zeros(nl, np.int32); me.loops.foreach_get("vertex_index", lv); s = np.zeros(nf, np.int32); me.polygons.foreach_get("loop_start", s); t = np.zeros(nf, np.int32); me.polygons.foreach_get("loop_total", t); return v.reshape(-1, 3), lv, s, t
def faces(v, lv, s, t):
    """normale (aire x 2) de chaque face et angle a chaque coin"""
    nl = len(lv); f = np.repeat(np.arange(len(s)), t); i = np.arange(nl); suiv = np.where(i + 1 < (s + t)[f], i + 1, s[f]); prec = np.where(i > s[f], i - 1, (s + t)[f] - 1); P = v[lv]; a, b = P[suiv] - P, P[prec] - P; c = P[s][f]; n = np.zeros((len(s), 3)); np.add.at(n, f, np.cross(P - c, P[suiv] - c)); la, lb = np.linalg.norm(a, axis=1), np.linalg.norm(b, axis=1); cs = (a * b).sum(1) / np.maximum(la * lb, 1e-15); return n, np.arccos(np.clip(cs, -1, 1)), f
def pose(objs, pas=4e-5, seuils=None, separe=()):
    """objs : objets a l'identite. separe : prefixes de noeuds mobiles, calcules seuls"""
    G = {}
    for o in objs: G.setdefault(o.name.split("__")[0] if o.name.startswith(tuple(separe)) else "", []).append(o)
    for L in G.values(): _groupe(L, pas, seuils or {})
def _groupe(objs, pas, seuils):
    V, N, A, F, SE, no = [], [], [], [], [], 0; nf = 0; par = []
    for o in objs:
        v, lv, s, t = lit(o); n, an, f = faces(v, lv, s, t); g = 62.0 if o.name.startswith(GARN) else 35.0; se = np.full(len(s), g); at = o.data.attributes.get("lisse")
        if at: q = np.zeros(len(s), np.float32); at.data.foreach_get("value", q); se = q.astype(float)
        V.append(v[lv]); N.append(n); A.append(an); F.append(f + nf); SE.append(se); par.append(len(lv)); nf += len(s)
    V, N, A, F, SE = np.concatenate(V), np.concatenate(N), np.concatenate(A), np.concatenate(F), np.concatenate(SE); ar = np.linalg.norm(N, axis=1); U = N / np.maximum(ar, 1e-15)[:, None]
    # points communs : grille au pas, avec rattrapage des points a cheval sur deux cases
    k = np.floor(V / pas + .5).astype(np.int64); _, r = np.unique(k, axis=0, return_inverse=True); r = r.ravel(); k2 = np.floor(V / pas).astype(np.int64); _, r2 = np.unique(k2, axis=0, return_inverse=True); r2 = r2.ravel(); nr = r.max() + 1
    m = np.arange(nr)      # union des deux decoupages
    for _ in range(4):
        b = np.full(r2.max() + 1, nr); np.minimum.at(b, r2, m[r]); q = np.full(nr, nr); np.minimum.at(q, r, b[r2]); m2 = np.minimum(m, q)
        if (m2 == m).all(): break
        m = m2
    r = m[r]; o_ = np.argsort(r, kind="stable"); rr = r[o_]; deb = np.flatnonzero(np.r_[True, rr[1:] != rr[:-1]]); fin = np.r_[deb[1:], len(rr)]; C = np.zeros_like(V); co = np.cos(np.radians(SE)); W = ar * A      # poids d'un coin : aire x angle... l'aire domine, les plans restent plans
    tail = fin - deb
    for T in np.unique(tail):
        d = deb[tail == T]; I = o_[d[:, None] + np.arange(T)[None]]; f = F[I]; u = U[f]; w = W_(ar[f], A[I]); cs = np.einsum("aik,ajk->aij", u, u); s = np.maximum(co[f][:, :, None], co[f][:, None, :]); ok = cs >= s; C[I] = np.einsum("aij,aj,ajk->aik", ok.astype(float), w, u)
    z = (np.abs(V[:, 0]) < 2e-6) & (np.abs(C[:, 0]) < .20 * np.linalg.norm(C, axis=1)); C[z, 0] = 0
    l = np.linalg.norm(C, axis=1); C = np.where((l > 1e-15)[:, None], C / np.maximum(l, 1e-15)[:, None], U[F]); i = 0
    for o, n in zip(objs, par): o.data.normals_split_custom_set(C[i:i + n].astype(np.float32)); i += n
def W_(a, an): return np.sqrt(np.maximum(a, 0)) * an      # racine de l'aire : entre l'egalite des faces et le poids plein

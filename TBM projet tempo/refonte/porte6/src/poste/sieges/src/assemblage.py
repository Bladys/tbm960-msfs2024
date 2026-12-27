# -*- coding: utf-8 -*-
"""assemblage.py (dans Blender) : rassemble cuir (basses.npz) et quincaillerie (quincaillerie.py) en noeuds, normales, ilots uniques, rangement 4096, miroir du siege droit.

Tout est decrit dans S (mm) pour le siege gauche ; vers_H() met en pouces. Un Lot = des faces qui partagent un modele d'ilots : deux exemplaires d'une meme piece montrent les memes pixels."""
import json, math, os, sys
sys.dont_write_bytecode = True
Z = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/"; SOC = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"
for p in (SOC, Z + "src"):
    if p not in sys.path: sys.path.insert(0, p)
import bpy
import numpy as np
from mathutils import Matrix
from atelier import *
import pieces as P, repere as R
AXE_X = 12.3; INM = 25.4


def vers_H(V, cote=1):
    """S (mm) -> H (pouces). cote = -1 : siege droit, en miroir."""
    V = np.asarray(V, float); H = V / INM + np.array([AXE_X, 0, -140.0]); return H * np.array([cote, 1, 1])


def cadre_S(o, x, y=None, z=None):
    """Matrice locale (mm) -> S d'origine o, d'axe z donne ; x approche."""
    z = np.asarray(z, float); z = z / np.linalg.norm(z); x = np.asarray(x, float); x = x - (x @ z) * z; x = x / np.linalg.norm(x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, o; return M


def ilots_piece(p):
    """Numero d'ilot de chaque face d'une geo.Piece (connexite dans la texture)."""
    par = {}
    def racine(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for f, u in zip(p.f, p.uv):
        k = [(i, round(a, 3), round(b, 3)) for i, (a, b) in zip(f, u)]
        for q in k: par.setdefault(q, q)
        for q in k[1:]:
            a, b = racine(k[0]), racine(q)
            if a != b: par[b] = a
    r = {}; return [r.setdefault(racine((f[0], round(u[0][0], 3), round(u[0][1], 3))), len(r)) for f, u in zip(p.f, p.uv)]


_IL = {}


class Noeud:
    """Un noeud du jeu : lots de faces. pivot dans S (mm)."""

    def __init__(s, nom, pivot=(0, 0, 0), parent=None): s.nom, s.pivot, s.parent = nom, np.array(pivot, float), parent; s.lots = []

    def piece(s, p, M=None, cle=None, densite=1.0, angle=38.0):
        """Ajoute une geo.Piece locale (mm), posee par M dans S. cle : modele d'ilots (exemplaires identiques : meme cle)."""
        cle = cle or "%s_%d" % (s.nom, len(s.lots)); il = _IL.setdefault(cle, None)
        if il is None: _IL[cle] = il = ilots_piece(p)
        q = p.T(M) if M is not None else p; inv = M is not None and np.linalg.det(np.asarray(M)[:3, :3]) < 0; N = normales_pieces(q, angle); s.lots.append(dict(v=q.v, f=q.f, uv=q.uv, m=q.m, n=N, il=["%s#%d" % (cle, i) for i in il], d=[densite] * len(q.f))); return s

    def cuir(s, A, J, nom):
        v, f, n, uv, pan, dens = (A[nom + "|" + k] for k in ("v", "f", "n", "uv", "pan", "dens")); F = [[int(i) for i in g if i >= 0] for g in f]; s.lots.append(dict(v=v, f=F, uv=[u[:len(g)].tolist() for u, g in zip(uv, F)], m=["cuir:" + J[nom][p]["genre"] for p in pan], n=[x[:len(g)] for x, g in zip(n, F)], il=["cuir:" + J[nom][p]["ilot"] for p in pan], d=dens.tolist(), src=(nom, np.arange(len(F))))); return s


def normales_pieces(p, angle=38.0):
    """Normales par coin : moyenne ponderee par l'aire des faces voisines a moins de angle degres."""
    k = np.unique(np.round(p.v * 500).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); N, A = np.zeros((len(p.f), 3)), np.zeros(len(p.f)); W = {}
    for i, f in enumerate(p.f):
        q = p.v[list(f)]; c = np.zeros(3)
        for a in range(1, len(f) - 1): c += np.cross(q[a] - q[0], q[a + 1] - q[0])
        l = np.linalg.norm(c); A[i] = l / 2; N[i] = c / max(l, 1e-12)
        for a in f: W.setdefault(k[a], []).append(i)
    co = math.cos(math.radians(angle)); O = []
    for i, f in enumerate(p.f):
        r = np.zeros((len(f), 3))
        for j, a in enumerate(f):
            v = np.array(W[k[a]]); g = N[v] @ N[i] > co; t = (N[v[g]] * A[v[g]][:, None]).sum(0); l = np.linalg.norm(t); r[j] = t / l if l > 1e-12 else N[i]
        O.append(r)
    return O


def maille_blender(n, UVP, cote=1, nom=None):
    """Cree l'objet Blender d'un Noeud, place et normales comprises. UVP : ilot -> (matrice 2x2, translation) vers la texture."""
    V, F, UV, N, M, mats = [], [], [], [], [], []; k = 0
    for l in n.lots:
        V.append(l["v"]); fl = cote < 0
        for f, uv, no, m, il in zip(l["f"], l["uv"], l["n"], l["m"], l["il"]):
            g = [i + k for i in f]; A, t = UVP[il]; w = np.asarray(uv, float) @ A.T + t; no = np.asarray(no, float) * np.array([cote, 1, 1])
            if fl: g, w, no = g[::-1], w[::-1], no[::-1]
            if m not in mats: mats.append(m)
            F.append(g); UV.append(w); N.append(no); M.append(mats.index(m))
        k += len(l["v"])
    V = np.vstack(V); H = vers_H(V, cote); pv = R.h_vers_blender(vers_H(n.pivot, cote)); W = R.h_vers_blender(H) - pv; nom = nom or n.nom
    _, i, inv = np.unique(np.round(W * 1e6 / 4).astype(np.int64), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); F2, k2 = [], []
    for j, f in enumerate(F):
        g = [int(inv[a]) for a in f]
        if len(set(g)) == len(g): F2.append(g); k2.append(j)
    me = bpy.data.meshes.new(nom); me.from_pydata(W[i].tolist(), [], F2); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", np.vstack([UV[j] for j in k2]).astype(np.float32).ravel())
    for m in mats: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    me.polygons.foreach_set("material_index", np.array([M[j] for j in k2], np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(F2), bool)); me.update(); no = np.vstack([N[j] for j in k2]); nb = R.dir_blender(no); me.normals_split_custom_set(nb.tolist()); a = bpy.data.objects.new(nom, me); coll("BAS").objects.link(a); a.matrix_world = Matrix.Translation(pv.tolist()); return a


def range_ilots(noeuds, taille=4096, marge=8):
    """Range un exemplaire de chaque ilot dans le carre 0..1 ; rend ilot -> (A, t). L'echelle de depart est 1 unite = 1 mm, ponderee par la densite."""
    U, vus = [], {}
    for n in noeuds:
        for l in n.lots:
            loc = {}
            for f, uv, il, d, j in zip(l["f"], l["uv"], l["il"], l["d"], range(len(l["f"]))):
                if il in vus and vus[il] != (id(n), id(l)): continue
                vus[il] = (id(n), id(l)); loc.setdefault(il, []).append((np.asarray(uv, float), d))
            for il, L in loc.items(): U.append((il, L))
    V, F, T, k = [], [], [], 0; info = []
    for q, (il, L) in enumerate(U):
        d = L[0][1]; pts = np.vstack([u for u, _ in L]) * d; mn = pts.min(0); vu = {}; cell = np.array([q % 40, q // 40]) * 2000.0; deb = len(T)
        for u, _ in L:
            w = u * d - mn + cell; g = []
            for a in w:
                c = (round(a[0], 3), round(a[1], 3))
                if c not in vu: vu[c] = k; V.append((a[0], a[1], 0)); k += 1
                g.append(vu[c])
            if len(set(g)) < 3: continue
            F.append(g); T.append(w)
        info.append((il, d, mn, cell, deb, len(T)))
    me = bpy.data.meshes.new("rangement"); me.from_pydata(V, [], F); u = me.uv_layers.new(name="UVMap"); src = np.vstack(T) / 2000.0; u.data.foreach_set("uv", src.astype(np.float32).ravel()); o = bpy.data.objects.new("rangement", me); bpy.context.scene.collection.objects.link(o)
    for x in bpy.context.view_layer.objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o; ts = bpy.context.scene.tool_settings; ts.use_uv_select_sync = True; ts.mesh_select_mode = (False, False, True); me.polygons.foreach_set("select", np.ones(len(me.polygons), bool)); me.update(); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, merge_overlap=False, margin_method="FRACTION", margin=marge / 2 / taille, shape_method="CONCAVE", rotate_method="CARDINAL"); bpy.ops.object.mode_set(mode="OBJECT"); d_ = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", d_); dst = d_.reshape(-1, 2).astype(float); nb = np.array([len(f) for f in F]); st = np.r_[0, np.cumsum(nb)]; O = {}; ech = []
    for il, d, mn, cell, a, b in info:
        s, e = src[st[a]:st[b]] * 2000.0, dst[st[a]:st[b]]; sm, em = s.mean(0), e.mean(0); A = np.linalg.lstsq(s - sm, e - em, rcond=None)[0].T; A = np.where(np.abs(A) < 1e-3 * np.abs(A).max(), 0, A); t = em - A @ sm; O[il] = (A * d, A @ (cell - mn) + t); ech.append(math.sqrt(abs(np.linalg.det(A * d))) * taille)
        if np.linalg.det(A) < 0: raise SystemExit("ilot retourne " + il)
    ar = {il: abs(sum(.5 * np.cross(w[1:-1] - w[0], w[2:] - w[0]).sum() for w in T[a:b])) for il, d, mn, cell, a, b in info}; occ = sum(ar.values()) * (ech[0] / U[0][1][0][1]) ** 2 / taille ** 2; print("ilots uniques %d ; densite %.2f px/mm (poids 1) ; de %.2f a %.2f ; remplissage %.0f %%" % (len(info), ech[0] / U[0][1][0][1], min(ech), max(ech), 100 * occ), flush=True); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return O

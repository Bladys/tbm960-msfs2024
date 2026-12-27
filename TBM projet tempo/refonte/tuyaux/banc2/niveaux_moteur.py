# -*- coding: utf-8 -*-
"""Niveaux de detail du moteur, de son entourage et du capot, calcules d'un bloc sur des tableaux, avec reduction.exe (celui du fuselage).

Tous les triangles d'un modele sont alleges ensemble : l'outil enleve d'abord la ou l'ecart est le plus petit, dans tout le compartiment a la fois, jusqu'au nombre de triangles voulu ; il relit ensuite l'image et l'eclairage sur la surface d'origine. Rien n'est
soude entre deux noeuds. exigence : part de l'ecart permise a chaque triangle, selon la distance de l'oeil et ce qu'on voit de lui (faces_moteur.py) : ce qu'on touche des yeux perd dix fois moins que ce qu'on devine par une fente."""
import os, time
import numpy as np
import bpy
from mathutils import Matrix
import msfs, reduction as RD, sommets as SO, faces_moteur as FM, coques_moteur as CM
from niveaux import lis, tris, uvs, composantes

IN = .0254; MAXI = 65000                                # sommets par maillage : au-dela de 65 535, l'exporteur passe aux indices sur 32 bits


class Pieces:
    """Toutes les pieces en tableaux, un element par triangle : C (3 sommets), N (3 normales), U (3 uv), piece (rang dans noms), et les attributs poses a la construction."""

    def __init__(s, objets):
        s.noms = list(objets); s.atlas = np.array([objets[n]["atlas"] for n in s.noms]); s.groupe = np.array([objets[n]["groupe"] for n in s.noms]); P, C, N, U, Q, F, A = [], [], [], [], [], [], {k: [] for k in ("vue", "puits", "vu3", "vup", "pres", "rang", "sorte")}; n = 0; s.debut = {}
        for i, k in enumerate(s.noms):
            me = objets[k].data; T = tris(me); f = lis(me.loop_triangles, "polygon_index", 1, np.int32); nr = np.zeros(3 * len(me.loops), np.float32); me.corner_normals.foreach_get("vector", nr); s.debut[k] = n
            P.append(lis(me.vertices, "co", 3).astype(float)); C.append(lis(me.loops, "vertex_index", 1, np.int32)[T].reshape(-1, 3) + n); N.append(nr.reshape(-1, 3)[T].reshape(-1, 9)); u = uvs(me)[T].reshape(-1, 3, 2)
            if s.atlas[i] in "GW" and len(u): u = u - np.round((u.reshape(-1, 2).min(0) + u.reshape(-1, 2).max(0)) / 2)      # motif repete : autour de zero, le format 16 bits y est le plus precis ; un nombre entier de motifs, le meme a tous les niveaux
            U.append(u.reshape(-1, 6)); Q.append(np.full(len(T), i)); F.append(f); n += len(P[-1])
            for a, d in (("vue", 1), ("puits", 0), ("vu3", 0), ("vup", 0), ("pres", 1.5), ("rang", 0), ("sorte", 0)): A[a].append(FM.lit(objets[k], a, d)[f])
        s.P, s.C, s.N, s.U, s.piece, s.face = [np.concatenate(x) for x in (P, C, N, U, Q, F)]; s.a = {k: np.concatenate(x) for k, x in A.items()}; s.X = s.P[s.C]; w = np.cross(s.X[:, 1] - s.X[:, 0], s.X[:, 2] - s.X[:, 0]); l = np.linalg.norm(w, axis=1); s.aire = l / 2; s.normale = w / np.maximum(l, 1e-30)[:, None]
        s.case = RD.ilots(s.C, s.U, s.piece); s.dossier = None

    def lisse(s, angle=50.0, etroit=.006):
        """normales ou les aretes de moins de angle degres, pres d'une facette plus etroite que etroit metres, sont fondues ; toujours depuis les normales de la construction"""
        if not hasattr(s, "N0"): s.N0 = s.N; s.soude0 = RD.soude(s.P, s.C, s.piece) + (np.unique(np.c_[s.piece, s.face], axis=0, return_inverse=True)[1].reshape(-1),)
        X, T, F = s.soude0; s.N = SO.adoucit(X, T, s.N0, F, np.ones(len(T), bool), angle, etroit)[0]

    def ou(s, noms): return np.isin(s.piece, [s.noms.index(n) for n in noms if n in s.debut])

    def par_face(s, d, defaut=0):
        """un element par triangle, depuis {piece : un element par face}"""
        r = np.full(len(s.piece), defaut)
        for n, v in d.items():
            m = s.piece == s.noms.index(n); r[m] = np.asarray(v)[s.face[m]]
        return r

    def par_sommet(s, d, k=3):
        r = np.zeros((len(s.P), k)); [r.__setitem__(slice(s.debut[n], s.debut[n] + len(v)), v) for n, v in d.items()]; return r


def couche(g, s, P=None):
    """triangles du masque s tels quels, un sommet par place, normale et image"""
    if not s.any(): return None
    P = g.P if P is None else P; T, i = SO.unique(g.C[s], g.N[s], g.U[s], g.piece[s]); return dict(P=P[g.C[s].ravel()[i]].astype(np.float32), N=g.N[s].reshape(-1, 3)[i], U=g.U[s].reshape(-1, 2)[i], T=T, source=np.nonzero(s)[0], ecart=0.0)


def sans_petits(T, X, garde, seuil):
    """masque des triangles gardes dont le morceau (relie par des sommets soudes) mesure au moins seuil pouces ; seuil : un nombre, ou un par triangle"""
    if not np.any(seuil): return garde
    i = np.nonzero(garde)[0]; k = RD.morceaux(T[i]); n = k.max() + 1; lo, hi = np.full((n, 3), 1e9), np.full((n, 3), -1e9); Y = X[T[i]]; np.minimum.at(lo, k, Y.min(1)); np.maximum.at(hi, k, Y.max(1)); d = np.linalg.norm(hi - lo, axis=1) / IN
    if np.ndim(seuil): v = np.full(n, 1e9); np.minimum.at(v, k, seuil[i]); seuil = v
    r = garde.copy(); r[i] = (d >= seuil)[k]; return r


def allege(g, garde, noeud, cible, exigence, petit=0, P=None, ecart=None, **options):
    """Les triangles du masque garde, reduits a cible (ou moins loin, si l'ecart en mm est atteint avant) ; noeud : numero de noeud de chaque triangle, jamais soude a un autre. P : sommets deplaces. Rend sommets, normales, uv, triangles, triangle d'origine."""
    if not garde.any(): return None
    t = time.time(); P = g.P if P is None else P; tout = np.isin(g.piece, np.unique(g.piece[garde])); k = np.nonzero(tout)[0]; X, T = RD.soude(P, g.C[k], noeud[k]); s = sans_petits(T, X, garde[k], petit if not np.ndim(petit) else petit[k]); i = k[s]; o = dict(options)
    if ecart: o["ecart"] = ecart
    r = RD.allege(X, T[s], g.N[i], g.U[i], g.case[i], exigence=exigence[i], part_bord=RD.coupes(T, s) if (~s).any() else None, dossier=g.dossier, cible=int(cible), fils=6, **o); r["source"] = i[r["source"]]; r["duree"] = time.time() - t; return r


class Ilots:
    """A quel ilot (attribut rang, pose au rangement) appartient chaque pixel d'une planche, en 2048. Reconnait un triangle allege qui sort du sien et lui donne la teinte d'un seul point de son ilot."""
    W = np.array([(1/3, 1/3, 1/3), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7)])

    def __init__(s, g, lettre, n=2048):
        s.n = n; s.m = np.zeros((n, n), np.int32); s.coeur = {}; q = np.isin(g.piece, np.nonzero(g.atlas == lettre)[0]) & (g.a["rang"] > 0) & (g.a["vue"] > 0); s.lettre = lettre; U, r = g.U[q].reshape(-1, 3, 2) * n, g.a["rang"][q]
        if not len(U): return
        a = np.abs((U[:, 1, 0] - U[:, 0, 0]) * (U[:, 2, 1] - U[:, 0, 1]) - (U[:, 1, 1] - U[:, 0, 1]) * (U[:, 2, 0] - U[:, 0, 0])); i = np.argsort(a); s.coeur = dict(zip(r[i].tolist(), (U[i].mean(1) / n).tolist()))
        p = np.clip(U.reshape(-1, 2).astype(int), 0, n - 1); s.m[p[:, 1], p[:, 0]] = np.repeat(r, 3)                      # les triangles plus petits qu'un pixel, puis l'image entiere, dessinee d'un coup par rayons_moteur.exe : la planche a un metre d'un appareil
        X = np.concatenate([U / n, np.ones((len(U), 3, 1))], 2).astype(np.float32); z, _, _ = CM.lance("photos", X, np.ones(len(X), np.uint8), g.dossier, n, cameras=np.float32([[.5, .5, 0, 0, 0, 1, 1, 0, 0, .5]]), nom="ilots", plus=("1",)); t = np.frombuffer(z, np.float32).reshape(n, n, 4)[::-1, :, 0].astype(int); s.m[t >= 0] = r[t[t >= 0]]

    def dedans(s, u, r):
        p = (u * s.n).astype(int); ok = np.zeros(p.shape[:-1], bool)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1): ok |= s.m[np.clip(p[..., 1] + i, 0, s.n - 1), np.clip(p[..., 0] + j, 0, s.n - 1)] == r
        return ok


def repare(g, r, masques):
    """Triangles alleges dont l'image sort de son ilot : une seule teinte, prise dans l'ilot. Rend leur nombre."""
    if r is None or not len(r["T"]): return 0
    a, U, rg = g.atlas[g.piece[r["source"]]], r["U"][r["T"]].astype(np.float32), g.a["rang"][r["source"]]; ko = np.zeros(len(a), bool)
    for l, m in masques.items():
        i = np.nonzero((a == l) & (rg > 0))[0]
        if len(i): ko[i] = ~m.dedans(np.einsum("kb,tbd->tkd", m.W, U[i]), rg[i][:, None]).all(1)
    k = np.nonzero(ko)[0]
    if not len(k): return 0
    for t in k:
        m = masques[a[t]]; b = m.dedans(U[t], rg[t]); U[t] = (U[t][b.argmax()] if b.any() else np.array(m.coeur.get(int(rg[t]), U[t][0]))) + np.array([(0, 0), (.8, 0), (0, .8)]) / 4096
    neuf = np.arange(3 * len(k)).reshape(-1, 3) + len(r["P"]); r["P"] = np.vstack([r["P"], r["P"][r["T"][k]].reshape(-1, 3)]); r["N"] = np.vstack([r["N"], r["N"][r["T"][k]].reshape(-1, 3)]); r["U"] = np.vstack([r["U"], U[k].reshape(-1, 2)]); r["T"] = r["T"].copy(); r["T"][k] = neuf; return len(k)


def parts(g, L, nb=1):
    """Range les triangles des couches L, par pieces entieres, dans au moins nb maillages d'au plus MAXI sommets : les pieces d'une meme planche restent ensemble, les plus lourdes d'abord. Rend une liste de couches limitees a leurs triangles."""
    L = [c for c in L if c is not None and len(c["T"])]
    if not L: return []
    poids, tr = {}, {}
    for c in L:
        q = g.piece[c["source"]]; s = np.unique(np.c_[np.repeat(q, 3), c["T"].reshape(-1)], axis=0)[:, 0]
        for p, n in zip(*np.unique(s, return_counts=True)): poids[p] = poids.get(p, 0) + int(n)
        for p, n in zip(*np.unique(q, return_counts=True)): tr[p] = tr.get(p, 0) + int(n)
    tot = sum(poids.values()); nb = min(max(nb, -(-tot // MAXI)), len(poids)); boites = []
    if nb == 1: boites = [set(poids)]
    else:
        place = min(MAXI, max(1.04 * tot / nb, max(poids.values()))); b = []
        for p in sorted(poids, key=lambda p: (str(g.atlas[p]), -poids[p])):
            k = next((x for x in b if x[0] + poids[p] <= place), None)
            if k is None: k = [0, set()]; b.append(k)
            k[0] += poids[p]; k[1].add(p)
        boites = [x[1] for x in sorted(b, key=lambda x: -x[0])]
    out = []
    for q in boites:
        m = [np.isin(g.piece[c["source"]], list(q)) for c in L]; out.append([dict(P=c["P"], N=c["N"], U=c["U"], T=c["T"][k], source=c["source"][k]) for c, k in zip(L, m) if k.any()])
    return out


def maille(nom, coll, parent, inverse, L, g, materiaux):
    """Un maillage Blender, un sommet par sommet du jeu, dans le repere du noeud parent (inverse : matrice qui y mene). materiaux : {planche : materiau}. Rend (objet, triangles, sommets)."""
    k, A = 0, [[] for _ in range(5)]
    for c in L:
        T = c["T"]; Y = c["P"][T].astype(float); ok = np.linalg.norm(np.cross(Y[:, 1] - Y[:, 0], Y[:, 2] - Y[:, 0]), axis=1) > 1e-12; T = T[ok]
        if not len(T): continue
        v, j = np.unique(T, return_inverse=True)
        for x, y in zip(A, (c["P"][v], c["N"][v], c["U"][v], j.reshape(-1, 3) + k, c["M"][ok] if "M" in c else g.atlas[g.piece[c["source"][ok]]])): x.append(y)
        k += len(v)
    if not k: return None, 0, 0
    P, N, U, T, M = [np.concatenate(x) for x in A]; W = np.array(inverse); B = P.astype(float) @ W[:3, :3].T + W[:3, 3]; R = N.astype(float) @ W[:3, :3].T; R /= np.maximum(np.linalg.norm(R, axis=1), 1e-12)[:, None]; me = bpy.data.meshes.new(nom); n = len(T)
    me.vertices.add(len(B)); me.vertices.foreach_set("co", B.astype(np.float32).ravel()); me.loops.add(3 * n); me.loops.foreach_set("vertex_index", T.astype(np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, 3 * n, 3, dtype=np.int32)); m, j = np.unique(M, return_inverse=True)
    for x in m: me.materials.append(materiaux[x])
    me.polygons.foreach_set("material_index", j.reshape(-1).astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(n, bool)); me.update(calc_edges=True); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", U[T.ravel()].astype(np.float32).ravel())
    a = me.attributes.new("custom_normal", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", R.astype(np.float32).ravel()); msfs.couleur_blanche(me)      # normales libres, une par sommet
    o = bpy.data.objects.new(nom, me); coll.objects.link(o); o.parent = parent; o.matrix_parent_inverse = Matrix(); return o, n, len(B)

# -*- coding: utf-8 -*-
"""Rangement des planches du moteur, de son entourage et du capot, au plus serre (rangement.exe).

Differences avec atlas.range_atlas, garde pour le train : les faces que personne ne voit (attribut vue = 0, faces_moteur.py) ne prennent pas de place ; chaque ilot a sa place, les copies gauche et droite aussi, seules de petites vis voisines et identiques partagent la
leur ; la finesse suit le besoin de l'oeil (attribut pres : inverse de la distance du plus proche regard possible) ; les ilots se touchent presque (deux pixels de marge chacun). Une copie des UV en pouces reste dans la couche POUCES, pour les matieres qui suivent un tube.
Les faces cachees restent dans le fichier maitre, ou elles font de l'ombre ; leurs UV sont reduites a un point d'une face voisine de meme matiere."""
import os, math, subprocess, time, json
import bpy
import numpy as np
import atlas as AT
from coques_moteur import lis, ICI, IN
from faces_moteur import lit

OUTIL = os.path.join(ICI, "rangement.exe")
FINITION = {"echappement_int": .5, "interieur_noir": .55, "noir_mat": .8}                # matieres unies et sombres : moins de pixels
VIS = .30                                                                                 # po2 : en dessous, deux ilots identiques et voisins partagent leurs pixels
PROCHE = 5.0                                                                              # pouces


def copie_pouces(o):
    me = o.data
    if "POUCES" not in me.uv_layers: me.uv_layers.new(name="POUCES", do_init=False)
    a = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", a); me.uv_layers["POUCES"].data.foreach_set("uv", a)
    if any(m and m.name == "gaine_rayee" for m in me.materials):                          # part du tour, de 0 a 1, dans chaque troncon : les filets blancs de la gaine
        if "PART" not in me.uv_layers: me.uv_layers.new(name="PART", do_init=False)
        a = a.reshape(-1, 2); k = np.unique(np.floor(a[:, 0] / 100 + 1e-4), return_inverse=True)[1].ravel(); lo, hi = np.full(k.max() + 1, 1e9), np.full(k.max() + 1, -1e9); np.minimum.at(lo, k, a[:, 0]); np.maximum.at(hi, k, a[:, 0]); me.uv_layers["PART"].data.foreach_set("uv", np.stack([(a[:, 0] - lo[k]) / np.maximum(hi - lo, 1e-6)[k], a[:, 1]], 1).astype(np.float32).ravel())
    me.uv_layers.active = me.uv_layers["UVMap"]; me.uv_layers["UVMap"].active_render = True


def morceaux_uv(C, garde):
    """Numero d'ilot de chaque face gardee (-1 pour les autres) : faces qui partagent un sommet et ses UV."""
    lg = garde[C["fl"]]; L = np.nonzero(lg)[0]; f = np.full(C["nf"], -1)
    if not len(L): return f, 0
    q = np.round(C["uv"][L] * 250).astype(np.int64); vi = C["vi"][L]; fl = C["fl"][L]; o = np.lexsort((q[:, 1], q[:, 0], vi)); K = np.c_[vi, q][o]; node = np.empty(len(L), np.int64); node[o] = np.r_[0, np.cumsum(np.any(np.diff(K, axis=0) != 0, axis=1))]; lab = np.arange(node.max() + 1); F, fc = np.unique(fl, return_inverse=True); fc = fc.ravel()
    while True:
        m = np.full(len(F), len(lab)); np.minimum.at(m, fc, lab[node]); n = lab.copy(); np.minimum.at(n, node, m[fc]); n = n[n]
        if (n == lab).all(): break
        lab = n
    r = np.full(len(F), 0); r[fc] = lab[node]; f[F] = np.unique(r, return_inverse=True)[1].ravel(); return f, int(f.max()) + 1


def besoin(o, garde, ref):
    """Finesse voulue, par face, a un facteur pres : 1 pour une face que l'oeil peut approcher a 1/ref metre"""
    p, v = lit(o, "pres", ref).astype(float), lit(o, "vue", 1); f = np.clip((np.maximum(p, .05) / ref) ** .75, .42, 1.30); f = np.where(v == 3, np.minimum(f, .45), np.where(v == 2, f * .8, f)); return np.where(garde, f, 0)


def range_moteur(nom, lots, x0, y0, large, haut, taille, marge=2.0, cellule=2, decors=2.3, ref=1.5, fils=6, dossier=None, essais=9, bavard=8):
    """Range dans le rectangle (x0, y0, large, haut) d'une texture de cote taille les faces des lots [(objet, masque de faces ou None)]. Rend dict(ppi, rempli, ilots, px_mm)."""
    t0 = time.time(); I = []; T = []; DE = []; par = {}; mesure = {}; tete = {}
    for o, mq in lots:
        me = o.data; C = AT.coins(me); garde = (lit(o, "vue", 1) > 0) & (np.ones(C["nf"], bool) if mq is None else mq); mesure[o.name] = (C, garde); comp, nc = morceaux_uv(C, garde)
        if not nc: continue
        uv, fl = C["uv"], C["fl"]; lc = comp[fl]; L = np.nonzero(lc >= 0)[0]; gf = np.nonzero(comp >= 0)[0]; A3, AU = np.bincount(comp[gf], C["a3"][gf], nc), np.bincount(comp[gf], C["au"][gf], nc); mn, mx = np.full((nc, 2), 1e18), np.full((nc, 2), -1e18); co = lis(me.vertices, "co", 3).astype(float)[C["vi"]] / IN; m3, M3 = np.full((nc, 3), 1e18), np.full((nc, 3), -1e18)
        for i in (0, 1): np.minimum.at(mn[:, i], lc[L], uv[L, i]); np.maximum.at(mx[:, i], lc[L], uv[L, i])
        for i in (0, 1, 2): np.minimum.at(m3[:, i], lc[L], co[L, i]); np.maximum.at(M3[:, i], lc[L], co[L, i])
        r = np.sqrt(np.maximum(A3, 1e-9) / np.maximum(AU, 1e-9)); rl = np.linalg.norm(M3 - m3, axis=1) / np.maximum(np.linalg.norm(mx - mn, axis=1), 1e-6); s = np.where((r > .87) & (r < 1.15), 1.0, np.clip(r, .5 * rl, 1.3 * rl)); noms = [m.name for m in me.materials]; prem = np.full(nc, -1); prem[comp[gf[::-1]]] = gf[::-1]
        b = besoin(o, garde, ref); ordre = gf[np.lexsort((-b[gf], comp[gf]))]; ca = np.cumsum(C["a3"][ordre]); deb = np.searchsorted(comp[ordre], np.arange(nc)); fin = np.searchsorted(comp[ordre], np.arange(nc), "right"); avant = np.r_[0, ca][deb]; k = np.searchsorted(ca, avant + .10 * np.maximum(A3, 1e-9)); bi = b[ordre[np.minimum(k, fin - 1)]]      # l'ilot prend la finesse que demandent ses 10 % les plus exigeants
        fi = np.array([decors if noms[C["mi"][p]].startswith("decor_") else FINITION.get(noms[C["mi"][p]], 1.0) for p in prem]); bi = np.where(fi == decors, np.maximum(bi, .8), bi); d = np.maximum(o["densite"] * fi * bi, .12); nb = np.bincount(lc[L], minlength=nc); moy = np.stack([np.bincount(lc[L], uv[L, i], nc) / nb for i in (0, 1)], 1) - mn
        me.calc_loop_triangles(); tl = lis(me.loop_triangles, "loops", 3, np.int32); tp = lis(me.loop_triangles, "polygon_index", 1, np.int32); tc = comp[tp]; g = np.nonzero(tc >= 0)[0]; g = g[np.argsort(tc[g], kind="stable")]; bo = np.searchsorted(tc[g], np.arange(nc + 1)); P = ((uv[tl] - mn[np.maximum(tc, 0)][:, None]) * (s * d)[np.maximum(tc, 0)][:, None, None]).astype(np.float32); cle = {}; lab = np.empty(nc, int)
        for i in range(nc):
            c3 = (m3[i] + M3[i]) / 2; j = -1
            if A3[i] < VIS:
                c = (noms[C["mi"][prem[i]]], int(nb[i]), *np.round((mx[i] - mn[i]) * s[i], 2), *np.round(moy[i] * s[i], 1), round(float(A3[i]), 2), *np.round(mn[i], 0))
                for q, x3 in cle.setdefault(c, []):
                    if np.linalg.norm(x3 - c3) < PROCHE: j = q; break
            if j < 0:
                j = len(T); T.append(P[g[bo[i]:bo[i + 1]]].reshape(-1, 6)); DE.append(d[i]); par[o.name] = par.get(o.name, 0) + float(AU[i] * (s[i] * d[i]) ** 2)
                if A3[i] < VIS: cle[c].append((j, c3))
            elif d[i] > DE[j]: T[j] = P[g[bo[i]:bo[i + 1]]].reshape(-1, 6); DE[j] = d[i]      # copies qui partagent leurs pixels : la place de la plus exigeante
            lab[i] = j
            if j not in tete or bi[i] > tete[j][0]: tete[j] = (bi[i], len(I), i)      # parmi les copies qui partagent leurs pixels, celle qu'on voit du plus pres est cuite
        I.append((o, comp, lab, mn, s))
    f = os.path.join(dossier or ICI, "rang_%d" % os.getpid()); open(f + ".in", "wb").write(np.int32(len(T)).tobytes() + b"".join(np.int32(len(t)).tobytes() + np.ascontiguousarray(t, np.float32).tobytes() for t in T))
    r = subprocess.run([OUTIL, f + ".in", f + ".out", str(large), str(haut), str(cellule), str(marge), str(fils), str(essais)], capture_output=True, text=True, encoding="cp850"); assert r.returncode == 0, r.stdout + r.stderr; z = np.fromfile(f + ".out", np.float32).astype(float); os.remove(f + ".in"); os.remove(f + ".out"); e = z[0]; z = z[1:].reshape(-1, 4); ppi, aire = [], []
    for io, (o, comp, lab, mn, s) in enumerate(I):
        sd = s * np.array(DE)[lab]; C, garde = mesure[o.name]; uv = C["uv"]; lc = comp[C["fl"]]; L = np.nonzero(lc >= 0)[0]; i = lc[L]; p = (uv[L] - mn[i]) * sd[i][:, None] * e; k = z[lab[i], 0].astype(int); x, y = p[:, 0], p[:, 1]; p = np.stack([np.choose(k, (x, -y, -x, y)), np.choose(k, (y, x, -y, -x))], 1) + z[lab[i], 1:3]; assert p.min() > -.01 and p[:, 0].max() < large + .01 and p[:, 1].max() < haut + .01, (o.name, p.min(0), p.max(0)); uv[L] = (np.array([x0, y0]) + p) / taille; AT.ecrit_uv(o.data, uv)
        v = comp >= 0; copie = np.array([tete[j][1:] != (io, i) for i, j in enumerate(lab)], np.int32)
        for nom_, z_ in (("rang", lab + 1), ("double", copie)):                                         # rang : numero d'ilot de chaque face dans sa planche (0 : ailleurs), pour que les niveaux de distance ne debordent pas chez le voisin ; double : 1 si une autre copie est cuite a sa place
            rg = np.zeros(C["nf"], np.int32); rg[v] = z_[comp[v]]; a = o.data.attributes.get(nom_)
            if a is not None and nom_ == "rang": rg = np.where(v, rg, lis(a.data, "value", 1, np.int32))
            if a is not None: o.data.attributes.remove(a)
            o.data.attributes.new(nom_, "INT", "FACE").data.foreach_set("value", rg)
        D = AT.coins(o.data); q = garde & (D["a3"] > 1e-4); ppi.append(np.sqrt(D["au"][q] / D["a3"][q]) * taille); aire.append(D["a3"][q])
    ppi, aire = np.concatenate(ppi), np.concatenate(aire); q = np.argsort(ppi); c = np.cumsum(aire[q]); d = [float(ppi[q][np.searchsorted(c, x * c[-1])]) for x in (.1, .5, .9)]; plein = float(sum(np.abs((t[:, 2] - t[:, 0]) * (t[:, 5] - t[:, 1]) - (t[:, 4] - t[:, 0]) * (t[:, 3] - t[:, 1])).sum() / 2 for t in T)) * e * e / (large * haut)
    print("planche %-11s %5d ilots, %6.0f po2 vus, finesse %.2f / %.2f / %.2f px/mm (10, 50, 90 %% de la surface), remplie a %.0f %%, %s, %.0f s" % (nom, len(T), aire.sum(), *(x / 25.4 for x in d), 100 * plein, r.stdout.strip().split("\n")[-1].strip(), time.time() - t0), flush=True)
    print("     encombrement :", {n: round(100 * a * e * e / (large * haut), 1) for n, a in sorted(par.items(), key=lambda x: -x[1])[:bavard]}, "% de la planche", flush=True); return dict(ppi=d[1], rempli=round(100 * plein, 1), ilots=len(T), px_mm=[round(x / 25.4, 2) for x in d])


def adoucit(objets, angle=50.0, etroit=.006):
    """L'arete entre deux facettes, dont une plus etroite que 6 mm (chanfrein, filet, pan de petit tube), devient un arrondi de lumiere : un sommet au lieu de deux dans le jeu. A faire avant la cuisson, qui part des memes normales."""
    import reduction as RD, sommets as SO; total = 0
    for o in objets:
        me = o.data
        if not len(me.polygons) or o["atlas"] == "G": continue
        me.calc_loop_triangles(); L, F = lis(me.loop_triangles, "loops", 3, np.int32), lis(me.loop_triangles, "polygon_index", 1, np.int32); N = np.zeros(3 * len(me.loops), np.float32); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3); X, T = RD.soude(lis(me.vertices, "co", 3).astype(float), lis(me.loops, "vertex_index", 1, np.int32)[L], np.zeros(len(L), int))
        R, n = SO.adoucit(X, T, N[L].reshape(-1, 9), F, np.ones(len(L), bool), angle, etroit)
        if n: N = N.copy(); N[L.reshape(-1)] = R.reshape(-1, 3); me.normals_split_custom_set(N.tolist()); me.update(); total += n
    return total


def replie(o, masque=None):
    """UV des faces que personne ne voit : un point de la face vue la plus proche, de meme matiere si possible. masque : faces dont les UV sont deja posees ailleurs (peau), a ne pas toucher."""
    from mathutils.kdtree import KDTree
    me = o.data; v = lit(o, "vue", 1); h = np.nonzero((v == 0) if masque is None else (v == 0) & masque)[0]
    if not len(h): return 0
    C = AT.coins(me); uv = C["uv"]; c = lis(me.polygons, "center", 3).astype(float); w = np.nonzero(v > 0)[0]; cu = np.stack([np.bincount(C["fl"], uv[:, i], C["nf"]) for i in (0, 1)], 1) / C["tt"][:, None]
    if not len(w): uv[:] = 0; AT.ecrit_uv(me, uv); return len(h)
    A = {}
    for m in np.unique(C["mi"][h]):
        q = w[C["mi"][w] == m]; q = q if len(q) else w; t = KDTree(len(q))
        for i, x in enumerate(c[q]): t.insert(x, i)
        t.balance(); g = h[C["mi"][h] == m]; j = np.array([q[t.find(x)[1]] for x in c[g]]); A.update(zip(g.tolist(), j.tolist()))
    cible = np.arange(C["nf"]); cible[list(A)] = list(A.values()); L = np.isin(C["fl"], h); uv[L] = cu[cible[C["fl"][L]]]; AT.ecrit_uv(me, uv); return len(h)

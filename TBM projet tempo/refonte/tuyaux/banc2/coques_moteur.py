# -*- coding: utf-8 -*-
"""Sens des coques ouvertes du moteur, de son entourage et du capot (toles sans epaisseur, bulbes, tubes sans fond, creux).

Le simulateur ne dessine pas une face vue de dos. Le calcul automatique des normales de Blender n'est sur que pour un volume ferme : pour une coque ouverte il se regle sur une seule face et retourne a tort un bulbe ou une levre,
qui disparaissent alors du jeu ; et garder partout le sens de la creation retournerait d'autres pieces. Ici, chaque coque ouverte montre celui de ses deux cotes d'ou partent le plus de rayons vers l'exterieur, portes ouvertes,
le moteur sans son capot ; quand les deux cotes se valent, elle garde le sens qu'elle a. Une coque marquee par geo.garde_sens (attribut sens_garde) garde toujours le sens de sa creation."""
import os, subprocess, time, ctypes
import bpy, bmesh
import numpy as np

IN = .0254; ICI = os.path.dirname(os.path.abspath(__file__)); OUTIL = os.path.join(ICI, "rayons_moteur.exe"); RAYONS = 40; ECHANTILLON = 90


def lis(col, prop, k, t=np.float32):
    a = np.zeros(len(col) * k, t); col.foreach_get(prop, a); return a.reshape(-1, k) if k > 1 else a


def triangles(me):
    """(triangles en sommets, face de chaque triangle)"""
    me.calc_loop_triangles(); return lis(me.loop_triangles, "vertices", 3, np.int32), lis(me.loop_triangles, "polygon_index", 1, np.int32)


def aires(X): return np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1) / 2


def coques(me):
    """Numero de coque de chaque face (faces reliees par une arete commune a deux faces exactement) et, par coque, vrai si elle a un bord libre."""
    nf = len(me.polygons)
    if not nf: return np.zeros(0, int), np.zeros(0, bool)
    vi, tot = lis(me.loops, "edge_index", 1, np.int32), lis(me.polygons, "loop_total", 1, np.int32); f = np.repeat(np.arange(nf), tot); nb = np.bincount(vi, minlength=len(me.edges)); o = np.argsort(vi, kind="stable"); e, g = vi[o], f[o]; d = np.nonzero(nb[e] == 2)[0][::2]; a, b = g[d], g[d + 1]; lab = np.arange(nf)
    while True:
        m = np.minimum(lab[a], lab[b]); n = lab.copy(); np.minimum.at(n, lab[a], m); np.minimum.at(n, lab[b], m)
        while (n[n] != n).any(): n = n[n]
        if (n == lab).all(): break
        lab = n
    u, c = np.unique(lab, return_inverse=True); c = c.ravel(); ouv = np.zeros(len(u), bool); ouv[c[f[nb[vi] == 1]]] = True; return c, ouv


def lance(mode, X, drap, dossier, *args, points=None, cameras=None, fils=6, nom="moteur", plus=()):
    """rayons_moteur.exe ; X (n, 3, 3) en metres ; drap : 1 deux faces, 2 n'arrete pas la vue, 4 cible. Rend (contenu du fichier de sortie, contenu de .pres ou None, derniere ligne)."""
    t = os.path.join(dossier, "%s_%d" % (nom, os.getpid())); open(t + ".tri", "wb").write(np.int32(len(X)).tobytes() + np.ascontiguousarray(X, np.float32).tobytes()); np.asarray(drap, np.uint8).tofile(t + ".drap"); f = [t + ".tri", t + ".drap", t + ".oct"]
    if points is not None or cameras is not None: open(t + ".pts", "wb").write(points if cameras is None else np.int32(len(cameras)).tobytes() + np.ascontiguousarray(cameras, np.float32).tobytes())
    a = [str(x) for x in args]; c = [OUTIL, mode] + f + ([t + ".pts", str(fils)] + a if mode == "compte" else [t + ".pts"] + a + [str(fils)] + list(plus) if mode in ("vues", "photos") else a + [str(fils)] + ([t + ".pts"] if points is not None else []))
    r = subprocess.run(c, capture_output=True, text=True, encoding="cp850"); assert r.returncode == 0, r.stdout + r.stderr
    z = open(t + ".oct", "rb").read(); p = open(t + ".oct.pres", "rb").read() if mode == "compte" else None
    for e in (".tri", ".drap", ".oct", ".pts", ".oct.pres", ".oct.cam", ".oct.trou"):
        if os.path.exists(t + e): os.remove(t + e)
    return z, p, r.stdout.strip().split("\n")[-1]


def mesure(objets, dossier, pose=None, sauf=("GRILLE_ENTREE",)):
    """Pour chaque coque ouverte : part des rayons qui sortent, cote montre et cote oppose, sur 90 triangles au plus, repartis selon la surface. pose(objet) : matrice de la piece, portes ouvertes. Rend une liste de dictionnaires."""
    L, X, G = [], [], []; n = 0
    for o in objets:
        me = o.data
        if not len(me.polygons): continue
        T, p = triangles(me); co = lis(me.vertices, "co", 3).astype(float); M = np.eye(4) if pose is None else np.array(pose(o)); co = co @ M[:3, :3].T + M[:3, 3]; V = co[T]; X.append(V); G.append(np.full(len(V), o.get("groupe") == "CAPOT")); a = aires(V) / IN ** 2
        if o.name not in sauf:
            c, ouv = coques(me); ct = c[p]; ordre = np.argsort(ct, kind="stable"); bo = np.searchsorted(ct[ordre], np.arange(len(ouv) + 1)); of = np.argsort(c, kind="stable"); bf = np.searchsorted(c[of], np.arange(len(ouv) + 1))
            for k in np.nonzero(ouv)[0]:
                t = ordre[bo[k]:bo[k + 1]]; w = a[t]; s = np.cumsum(w)
                if s[-1] < 1e-9: continue
                q = t if len(t) <= ECHANTILLON else t[np.unique(np.searchsorted(s, (np.arange(ECHANTILLON) + .5) / ECHANTILLON * s[-1]))]; L.append(dict(objet=o, coque=int(k), faces=of[bf[k]:bf[k + 1]], tri=n + q, poids=w if q is t else np.ones(len(q)), aire=float(s[-1])))
        n += len(V)
    X = np.concatenate(X); G = np.concatenate(G)
    for capot in (False, True):                                                   # le moteur et son entourage sans le capot ; le capot avec tout le reste
        Q = [d for d in L if (d["objet"].get("groupe") == "CAPOT") == capot]
        if not Q: continue
        i = np.concatenate([d["tri"] for d in Q]); obst = X if capot else X[~G]; Y = np.concatenate([obst, X[i], X[i][:, ::-1]]); drap = np.r_[np.ones(len(obst), np.uint8), np.full(2 * len(i), 6, np.uint8)]
        z = lance("fuite", Y, drap, dossier, RAYONS, 0, nom="coques")[0]; R = np.frombuffer(z, "<u2").reshape(-1, 2)[len(obst):, 0].astype(float).reshape(2, -1) / RAYONS; b = np.cumsum([0] + [len(d["tri"]) for d in Q])
        for d, x, y in zip(Q, b[:-1], b[1:]): w = d["poids"]; d["montre"], d["oppose"] = (float((R[k, x:y] * w).sum() / max(w.sum(), 1e-12)) for k in (0, 1))
    return L


def retourne(me, faces):
    """Retourne ces faces ; les couches de faces, de coins et d'UV suivent."""
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.reverse_faces(bm, faces=[bm.faces[int(i)] for i in faces]); bm.to_mesh(me); bm.free(); me.update()


def oriente(objets, dossier, pose=None, rapport=2.0, plancher=.01, bavard=True):
    """Retourne les coques ouvertes qui montrent leur mauvais cote. Rend (retournees, douteuses) ; douteuses : les deux cotes se voient a peu pres autant, une tole sans epaisseur qu'il faudrait doubler."""
    t0 = time.time(); L = mesure(objets, dossier, pose); R, D, par = [], [], {}
    for d in L:
        a, b = d["montre"], d["oppose"]; g = d["objet"].data.attributes.get("sens_garde")
        if g is not None:
            z = np.zeros(len(d["objet"].data.polygons), np.int32); g.data.foreach_get("value", z)
            if z[d["faces"]].mean() > .5: continue
        if b > plancher and b > rapport * a: R.append(d); par.setdefault(d["objet"].name, []).append(d["faces"])
        elif min(a, b) > .03 and d["aire"] > .5: D.append(d)
    for n, F in par.items(): retourne(bpy.data.objects[n].data, np.concatenate(F))
    if bavard:
        print("coques ouvertes : %d ; retournees parce qu'elles montraient leur mauvais cote : %d (%.0f po2) ; vues des deux cotes, sans epaisseur : %d ; %.0f s" % (len(L), len(R), sum(d["aire"] for d in R), len(D), time.time() - t0), flush=True); N = {}
        for d in R: q = N.setdefault(d["objet"].name, [0, 0.0]); q[0] += 1; q[1] += d["aire"]
        print("   retournees :", ", ".join("%s %d (%.1f po2)" % (n, *q) for n, q in sorted(N.items(), key=lambda x: -x[1][1])))
        for d in sorted(D, key=lambda d: -d["aire"])[:25]: print("   deux cotes %-23s %6.1f po2, %4d faces, rayons libres %.2f et %.2f" % (d["objet"].name, d["aire"], len(d["faces"]), d["montre"], d["oppose"]))
    return R, D

# -*- coding: utf-8 -*-
"""controle.py : controles des formes basses. Dans Blender :  import controle; controle.tout("plafond")
Rend et ecrit zones/<zone>/sortie/controle.json : triangles par noeud, faces a plus de quatre cotes, trous, faces retournees, doublons, faces confondues, ilots qui se recouvrent, densite, collisions des pieces mobiles."""
import json, math, os, sys, time
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import atelier as A, repere as R


def _tableaux(o):
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", V); W = np.array(o.matrix_world); V = V.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; T = np.zeros(n * 3, np.int32); me.loop_triangles.foreach_get("vertices", T); return V, T.reshape(-1, 3)


def bas():
    return [o for o in A.coll("BAS").objects if o.type == "MESH"]


def topologie(o):
    """Trous, faces a sens contraire, aretes a plus de deux faces, doublons, faces nulles, faces a plus de quatre cotes."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7); bord = [e for e in bm.edges if len(e.link_faces) == 1]; multi = sum(len(e.link_faces) > 2 for e in bm.edges); inv = sum(1 for e in bm.edges if len(e.link_faces) == 2 and e.link_loops[0].vert == e.link_loops[1].vert); cle = {}; dbl = 0
    for f in bm.faces:
        k = tuple(sorted(v.index for v in f.verts)); dbl += k in cle; cle[k] = 1
    r = dict(tris=sum(len(f.verts) - 2 for f in bm.faces), ngones=sum(len(f.verts) > 4 for f in bm.faces), aretes_libres=len(bord), aretes_multiples=multi, sens_contraire=inv, doublons=dbl, nulles=sum(f.calc_area() < 1e-12 for f in bm.faces), fines=sum(1 for f in bm.faces if _finesse(f) > 40)); bm.free(); return r


def _finesse(f):
    l = max(e.calc_length() for e in f.edges); a = f.calc_area(); return l * l / max(a, 1e-12)


def dos(objs, yeux=None, n=140000):
    """Part des rayons partis des yeux qui touchent d'abord le DOS d'une face (face retournee ou volume ouvert), par objet."""
    yeux = yeux or [R.OEIL, R.OEIL_JEU, R.OEIL_DROIT]; V, T, I, k = [], [], [], 0
    for i, o in enumerate(objs): v, t = _tableaux(o); V.append(v); T.append(t + k); I.append(np.full(len(t), i)); k += len(v)
    if not V: return {}
    V, T, I = np.vstack(V), np.vstack(T), np.concatenate(I); b = BVHTree.FromPolygons(V.tolist(), T.tolist(), all_triangles=True); N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); g = np.random.default_rng(1); C = V[T].mean(1); S = np.linalg.norm(N, axis=1); p = S / S.sum(); mal, tot = np.zeros(len(objs), int), np.zeros(len(objs), int)
    for y in yeux:
        e = R.h_vers_blender(y); q = g.choice(len(T), n // len(yeux), p=p); w = g.dirichlet((1, 1, 1), len(q)); P = np.einsum("nk,nkc->nc", w, V[T[q]]); d = P - e; d /= np.linalg.norm(d, axis=1)[:, None]
        for x in d:
            h = b.ray_cast(Vector(e), Vector(x), 6)
            if h[2] is not None: i = I[h[2]]; tot[i] += 1; mal[i] += float(N[h[2]] @ x) > 0
    return {objs[i].name: (int(mal[i]), int(tot[i])) for i in range(len(objs)) if mal[i]}


def confondues(objs, dist=.03, n=60000):
    """Paires d'objets dont des faces paralleles sont a moins de dist mm l'une de l'autre (scintillement dans le jeu)."""
    V, T, I, k = [], [], [], 0
    for i, o in enumerate(objs): v, t = _tableaux(o); V.append(v); T.append(t + k); I.append(np.full(len(t), i)); k += len(v)
    V, T, I = np.vstack(V), np.vstack(T), np.concatenate(I); b = BVHTree.FromPolygons(V.tolist(), T.tolist(), all_triangles=True); N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); S = np.linalg.norm(N, axis=1); N = N / np.maximum(S, 1e-15)[:, None]; g = np.random.default_rng(2); q = np.concatenate([np.arange(len(T)), g.choice(len(T), n, p=S / S.sum())]); w = g.dirichlet((2, 2, 2), len(q)); P = np.einsum("nk,nkc->nc", w, V[T[q]]); X = {}; vs = [set(map(tuple, np.round(V[t] * 1e6).astype(int).tolist())) for t in T] if len(T) < 400000 else None
    for a, p in zip(q, P):
        for co, no, j, d in b.find_nearest_range(Vector(p), dist * .001):
            if j != a and abs(float(N[a] @ N[j])) > .995 and (vs is None or len(vs[a] & vs[j]) < 2):
                dp = float(N[a] @ (V[T[j, 0]] - p))
                if abs(dp) < dist * .001: k_ = tuple(sorted((objs[I[a]].name, objs[I[j]].name))); X[k_] = X.get(k_, 0) + 1
    return {" / ".join(k): v for k, v in sorted(X.items(), key=lambda z: -z[1])}


def recouvrement(objs, taille=2048):
    """Part de la texture couverte plusieurs fois, et quels objets en cause. Une maille partagee compte une fois."""
    N = np.zeros((taille, taille), np.uint8); Q = np.full((taille, taille), -1, np.int32); vus = {}; pb = {}; hors = []
    for i, o in enumerate(objs):
        me = o.data
        if me.name in vus or o.get("miroir"): continue                          # une maille en miroir reprend expres les pixels de son original
        vus[me.name] = i; me.calc_loop_triangles(); m = len(me.loop_triangles); L = np.zeros(m * 3, np.int32); me.loop_triangles.foreach_get("loops", L); mi = np.zeros(m, np.int32); me.loop_triangles.foreach_get("material_index", mi); com = np.array([bool(x) and x.name in A.COMMUNES for x in me.materials] or [False]); u = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", u); X = u.reshape(-1, 2)[L].reshape(-1, 3, 2)[~com[np.minimum(mi, len(com) - 1)]]
        if not len(X): continue
        if X.min() < -1e-4 or X.max() > 1.0001: hors.append(o.name); continue
        for t in X * taille:
            a, b = np.floor(t.min(0) - .5).astype(int), np.ceil(t.max(0) + .5).astype(int); a = np.maximum(a, 0); b = np.minimum(b, taille); x, y = np.meshgrid(np.arange(a[0], b[0]) + .5, np.arange(a[1], b[1]) + .5); e = [(t[(k + 1) % 3, 0] - t[k, 0]) * (y - t[k, 1]) - (t[(k + 1) % 3, 1] - t[k, 1]) * (x - t[k, 0]) for k in range(3)]; eps = 1e-3; d = ((e[0] > eps) & (e[1] > eps) & (e[2] > eps)) | ((e[0] < -eps) & (e[1] < -eps) & (e[2] < -eps))
            if d.any():
                s, z = N[a[1]:b[1], a[0]:b[0]], Q[a[1]:b[1], a[0]:b[0]]; r = d & (s > 0)
                if r.any():
                    for w, c in zip(*np.unique(z[r], return_counts=True)): k = tuple(sorted((o.name, objs[w].name))); pb[k] = pb.get(k, 0) + int(c)
                s[d] = np.minimum(s[d] + 1, 250); z[d] = i
    return dict(part=float((N > 1).mean()), remplie=float((N > 0).mean()), paires={" / ".join(k): v for k, v in sorted(pb.items(), key=lambda z: -z[1]) if v > 3}, hors_carre=hors)


def densites(objs, taille=4096):
    X = {}
    for o in objs:
        me = o.data
        if me.name in X or o.get("miroir"): continue
        C = A._coins(me); mi = np.zeros(C["nf"], np.int32); me.polygons.foreach_get("material_index", mi); com = np.array([bool(x) and x.name in A.COMMUNES for x in me.materials] or [False]); g = ~com[np.minimum(mi, len(com) - 1)]
        if g.any() and C["a3"][g].sum() > 0: X[me.name] = (o.name, math.sqrt(np.abs(C["au"][g]).sum() / C["a3"][g].sum()) * taille, float(C["a3"][g].sum()))
    return {n: round(d, 2) for n, d, _ in X.values()}


def _arbre(o, M=None):
    v, t = _tableaux(o)
    if M is not None: v = v @ np.array(M)[:3, :3].T + np.array(M)[:3, 3]
    return BVHTree.FromPolygons(v.tolist(), t.tolist(), all_triangles=True), v, t


def deplacement(m, x):
    """Matrice Blender du mouvement m (mouvements.json) a la valeur x (degres ou mm)."""
    a = Vector(R.dir_blender(np.array(m["axe"], float)).tolist()).normalized(); p = Vector(R.h_vers_blender(np.array(m["pivot"], float)).tolist())
    return Matrix.Translation(a * (x * .001)) if m["genre"] == "translation" else Matrix.Translation(p) @ Matrix.Rotation(math.radians(x), 4, a) @ Matrix.Translation(-p)


def _pixels(f):
    """Carte PNG -> tableau (h, l, 3) d'octets, premiere ligne en bas (comme les coordonnees de texture)."""
    im = bpy.data.images.load(f, check_existing=True); im.colorspace_settings.name = "Non-Color"; l, h = im.size; a = np.empty(l * h * 4, np.float32); im.pixels.foreach_get(a); a = (a.reshape(h, l, 4)[..., :3] * 255 + .5).astype(np.uint8); bpy.data.images.remove(im); return a


def facettes(objs, seuil=3.0, angle=(1.0, 35.0), cartes=None, ecart=.8, mini=6.0):
    """Facettes visibles en plein jour : aretes entre deux faces presque alignees (angle entre faces compris dans angle, degres) ou la normale d'eclairage saute de plus de seuil degres.
    cartes : {matiere: tableau de _pixels} pour compter la carte de normales DirectX, relevee a ecart mm de part et d'autre. mini : longueur d'arete ignoree en dessous (mm). Rend {objet: dict(mm, pire, aretes, places)}, places dans H (pouces)."""
    X, vus = {}, set(); cartes = cartes or {}; c1, c0 = math.cos(math.radians(angle[0])), math.cos(math.radians(angle[1]))
    for o in objs:
        me = o.data; nf, nl = len(me.polygons), len(me.loops)
        if me.name in vus or not nf: continue
        vus.add(me.name); co, vi, ei, no, fn, fc, st, tt, mi, uv = np.zeros(len(me.vertices) * 3, np.float32), np.zeros(nl, np.int32), np.zeros(nl, np.int32), np.zeros(nl * 3, np.float32), np.zeros(nf * 3, np.float32), np.zeros(nf * 3, np.float32), np.zeros(nf, np.int32), np.zeros(nf, np.int32), np.zeros(nf, np.int32), np.zeros(nl * 2, np.float32)
        me.vertices.foreach_get("co", co); me.loops.foreach_get("vertex_index", vi); me.loops.foreach_get("edge_index", ei); me.corner_normals.foreach_get("vector", no); me.polygon_normals.foreach_get("vector", fn); me.polygons.foreach_get("center", fc); me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("loop_total", tt); me.polygons.foreach_get("material_index", mi)
        if me.uv_layers: me.uv_layers[0].data.foreach_get("uv", uv)
        co, no, fn, fc, uv = co.reshape(-1, 3), no.reshape(-1, 3), fn.reshape(-1, 3), fc.reshape(-1, 3), uv.reshape(-1, 2); fl = np.repeat(np.arange(nf), tt); suiv = np.arange(nl) + 1; suiv[st + tt - 1] = st
        r = np.argsort(ei, kind="stable"); e = ei[r]; k = np.flatnonzero((e[1:] == e[:-1]) & np.r_[True, e[2:] != e[:-2]] & np.r_[e[2:] != e[1:-1], True]); A, C = r[k], r[k + 1]; fa, fb = fl[A], fl[C]; d = (fn[fa] * fn[fb]).sum(1); L = np.linalg.norm(co[vi[A]] - co[vi[suiv[A]]], axis=1) * 1000; g = (d < c1) & (d > c0) & (L > mini) & (vi[A] == vi[suiv[C]]); A, C, fa, fb, L = A[g], C[g], fa[g], fb[g], L[g]
        if not len(A): continue
        noms = [m.name if m else "" for m in me.materials] or [""]

        def normale(l, f):
            m, p = suiv[l], .5 * (co[vi[l]] + co[vi[suiv[l]]]); q = fc[f] - p; t = np.minimum(ecart * .001 / np.maximum(np.linalg.norm(q, axis=1), 1e-9), .9)[:, None]; moy = np.add.reduceat(no, st)[f] / tt[f][:, None]; n = .5 * (no[l] + no[m]); n = n + (moy - n) * t; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; mu = np.add.reduceat(uv, st)[f] / tt[f][:, None]; w = .5 * (uv[l] + uv[m]); w = w + (mu - w) * t; e1, e2 = co[vi[m]] - co[vi[l]], fc[f] - co[vi[l]]; u1, u2 = uv[m] - uv[l], mu - uv[l]; dt = u1[:, 0] * u2[:, 1] - u2[:, 0] * u1[:, 1]; ok = np.abs(dt) > 1e-14; dt = np.where(ok, dt, 1); T = (e1 * u2[:, 1:] - e2 * u1[:, 1:]) / dt[:, None]; T_ = (e2 * u1[:, :1] - e1 * u2[:, :1]) / dt[:, None]; T = T - n * (T * n).sum(1)[:, None]; T /= np.maximum(np.linalg.norm(T, axis=1), 1e-12)[:, None]; Bt = np.cross(n, T); Bt *= np.sign((Bt * T_).sum(1))[:, None]
            for i, nm in enumerate(noms):
                a = cartes.get(nm.split("__")[0]); s = ok & (np.minimum(mi[f], len(noms) - 1) == i)
                if a is None or not s.any(): continue
                h, la = a.shape[:2]; x, y = np.clip((w[s, 0] * la).astype(int), 0, la - 1), np.clip((w[s, 1] * h).astype(int), 0, h - 1); c = np.mean([a[np.clip(y + j, 0, h - 1), np.clip(x + z, 0, la - 1)] for j in (-1, 0, 1) for z in (-1, 0, 1)], 0) / 127.5 - 1; v = T[s] * c[:, :1] - Bt[s] * c[:, 1:2] + n[s] * c[:, 2:]; n[s] = v / np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]
            return n
        an = np.degrees(np.arccos(np.clip((normale(A, fa) * normale(C, fb)).sum(1), -1, 1))); g = an > seuil
        if not g.any(): continue
        W = np.array(o.matrix_world, float); P = R.blender_vers_h((.5 * (co[vi[A[g]]] + co[vi[suiv[A[g]]]])) @ W[:3, :3].T + W[:3, 3]); q = np.argsort(-an[g] * L[g])[:4]
        X[o.name] = dict(mm=round(float(L[g].sum())), part=round(float(L[g].sum() / L.sum()), 3), pire=round(float(an[g].max()), 1), aretes=int(g.sum()), places=[[round(float(v), 1) for v in P[i]] + [round(float(an[g][i]), 1)] for i in q])
    return dict(sorted(X.items(), key=lambda e: -e[1]["mm"]))


def portes(objs):
    """noeud -> tout ce qu'il emporte avec lui (propriete attache, ou parent Blender)."""
    P = {o.name: o.get("attache") or (o.parent.name if o.parent else None) for o in objs}; X = {o.name: {o.name} for o in objs}
    for n in P:
        p, k = P[n], 0
        while p and p in X and k < 12: X[p].add(n); p = P.get(p); k += 1
    return X


def collisions(objs, mouvements, pas=4, tolere=.05):
    """Pour chaque noeud mobile, dans toutes ses positions et entre elles : triangles qui se croisent avec le reste. au_repos : contacts deja presents en position 0.
    dans_leur_trou : poussoir, touche ou bouton dont l'axe est perpendiculaire a la tole qu'il traverse (il s'enfonce dans son propre trou : normal, rien ne se voit)."""
    O = {o.name: o for o in objs if not o.name.endswith(("_GRAV", "_GRAVURES")) and "LUM_" not in o.name}; T = {n: _arbre(o) for n, o in O.items()}; BB = {n: (v.min(0), v.max(0)) for n, (_, v, t) in T.items()}; X, repos, trou = {}, {}, {}; G = portes(list(O.values()))
    for m in mouvements:
        n = m["noeud"]
        if n not in O: X[n] = "noeud absent"; continue
        vals = sorted(set(float(v) for v in m["positions"].values())) or [0.0]; suite = sorted({vals[0] + (vals[-1] - vals[0]) * k / pas for k in range(pas + 1)} | set(vals) | {0.0})
        for x in suite:
            Mx = deplacement(m, x); L = [_arbre(O[g], Mx)[1:] for g in sorted(G[n])]; v = np.vstack([a for a, _ in L]); dec = np.r_[0, np.cumsum([len(a) for a, _ in L])[:-1]]; t = BVHTree.FromPolygons(v.tolist(), np.vstack([b + d for (_, b), d in zip(L, dec)]).tolist(), all_triangles=True); lo, hi = v.min(0), v.max(0); ax = R.dir_blender(np.array(m["axe"], float)); ax = ax / np.linalg.norm(ax)
            for k, (u, w, tw) in T.items():
                if k in G[n] or (BB[k][0] > hi).any() or (BB[k][1] < lo).any(): continue
                p = t.overlap(u)
                if not p: continue
                q = tw[sorted({j for _, j in p})]; N = np.cross(w[q[:, 1]] - w[q[:, 0]], w[q[:, 2]] - w[q[:, 0]]); N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-15)[:, None]
                if np.abs(N @ ax).min() > .97: trou.setdefault(n + " / " + k, {})["%g" % round(x, 2)] = len(p)
                else: (repos if x == 0 else X).setdefault(n + " / " + k, {})["%g" % round(x, 2)] = len(p)
    return dict(en_mouvement={k: v for k, v in X.items() if not (k in repos and isinstance(v, dict) and max(v.values()) <= 1.3 * max(repos[k].values()))}, au_repos=repos, dans_leur_trou=trou)


def tout(zone, objs=None, ecrit=True, collisions_=True, taille=4096):
    t0 = time.time(); objs = objs or bas(); gr = [o for o in objs if o.name.endswith(("_GRAV", "_GRAVURES"))]; ob = [o for o in objs if o not in gr]; vis = [o for o in ob if "LUM_" not in o.name]; T = {o.name: topologie(o) for o in ob}; tot = sum(v["tris"] for v in T.values()) + sum(A.tris(o) for o in gr); f = os.path.join(A.dossier(zone, "sortie"), "mouvements.json"); mv = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else []
    dz = densites(ob, taille); rec = recouvrement(ob); X = dict(zone=zone, triangles=tot, budget=A.BUDGET.get(zone), noeuds=len(objs), triangles_par_noeud={k: v["tris"] for k, v in T.items()}, ngones={k: v["ngones"] for k, v in T.items() if v["ngones"]}, aretes_libres={k: v["aretes_libres"] for k, v in T.items() if v["aretes_libres"]}, aretes_multiples={k: v["aretes_multiples"] for k, v in T.items() if v["aretes_multiples"]}, sens_contraire={k: v["sens_contraire"] for k, v in T.items() if v["sens_contraire"]}, doublons={k: v["doublons"] for k, v in T.items() if v["doublons"]}, faces_nulles={k: v["nulles"] for k, v in T.items() if v["nulles"]}, faces_fines={k: v["fines"] for k, v in T.items() if v["fines"]}, vues_de_dos=dos(vis), confondues=confondues(vis), textures=rec, densite_px_mm=dz, collisions=collisions(vis, mv) if collisions_ and mv else {})
    X["matieres"] = sorted({m.name for o in objs for m in o.data.materials if m}); X["noms_interdits"] = [o.name for o in objs if not o.name.replace("_", "").isalnum() or not o.name.isascii()]
    if ecrit: A.ecrit_json(os.path.join(A.dossier(zone, "sortie"), "controle.json"), X)
    c = X["collisions"]; print("CONTROLE %s : %d triangles (budget %s), %d noeuds ; plus de 4 cotes %d ; bords libres dans %d noeuds ; sens contraire %d ; doublons %d ; nulles %d ; fines %d ; vues de dos %s ; confondues %s ; textures : recouvrement %.3f %%, remplies a %.0f %%, hors carre %s ; densite mediane %.1f px/mm ; collisions en mouvement %d, au repos %d ; %.0f s" % (zone, tot, X["budget"], len(objs), sum(X["ngones"].values()), len(X["aretes_libres"]), sum(X["sens_contraire"].values()), sum(X["doublons"].values()), sum(X["faces_nulles"].values()), sum(X["faces_fines"].values()), {k: "%d/%d" % v for k, v in list(X["vues_de_dos"].items())[:6]}, dict(list(X["confondues"].items())[:6]), 100 * rec["part"], 100 * rec["remplie"], rec["hors_carre"][:5], float(np.median(list(dz.values()) or [0])), len(c.get("en_mouvement", {})), len(c.get("au_repos", {})), time.time() - t0), flush=True)
    for k, v in list(c.get("en_mouvement", {}).items())[:20]: print("   collision", k, v)
    for k, v in list(rec["paires"].items())[:12]: print("   textures superposees", k, v, "px")
    return X

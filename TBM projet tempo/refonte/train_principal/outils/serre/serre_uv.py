# -*- coding: utf-8 -*-
"""serre_uv.py <ens1.blend> lettres=J,P [marge=4] [cote=4096] [sortie=autre.blend] [essai=1]
Reprend le rangement des ilots d'une planche deja faite par construire.py et le serre : formes exactes, quarts de tour, premiere place libre (serre.exe).
Ne change ni la forme des ilots, ni leurs proportions entre eux, ni les ilots empiles (vis identiques) ; seule l'echelle commune grandit. A lancer apres construire.py et avant cuire.py."""
import bpy, sys, os, subprocess, tempfile, numpy as np, time
A = sys.argv[sys.argv.index("--") + 1:]; O = dict(a.split("=", 1) for a in A[1:] if "=" in a); MARGE = float(O.get("marge", 4)); RUBAN = float(O.get("ruban", 700)); COUPES = []; COTE = int(O.get("cote", 4096)); ICI = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.open_mainfile(filepath=A[0]); SC = bpy.context.scene


def lit(o):
    me = o.data; nl, nf = len(me.loops), len(me.polygons); uv = np.empty(nl * 2, np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2).astype(np.float64); vi = np.empty(nl, np.int32); me.loops.foreach_get("vertex_index", vi); st = np.empty(nf, np.int32); me.polygons.foreach_get("loop_start", st); tt = np.empty(nf, np.int32); me.polygons.foreach_get("loop_total", tt)
    fl = np.repeat(np.arange(nf), tt); q = np.round(uv * COTE * 20).astype(np.int64); od = np.lexsort((q[:, 1], q[:, 0], vi)); K = np.c_[vi, q][od]; node = np.empty(nl, np.int64); node[od] = np.r_[0, np.cumsum(np.any(np.diff(K, axis=0) != 0, axis=1))]; lab = np.arange(node.max() + 1)
    while True:
        m = np.minimum.reduceat(lab[node], st); n = lab.copy(); np.minimum.at(n, node, m[fl]); n = n[n]
        if (n == lab).all(): break
        lab = n
    comp = np.unique(lab[node[st]], return_inverse=True)[1].ravel(); px = uv * COTE; n = comp.max() + 1; mn, mx = np.full((n, 2), 1e18), np.full((n, 2), -1e18); ce = np.zeros((nf, 2))
    for i in (0, 1): np.minimum.at(mn[:, i], comp[fl], px[:, i]); np.maximum.at(mx[:, i], comp[fl], px[:, i]); ce[:, i] = np.bincount(fl, px[:, i], nf) / np.maximum(tt, 1)
    W = mx - mn; k = W.argmax(1); lg = W.max(1); long_ = (lg > RUBAN) & (W.min(1) < 24)      # chant d'une tole : ruban de 2 m sur 1,5 mm, plus long que la planche ; on le coupe en troncons, bord a bord dans l'espace, donc sans raccord visible
    if long_.any(): nt = np.maximum(1, np.ceil(lg / RUBAN)).astype(int); z = np.clip(((ce[np.arange(nf), k[comp]] - mn[comp, k[comp]]) / np.maximum(lg[comp], 1e-9) * nt[comp]).astype(int), 0, nt[comp] - 1) * long_[comp]; comp = np.unique(comp.astype(np.int64) * 1000 + z, return_inverse=True)[1].ravel(); COUPES.append((o.name, int(long_.sum())))
    me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("loops", t); tp = np.empty(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("polygon_index", tp); return uv, comp[fl], t.reshape(-1, 3), comp[tp]


def aire(U, T): a, b, c = U[T[:, 0]], U[T[:, 1]], U[T[:, 2]]; return np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / 2


for lettre in O["lettres"].split(","):
    t0 = time.time(); L = [o for o in bpy.data.objects if o.type == "MESH" and o.get("atlas") == lettre and len(o.data.polygons) and "UVMap" in o.data.uv_layers]
    if not L: print("planche %s absente" % lettre); continue
    D = [lit(o) for o in L]; base = 0; IL, TR, UV, OF = [], [], [], [0]
    for uv, lc, T, tc in D: UV.append(uv * COTE); IL.append(lc + base); TR.append(np.c_[T + OF[-1], tc + base]); base += lc.max() + 1; OF.append(OF[-1] + len(uv))
    UV, IL, TR = np.vstack(UV), np.concatenate(IL), np.vstack(TR); mn, mx = np.full((base, 2), 1e18), np.full((base, 2), -1e18)
    for i in (0, 1): np.minimum.at(mn[:, i], IL, UV[:, i]); np.maximum.at(mx[:, i], IL, UV[:, i])
    cle = np.round(np.c_[mn, mx] * 2).astype(np.int64); _, G = np.unique(cle, axis=0, return_inverse=True); G = G.ravel(); ng = G.max() + 1; gmn = np.full((ng, 2), 1e18); np.minimum.at(gmn, G, mn); gt = G[TR[:, 3]]; a = aire(UV, TR); prem = np.full(ng, 1 << 40); np.minimum.at(prem, G, np.arange(base)); seul = TR[:, 3] == prem[gt]
    avant = a[seul].sum() / COTE ** 2; od = np.argsort(gt, kind="stable"); nb = np.bincount(gt, minlength=ng); d = tempfile.mkdtemp(prefix="serre_", dir=ICI); f0, f1 = os.path.join(d, "e.bin"), os.path.join(d, "s.bin")
    with open(f0, "wb") as f:
        np.int32(ng).tofile(f); P = (UV[TR[od, :3]] - gmn[gt[od]][:, None]).astype(np.float32); k = 0
        for g in range(ng): np.int32(nb[g]).tofile(f); P[k:k + nb[g]].tofile(f); k += nb[g]
    print("planche %s : %d ilots, %d groupes, dessin %.3f du carre" % (lettre, base, ng, avant), flush=True); r = subprocess.run([os.path.join(ICI, "serre.exe"), f0, f1, str(COTE), str(MARGE), "1.0", O.get("essais", "24" if ng > 900 else "120")], capture_output=True, text=True); print(r.stdout, r.stderr[-300:], flush=True)
    if r.returncode: raise SystemExit("rangement impossible : %d" % r.returncode)
    with open(f1, "rb") as f: e = float(np.fromfile(f, np.float32, 1)[0]); S = np.fromfile(f, np.dtype([("q", "i4"), ("x", "f4"), ("y", "f4")]), ng)
    for q in (f0, f1): os.remove(q)
    os.rmdir(d); gmx = np.full((ng, 2), -1e18); np.maximum.at(gmx, G, mx); W = (gmx - gmn); g = G[IL]; u, v = (UV - gmn[g]).T; w, h = W[g].T; q = S["q"][g]; X = np.where(q == 0, u, np.where(q == 1, h - v, np.where(q == 2, w - u, v))); Y = np.where(q == 0, v, np.where(q == 1, u, np.where(q == 2, h - v, w - u))); N = np.c_[X * e + S["x"][g], Y * e + S["y"][g]] / COTE
    assert N.min() >= 0 and N.max() <= 1, (N.min(), N.max())
    # controle : aucune case touchee par deux groupes, distance entre groupes
    apres = aire(N * COTE, TR)[seul].sum() / COTE ** 2
    if "trace" in O: np.savez_compressed(os.path.join(O["trace"], "serre_%s.npz" % lettre), T=N[TR[:, :3]].astype(np.float32), g=gt[:].astype(np.int32), noms=np.array([o.name for o in L]), piece=np.repeat(np.arange(len(L)), [len(d_[2]) for d_ in D]))      # pour controle_serre.py
    if O.get("essai") != "1":
        for k, o in enumerate(L): o.data.uv_layers["UVMap"].data.foreach_set("uv", N[OF[k]:OF[k + 1]].astype(np.float32).ravel()); o.data.update()
        if "ppi_" + lettre in SC: SC["ppi_" + lettre] = float(SC["ppi_" + lettre]) * e
    print("planche %s : dessin %.3f -> %.3f du carre, echelle x %.3f, %s px/in, %.0f s" % (lettre, avant, apres, e, "%.1f" % SC["ppi_" + lettre] if "ppi_" + lettre in SC else "?", time.time() - t0), flush=True)
if O.get("essai") != "1": bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=O.get("sortie", A[0]), compress=True); print("enregistre")

# -*- coding: utf-8 -*-
"""Niveaux allegees compares au niveau 0, a l'image, comme le jeu (une face vue de dos n'est pas dessinee) : part des pixels ou l'on voit a travers la piece ou nettement derriere elle.
python trous_img.py avant|gauche|helice [niveaux]      (formes seules, sans textures)"""
from vus import *
from pbr import AXE
from scipy.ndimage import binary_erosion, maximum_filter, minimum_filter
QUOI = sys.argv[1]; NIV = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "1,2").split(",")]; L = 700
M, ctx, t, c, d, ch, h = dict(avant=("TRAIN", ["FUSELAGE", "CAPOT"], dict(TRAIN_AVANT=10.), (0., -.80, -1.50), 4., .21, SOL + 1.6), gauche=("TRAIN_GAUCHE", ["AILE_GAUCHE"], dict(AMORTISSEUR_PRINCIPAL_G=1.07), (1.94, -.80, -4.05), 4., .19, SOL + 1.2), helice=("HELICE", ["CAPOT"], dict(PROPELLER_PITCH=3.9 / 360 * 12), (0., 0., .1), 6., .205, .3))[QUOI]
SAUF = ("ROUE_FLOUE", "PROP_ROTATION_MESH", "CONE_OMBRE", "TBM960_COL", "MOTEUR_PUITS", "IMMAT", "GPU_CABLE", "CABLE_PP")
def geo(m, n, temps):
    d_ = scene.Modele(P + "model/TBM960_%s_LOD%d.gltf" % (m, n)); R = []
    for nom, k, ma, X, I in d_.morceaux(temps):
        a = d_.j["materials"][ma] if isinstance(ma, (int, np.integer)) else ma if isinstance(ma, dict) else {"name": str(ma)}
        if nom.startswith(SAUF) or "COLLISION" in nom or "OCCULTEUR" in nom or any(q in a.get("name", "") for q in ("COLLISION", "CLIC", "OCCULTEUR")) or a.get("alphaMode") == "BLEND": continue
        X = np.asarray(X, float); X = X @ AXE[:3, :3].T + AXE[:3, 3] if m == "HELICE" else X; V = X[np.asarray(I).reshape(-1, 3)]; g = np.linalg.norm(V.mean(1) - np.array(c), axis=1) < 1.5
        if g.any(): R.append(dict(module=m, noeud=nom, V=V[g]))
    return R
CTX = [s for m in ctx for s in geo(m, 0, None)]; K = cercle(c, d, (h,), 6, .2, ch)
def tir(S):
    tri = np.concatenate([s["V"] for s in S]); pc = np.concatenate([np.full(len(s["V"]), k) for k, s in enumerate(S)]); R = []
    for k in K:
        X = lance2(tri, k, L, L, 0); q = X[..., 0].astype(int); ok = q >= 0; w = np.stack([1 - X[..., 1] - X[..., 2], X[..., 1], X[..., 2]], -1); pt = np.full((L, L, 3), np.nan); pt[ok] = np.einsum("pk,pkc->pc", w[ok], tri[q[ok]]); R.append((np.where(ok, pc[np.maximum(q, 0)], -1), pt, np.where(ok, np.linalg.norm(np.nan_to_num(pt) - k[:3], axis=-1), 1e3)))
    menage(); return R
S0 = geo(M, 0, t) + CTX; n0 = sum(len(s["V"]) for s in S0 if s["module"] == M); print("%s : niveau 0 %d triangles (+ %d autour), %d vues" % (M, n0, sum(len(s["V"]) for s in CTX), len(K)), flush=True); R0 = tir(S0); mien = np.array([s["module"] == M for s in S0]); print("niveau 0 tire", flush=True)
for n in NIV:
    Sn = geo(M, n, t) + CTX; Rn = tir(Sn); par = {}; tot = np.zeros(3); pire = (0, 0)
    for i, ((p0, x0, z0), (p1, x1, z1)) in enumerate(zip(R0, Rn)):
        a = (p0 >= 0) & mien[np.maximum(p0, 0)]; plat = binary_erosion(p0 >= 0, iterations=3) & (maximum_filter(z0, 7) - minimum_filter(z0, 7) < .03); e = a & plat; vide = e & (p1 < 0); fond = e & (p1 >= 0) & (z1 - z0 > .012); f = vide | fond; tot += (e.sum(), vide.sum(), fond.sum()); r = f.sum() / max(e.sum(), 1); pire = max(pire, (r, i))
        for k in np.unique(p0[f]): g = f & (p0 == k); q = par.setdefault(S0[k]["noeud"], [0, 0, []]); q[0] += int(g.sum()); q[1] += int((e & (p0 == k)).sum()); q[2].append(np.nanmedian(x0[g], axis=0))
    nt = sum(len(s["V"]) for s in Sn if s["module"] == M); print("== %s niveau %d : %d triangles (%.0f %%) ; pixels faux %.2f %% (a travers %.2f %%, derriere %.2f %%) ; pire vue %d : %.2f %%" % (M, n, nt, 100 * nt / n0, 100 * (tot[1] + tot[2]) / tot[0], 100 * tot[1] / tot[0], 100 * tot[2] / tot[0], pire[1], 100 * pire[0]), flush=True)
    for k, q in sorted(par.items(), key=lambda v: -v[1][0])[:9]: print("     %-28s %6d pixels faux, %.1f %% de la piece vue ; vers %s" % (k, q[0], 100 * q[0] / max(q[1], 1), np.round(np.median(q[2], axis=0), 3)), flush=True)
    np.savez_compressed(MOI + "travail/trousimg_%s_%d.npz" % (QUOI, n), K=np.array(K), pire=pire[1], faux=np.array([((p0 >= 0) & ((p1 < 0) | (z1 - z0 > .012))) for (p0, x0, z0), (p1, x1, z1) in zip(R0, Rn)]))

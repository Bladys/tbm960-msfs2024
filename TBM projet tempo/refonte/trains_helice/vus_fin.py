# -*- coding: utf-8 -*-
"""Bilan plus juste que vus.py : un triangle compte comme VU si son milieu est face a la camera et non cache (profondeur de l'image), meme s'il est plus petit qu'un pixel. python vus_fin.py quoi "nom" [secondes]"""
from vus import *
quoi, seul = sys.argv[1], sys.argv[2]; FIN = time.time() + float(sys.argv[3] if len(sys.argv) > 3 else 40); L, H = 900, 700; MESURE = dict(avant=("TRAIN",), gauche=("TRAIN_GAUCHE", "AILE_GAUCHE"), helice=("HELICE",))[quoi]; CENTRE = dict(avant=(0, -.6, -1.6), gauche=(1.6, -.6, -4.0), helice=(0, 0, 0))[quoi]
f = MOI + "travail/vusf_%s_%s.npz" % (quoi, seul.replace(" ", "_"))
for nom, S, K in scenes(quoi):
    if nom != seul: continue
    S = [dict(s, V=s["V"][g]) for s in S for g in [np.linalg.norm(s["V"].mean(1) - CENTRE, axis=1) < 1.7] if g.any()]; tri = np.concatenate([s["V"] for s in S]); mo = np.concatenate([np.full(len(s["V"]), s["module"] in MESURE) for s in S]); no = np.concatenate([np.full(len(s["V"]), s["module"] + "/" + s["noeud"]) for s in S])
    if os.path.exists(f): z = np.load(f); vu, i0 = z["vu"], int(z["fait"])
    else: vu = np.zeros(len(tri), bool); i0 = 0
    assert len(vu) == len(tri); i = i0; T0 = time.time(); I = np.nonzero(mo)[0]; C = tri[I].mean(1); N = np.cross(tri[I, 1] - tri[I, 0], tri[I, 2] - tri[I, 0])
    while i < len(K) and time.time() < FIN:
        k = np.asarray(K[i], float); o, a, r, ta = k[:3], k[3:6], k[6:9], k[9]; X = lance2(tri, K[i], L, H, 0); t = X[..., 0].astype(int); ok = t >= 0; b, c = X[..., 1][ok], X[..., 2][ok]; W = np.c_[1 - b - c, b, c]; P = np.einsum("pk,pkc->pc", W, tri[t[ok]]); Z = np.full((H, L), np.inf); Z[ok] = np.linalg.norm(P - o, axis=1)
        jj, ii = np.meshgrid(np.arange(L), np.arange(H)); u = np.cross(r, a); D = P - o; zf = D @ a; xr = D @ r / zf / (ta * L / H); yu = D @ u / zf / ta; px, py = (2 * (jj[ok] + .5) / L - 1), (1 - 2 * (ii[ok] + .5) / H); sx = np.sign((xr * px).sum()); sy = np.sign((yu * py).sum()); 
        if i == i0: print("   controle de la projection : ecart moyen %.4f %.4f" % (np.abs(xr - sx * px).mean(), np.abs(yu - sy * py).mean()))
        d = C - o; z = d @ a; x = sx * (d @ r) / np.maximum(z, 1e-6) / (ta * L / H); y = sy * (d @ u) / np.maximum(z, 1e-6) / ta; g = (z > .05) & (np.abs(x) < .999) & (np.abs(y) < .999) & ((N * d).sum(1) < 0); q = np.nonzero(g)[0]; cx = ((x[q] + 1) / 2 * L).astype(int); cy = ((1 - y[q]) / 2 * H).astype(int); e = np.linalg.norm(d[q], axis=1); tol = .0012 + 2 * ta * z[q] / H * .8; vu[I[q[e <= Z[cy, cx] + tol]]] = True; vu[np.unique(t[ok])] = True; i += 1
    menage(); np.savez_compressed(f, vu=vu, fait=i, mo=mo, no=no); print("%s / %s : %d vues sur %d, %.1f s par vue ; mesures %d, jamais vus %d" % (quoi, nom, i, len(K), (time.time() - T0) / max(1, i - i0), len(I), (~vu[I]).sum()), flush=True)

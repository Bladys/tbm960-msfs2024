# pour chaque triangle peint : la position cuite a son endroit de l'atlas est-elle la sienne ?
import numpy as np
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"; C = D + "corr/capot/"
d = np.load(C + "k_apres.npz"); u, p, o, noms, m = d["u"].astype(float), d["p"].astype(float), d["o"], d["noms"], d["m"]; pos = np.load(D + "travail_m/capot_position.npy", mmap_mode="r"); n = pos.shape[0]; print("carte", pos.shape)
ar = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) / 2; au = np.abs((u[:, 1, 0] - u[:, 0, 0]) * (u[:, 2, 1] - u[:, 0, 1]) - (u[:, 2, 0] - u[:, 0, 0]) * (u[:, 1, 1] - u[:, 0, 1])) / 2 * n * n
q = np.nonzero((m == "capot_ext") & (ar > .002))[0]; W = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4]], float); W /= W.sum(1)[:, None]; R = {}
E = np.zeros((len(q), 4))
for k, w in enumerate(W):
    uu = (u[q] * w[None, :, None]).sum(1); pp = (p[q] * w[None, :, None]).sum(1); i = np.clip((uu[:, 1] * n).astype(int), 0, n - 1); j = np.clip((uu[:, 0] * n).astype(int), 0, n - 1); v = np.array(pos[i, j]); v = np.c_[v[:, 0], v[:, 2], -v[:, 1]]; E[:, k] = np.linalg.norm(v - pp, axis=1)
e = E.min(1); g = e > .20; print("triangles peints", len(q), "aire %.0f ; position fausse de plus de 0,2 po : %d, aire %.2f po2" % (ar[q].sum(), g.sum(), ar[q][g].sum()))
I = q[g]; c = p[I].mean(1); S = np.argsort(-ar[I])
for i in S[:40]: print("  %-14s aire %.3f px2 %.1f ecart %.1f en %s uv %s" % (noms[o[I[i]]], ar[I[i]], au[I[i]], e[g][i], c[i].round(2), (u[I[i]].mean(0) * n).round(0)))
k = np.linalg.norm(p.mean(1) - np.array([11.9, 2.9, -4.2]), axis=1) < 1.2

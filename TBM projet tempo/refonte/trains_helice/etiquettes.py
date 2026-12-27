# -*- coding: utf-8 -*-
"""liste des etiquettes (decals) d'un module : noeud, matiere, texture, place, taille reelle, zone de planche et densite px/mm"""
from pbr import *
for m in sys.argv[1:]:
    for s in charge_pbr([m]):
        if not s["dec"]: continue
        V, U = s["V"], s["UV"]; X = V.reshape(-1, 3); q = np.round(X / 2e-5).astype(np.int64); u, inv = np.unique(q, axis=0, return_inverse=True); J = inv.reshape(-1, 3)
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        e = np.concatenate([J[:, [0, 1]], J[:, [1, 2]]]); nc, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(u), len(u))), directed=False); lt = l[J[:, 0]]; t = tex(s["alb"]); h, w = t.shape[:2]
        for c in np.unique(lt):
            g = lt == c; x = V[g].reshape(-1, 3); y = U[g].reshape(-1, 2); a = np.linalg.norm(np.cross(V[g][:, 1] - V[g][:, 0], V[g][:, 2] - V[g][:, 0]), axis=1).sum() / 2; du = U[g][:, 1] - U[g][:, 0]; dv = U[g][:, 2] - U[g][:, 0]; au = np.abs(du[:, 0] * dv[:, 1] - du[:, 1] * dv[:, 0]).sum() / 2 * w * h; z = t[int(y[:, 1].min() % 1 * h):int(np.ceil(y[:, 1].max() % 1 * h)) + 1, int(y[:, 0].min() % 1 * w):int(np.ceil(y[:, 0].max() % 1 * w)) + 1]
            print("%-14s %-22s %-26s %3dt centre %s taille mm %s uv %.4f %.4f %.4f %.4f  %dx%d px  %.2f px/mm  alpha moyen %.0f" % (m, s["noeud"][:22], os.path.basename(s["alb"])[7:], g.sum(), x.mean(0).round(3), (1e3 * np.ptp(x, axis=0)).round(0), y[:, 0].min(), y[:, 1].min(), y[:, 0].max(), y[:, 1].max(), z.shape[1], z.shape[0], np.sqrt(au / (a * 1e6)), z[..., 3].mean() if z.size else -1))

# mesures avant / apres sur les formes : sens des sangles, assise dans le dossier, pieces qui flottent
import json, sys, numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
A = "refonte/porte6/atelier_mobilier/fus/"
def lit(f):
    Z = np.load(A + f); K = json.loads(str(Z["K"])); return Z["P"].astype(float), np.array([k["noeud"] for k in K])[Z["I"]], np.array([k["mat"] for k in K])[Z["I"]]
def comps(P, r=1e-5):
    q = np.round(P.reshape(-1, 3) / r).astype(np.int64); _, v = np.unique(q, axis=0, return_inverse=True); v = v.reshape(-1, 3); n = v.max() + 1; g = coo_matrix((np.ones(2 * len(v)), (np.r_[v[:, 0], v[:, 1]], np.r_[v[:, 1], v[:, 2]])), (n, n)); return connected_components(g, False)[1][v[:, 0]], v
def ech(P, pas=.004):
    e = np.concatenate([P.mean(1)[:, None], P[:, [0, 1, 2]], (P + P[:, [1, 2, 0]]) / 2], 1).reshape(-1, 3); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-20; return e, np.repeat(n, 7, 0)
for et in ("avant", "forme"):
    P, no, ma = lit(et + "_sieges.npz"); print("=====", et, len(P), "triangles")
    q = no == "CABINE_SANGLES_PASSAGERS"; S = P[q]; c, v = comps(S)
    for k in np.unique(c):
        T = S[c == k]; w = v[c == k]; T = T - T.reshape(-1, 3).mean(0); T0 = S[c == k]; e = np.sort(np.concatenate([w[:, :2], w[:, 1:], w[:, [2, 0]]]), 1); nb = np.unique(e, axis=0, return_counts=True)[1]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) / 2; ar = np.linalg.norm(n, axis=1).sum(); vol = (T.mean(1) * n).sum() / 3; ha = n[:, 1].sum()
        print("  sangle %2d  %4d tri  x %.2f..%.2f z %.2f  bords libres %d  epaisseur moyenne %.2f mm  aire vers le haut-bas %+.4f" % (k, len(T), *np.percentile(T0[..., 0], (0, 100)), T0[..., 2].mean(), (nb == 1).sum(), 2 * vol / ar * 1000 if (nb == 1).sum() < 60 else float("nan"), ha))
    for nom in ("CABINE_SIEGES_ARRIERE", "CABINE_SIEGES_PASSAGERS"):
        q = np.array([x.startswith(nom) for x in no]) & (ma == "cuir_clair") & (P[..., 0].mean(1) > 0); S = P[q]; c, v = comps(S, 1e-4); L = [(k, S[c == k]) for k in np.unique(c)]; L = [(k, T) for k, T in L if len(T) > 300]; bb = [(k, len(T), np.round(T.reshape(-1, 3).min(0), 2), np.round(T.reshape(-1, 3).max(0), 2)) for k, T in L]
        L.sort(key=lambda t: np.ptp(t[1][..., 1])); 
        if "-v" in sys.argv: print(nom, *bb, sep="\n   ")
        do = [T for k, T in L if np.ptp(T[..., 1]) > .35 and T[..., 1].min() < 0]; ass = [T for k, T in L if np.ptp(T[..., 2]) > .35 and np.ptp(T[..., 1]) < .3]
        if not do or not ass: print("  classement impossible", bb); continue
        D, A_ = np.concatenate(do), np.concatenate(ass); 
        if "PASSAGERS" in nom: D, A_ = [x * np.array([-1.0, 1.0, -1.0]) for x in (D, A_)]      # sieges du milieu tournes vers l'arriere : demi-tour, pour que l'avant du siege soit toujours +z
        p = np.unique(np.round(ech(A_)[0], 5), axis=0); p = p[p[:, 2] < D[..., 2].max() + .001]; prof = np.zeros(len(p)); a, b, g = D[:, 0], D[:, 1], D[:, 2]; nz = np.cross(b - a, g - a)[:, 2]; k_ = nz > 1e-12; a, b, g = a[k_], b[k_], g[k_]      # rayon vers l'avant : s'il touche par derriere la face avant du dossier, le point est dedans
        for i in range(0, len(p), 400):
            q_ = p[i:i + 400][:, None]; cr = lambda u, w: (w[:, 0] - u[:, 0]) * (q_[..., 1] - u[:, 1]) - (w[:, 1] - u[:, 1]) * (q_[..., 0] - u[:, 0]); w0, w1, w2 = cr(b, g), cr(g, a), cr(a, b); t_ = w0 + w1 + w2; de = (w0 >= 0) & (w1 >= 0) & (w2 >= 0); z_ = (w0 * a[:, 2] + w1 * b[:, 2] + w2 * g[:, 2]) / t_ - q_[..., 2]; prof[i:i + 400] = np.where(de & (z_ > 0) & (z_ < .10), z_, 0).max(1)
        dd = prof > .0003; dd.any() and print("     ou :", np.round(p[dd].min(0), 3), np.round(p[dd].max(0), 3), "profondeurs mm", np.round(np.percentile(prof[dd], (10, 50, 90)) * 1000, 1)); print("  %s : points de l'assise dans le dossier %d sur %d, plus profond %.1f mm" % (nom, dd.sum(), len(np.unique(np.round(ech(A_)[0], 5), axis=0)), 1000 * prof.max(initial=0)))
    n = len(P); c, v = comps(P, 1e-4); t = [];                                                # une piece flotte si rien d'autre ne passe a moins de 3 mm
    e, _ = ech(P); ce = np.repeat(c, 7); T = cKDTree(e)
    for k in np.unique(c):
        m = e[ce == k]; r = T.query_ball_point(m[:: max(1, len(m) // 400)], .004); lie = any((ce[np.array(x)] != k).any() for x in r)
        if not lie: j = np.where(c == k)[0]; t.append((no[j[0]], len(j), np.round(m.mean(0), 2).tolist()))
    print("  pieces a plus de 4 mm de toute autre :", len(t)); [print("     ", x) for x in t[:14]]

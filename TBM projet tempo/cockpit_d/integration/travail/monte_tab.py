import os, sys; os.environ["TBM960_COPIE"] = "final"; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/outils")
from tablette import *
t = Tablette(); V, K, N, M = [], [], [], []
for f in ["TBM960_%s_LOD0.gltf" % m for m in ["COCKPIT", *lieux.VUS_DU_POSTE]]: v, k, x, y = degage.triangles(f); V.append(v); K.append(k + len(N)); N += x; M += y
V, K = np.vstack(V), np.concatenate(K); g = (V[..., 2].max(1) > -146) & (V[..., 2].min(1) < -100) & (V[..., 1].max(1) > 8); sans = [i for i, x in enumerate(N) if M[i] in ("CKP_COLLISION", "CKP_OCCULTEUR", "CKP_PRISE") or "COLLISION" in x or x.startswith("TBM960_COL_")]; g &= ~np.isin(K, sans); V, K = V[g], K[g]; h = HAUT / np.linalg.norm(HAUT)
for m in (0, .05, .1, .15, .2, .3, .4):
    r = {}
    for n in ("TAB_SUPPORT", "TAB_GRIFFES", "TAB_CORPS"):
        A = t.pose(n, 100) + m * h; lo, hi = A.reshape(-1, 3).min(0) - .05, A.reshape(-1, 3).max(0) + .05; q = np.nonzero(((V.min(1) <= hi) & (V.max(1) >= lo)).all(1))[0]
        for i in (perce(A, V[q]) if len(q) else ()): z = (n, N[K[q[i]]], M[K[q[i]]]); r.setdefault(z, []).append(V[q[i]].mean(0).round(2).tolist())
    print(m, {k: (len(v), v[:2]) for k, v in r.items()}, flush=True)

"""soleil.py [fichier] : pare-soleil et leurs pieds contre le plafond : croisements, et ecart le plus petit de chaque piece"""
import sys, numpy as np, croise
f = sys.argv[1] if len(sys.argv) > 1 else "nappes.npz"; src = open("croise.py", encoding="utf8").read().replace("nappes.npz", f).split('if __name__')[0]; g = {}; exec(src, g); K = g["coque"]("b"); from scipy.spatial import cKDTree
def pts(T, n=6): i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1)); q = i + j <= n; a, b = i[q] / n, j[q] / n; return (T[:, None, 0] + a[None, :, None] * (T[:, 1] - T[:, 0])[:, None] + b[None, :, None] * (T[:, 2] - T[:, 0])[:, None]).reshape(-1, 3)
S = {k: t for k, t in K.items() if k[0].startswith("SUP_032")}; C = {k: t for k, t in K.items() if k[0] == "COQ_PLAFOND" and k[1] in ("pb", "pb_M")}; g["rapport"](S, {"/".join(k): t for k, t in C.items()}, f)
for kc, tc in C.items():
    d = cKDTree(pts(tc, 14))
    for k, t in S.items():
        if (t[:, :, 0].mean() > 0) == (kc[1] == "pb_M"): e, i = d.query(pts(t)); j = e.argmin(); print("  %-32s %-6s ecart %.2f mm en %s" % ("/".join(k), kc[1], e[j] * 25.4, d.data[i[j]].round(2)))

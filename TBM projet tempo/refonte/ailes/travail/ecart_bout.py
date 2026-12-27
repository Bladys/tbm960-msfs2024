import os, sys, math
os.environ["FAMILLE"] = "aile"; sys.path.insert(0, "refonte/atelier/commun"); import chemin
import numpy as np, cotes_aile as G, surface_aile as S
def charge(src):
    t = open(src, encoding="utf-8").read(); t = t[t.index("# ================================================================== 1. SURFACE"):t.index("# ==== FIN DE LA SURFACE")]; M = dict(np=np, G=G, S=S, math=math); exec(compile(t, src, "exec"), M); return M
A = charge("refonte/ailes/avant/pieces_aile_saumon.py"); B = charge("refonte/ailes/travail/saumon_essai.py"); _l = np.asarray(G.LIMITE_SAUMON, float); L = np.stack([-_l[:, 0], _l[:, 1]], 1)
if L is None:
    import re; t = open("refonte/atelier/aile/pieces_aile_saumon.py", encoding="utf-8").read(); print([l[:200] for l in t.splitlines() if "LIM =" in l or "LIM," in l or "import" in l and "LIM" in l][:5])
else:
    P0 = G.PEAU.point(np.stack([-L[:, 0], L[:, 1]], 1)); a = A["pt"](L[:, 0], L[:, 1]); b = B["pt"](L[:, 0], L[:, 1]); print("limite avec la peau : %d points, q %.1f a %.1f ; ecart mm avant max %.3f, apres max %.3f" % (len(L), L[:, 0].min(), L[:, 0].max(), 25.4 * np.linalg.norm(a - P0, axis=1).max(), 25.4 * np.linalg.norm(b - P0, axis=1).max()))
    k = np.argsort(-np.linalg.norm(b - P0, axis=1))[:5]; print("   pires", [(round(float(L[i, 0]), 2), round(float(L[i, 1]), 2), round(25.4 * float(np.linalg.norm(b[i] - P0[i])), 3)) for i in k])
q = np.arange(231, 266.1, .5); f = np.linspace(-1, 1, 161)
QQ, T = np.meshgrid(q, f, indexing="ij"); a, b = A["brut"](QQ, T), B["brut"](QQ, T); n = B["normale_brute"](QQ, T); e = 25.4 * ((b - a) * n).sum(-1); d = 25.4 * np.linalg.norm(b - a, axis=-1); i = np.unravel_index(np.abs(e).argmax(), e.shape); print("ecart normal mm : moyen %.2f, max %.2f a q %.1f tau %.2f ; deplacement max %.2f" % (np.abs(e).mean(), np.abs(e).max(), q[i[0]], f[i[1]], d.max()))
for x in (237.5, 240, 242, 243, 244, 245, 246, 247.5, 249, 252, 256, 260, 264): j = int(round((x - 231) / .5)); print("  q %.1f  nez %.2f  fuite %.2f  normal max %.2f a tau %.2f" % (x, d[j, 80], d[j, 0], np.abs(e[j]).max(), f[np.abs(e[j]).argmax()]))

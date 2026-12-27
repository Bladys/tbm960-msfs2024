import numpy as np, sys
from PIL import Image
Z = np.load(sys.argv[1]); D = lambda n: [Z["PEAU_%s_%s" % (n, k)] for k in ("V", "L", "uv", "N", "po", "fn")]
A, B = D("AV_G"), D("MI_G"); a0 = -170.5
def bord(q):
    V, L, uv, N, po, fn = q; m = np.abs(V[:, 2] - a0) < .004; i = np.nonzero(m)[0]; t = np.arctan2(V[i, 0], V[i, 1] - 6); return i[np.argsort(t)], np.sort(t)
for n, q in (("AV", A), ("MI", B)):
    i, t = bord(q); V, L, uv, N, po, fn = q; r = np.hypot(V[i, 0], V[i, 1] - 6); print(n, len(i), "a", np.unique(V[i, 2].round(4))); 
    lp = [np.nonzero(L == j)[0] for j in i[:4]]; print("  normales aux coins", [N[l].round(3).tolist() for l in lp[:2]])
    f = np.isin(L, i); fc = np.unique(po[f]); print("  faces touchant le bord", len(fc), "normales face a", np.round(fn[fc][:, 2], 3)[:12], "nb faces de chant", int((np.abs(fn[fc][:, 2]) > .7).sum()))
ia, ta = bord(A); ib, tb = bord(B); P, Q = A[0][ia], B[0][ib]; d = np.linalg.norm(P[:, None] - Q[None], axis=2); print("AV->MI mm", (d.min(1) * 25.4).round(2)[:60]); print("MI->AV mm", (d.min(0) * 25.4).round(2)[:60])
T = sys.argv[2]
for nom, tex, q, i in (("AV", "TBM960_FUSELAGE_AV", A, ia), ("MI", "TBM960_FUSELAGE_MI", B, ib)):
    V, L, uv, N, po, fn = q
    for c in ("ALBD", "COMP"):
        im = np.asarray(Image.open("%s/%s_%s.png" % (T, tex, c)).convert("RGB")).astype(int); H = im.shape[0]
        l = [np.nonzero(L == j)[0][0] for j in i]; x = np.clip((uv[l, 0] * H).astype(int), 0, H - 1); y = np.clip(((1 - uv[l, 1]) * H).astype(int), 0, H - 1); print(nom, c, H, "au bord", im[y, x][:40:3].tolist())

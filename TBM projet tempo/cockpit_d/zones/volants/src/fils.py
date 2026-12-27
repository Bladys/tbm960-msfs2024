# -*- coding: utf-8 -*-
"""Fil de la forme basse, vu par les cameras des photos (faces tournees vers la camera)."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from apercu import *
from PIL import ImageDraw
def fils(gr, im, k, b, larg=1000):
    s = larg / (b[2] - b[0]); I = Image.new("RGB", (larg, int((b[3] - b[1]) * s)), (30, 32, 36)); d = ImageDraw.Draw(I); F = []
    for P, inv, col in gr:
        X = FV.en_H(P.reshape(-1, 3) * ([1, 1, 1] if im != "N" else [k, 1, 1]), im, k); q = ((FV.pH2(im, X) - b[:2]) * s).reshape(P.shape[0], P.shape[1], 2); X = X.reshape(P.shape); a, c, e, f = X[:-1, :-1], X[:-1, 1:], X[1:, 1:], X[1:, :-1]; n = np.cross(e - a, f - c) * (-1 if inv else 1) * (-1 if im == "N" and k < 0 else 1); ce = (a + c + e + f) / 4; vu = (n * (FV.CAMS[im] - ce)).sum(-1) > 0; di = np.linalg.norm(ce - FV.CAMS[im], axis=-1)
        for i, j in zip(*np.nonzero(vu)): F.append((-di[i, j], [tuple(q[i, j]), tuple(q[i, j + 1]), tuple(q[i + 1, j + 1]), tuple(q[i + 1, j])], col))
    for _, p, col in sorted(F, key=lambda x: x[0]): d.polygon(p, fill=col, outline=(235, 240, 245))
    return I
if __name__ == "__main__":
    z = np.load(FV.V + "travail/grille_bas.npz"); A, pil, nez = z["A"], z["pil"], z["nez"]; G = []
    for sx in (1, -1): m = np.array([sx, 1, 1]); G += [(A * m, sx < 0, (70, 78, 92)), (pil * m, sx < 0, (60, 100, 90)), (nez[:, ::-1] * m, sx < 0, (110, 80, 60))]
    c = np.cross(A[5, 1] - A[5, 0], A[6, 0] - A[5, 0]) @ (A[5, 0] - A[5].mean(0)); print("sens du tube", c)
    if c < 0: G = [(P, not i, q) for P, i, q in G]
    a = fils(G, "E", 1, (2850, 1400, 3480, 1840)); b = fils(G, "N", -1, (800, 110, 1080, 420), 700); c = fils(G, "E", 1, (1840, 1270, 3540, 2560), 1000); e = fils(G, "E", -1, (3850, 1840, 4600, 2550), 700)
    W = Image.new("RGB", (1700, max(a.size[1], b.size[1]) + max(c.size[1], e.size[1]))); W.paste(a, (0, 0)); W.paste(b, (1000, 0)); y = max(a.size[1], b.size[1]); W.paste(c, (0, y)); W.paste(e, (1000, y)); W.save(Z + "fils.png"); print(W.size)

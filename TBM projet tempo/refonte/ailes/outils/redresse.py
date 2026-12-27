# -*- coding: utf-8 -*-
"""Redresse les photos de l'aile nue N101NX (TBM 700, meme aile) dans le plan (x, a) : homographie calee sur les plaques de visite, les purges, le bouchon et le spoiler dont les places sont connues.
Rend une image a 8 px par pouce, x croissant vers la gauche de l'image pour le dessous gauche... ; quadrillage tous les 10 pouces."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); sys.path[:0] = [A + "/aile", A + "/commun"]
import cotes_aile as G
T = G.TRAPPES_RONDES; pl = lambda i: (T[i][0], T[i][1]); PU = G.PURGES
D = os.path.join(A, "..", "..", "ailes", "recherche", "volets_photos", "bas_N101NX")
_l = lambda f, x: float(f(x))
PHOTOS = {
    "b632": ("aile_LH_2066632.jpg", [((761, 647), pl(13)), ((573, 651), pl(12)), ((389, 654), pl(11)), ((194, 653), pl(10)), ((181, 476), pl(4)), ((299, 370), PU[0]), ((876, 611), PU[1])], (28, 104, -178, -126)),
    "b626": ("aile_LH_2066626.jpg", [((1162, 601), pl(11)), ((952, 598), pl(10)), ((954, 415), pl(4)), ((599, 434), pl(3)), ((318, 449), pl(2)), ((15, 464), pl(1)), ((1091, 300), PU[0]), ((462, 595), pl(8)), ((184, 606), pl(7))], (66, 180, -178, -126)),
    "b622": ("aile_LH_2066622.jpg", [((457, 457), pl(0)), ((752, 438), pl(1)), ((1044, 422), pl(2)), ((611, 579), pl(6)), ((897, 569), pl(7)), ((1196, 559), pl(8))], (126, 234, -178, -126)),
    "b630": ("aile_LH_2066630.jpg", [((208, 315), pl(12)), ((808, 309), pl(13))], (30, 66, -154, -126)),
}
XH = lambda x, f: (x, _l(f, x))
PHOTOS["h676"] = ("aile_RH_extrados_2066676.jpg", [((299, 457), (G.BOUCHON["x"], G.BOUCHON["a"])), ((291, 374), XH(196.4, G.SPOILER_AR)), ((524, 353), XH(148.6, G.SPOILER_AR)), ((524, 366), XH(148.6, G.SPOILER_AV)), ((291, 386), XH(196.4, G.SPOILER_AV)), ((692, 299), XH(110.3, G.LEVRE)), ((1105, 248), XH(29.7, G.LEVRE)), ((707, 516), XH(110.3, G.BOUDIN_H)), ((1121, 514), XH(29.7, G.BOUDIN_H)), ((274, 343), XH(199.2, G.LEVRE))], (28, 210, -192, -128))
PHOTOS["h677"] = ("aile_RH_2066677.jpg", [((965, 86), XH(29.7, G.LEVRE)), ((978, 730), XH(29.7, G.BOUDIN_H)), ((2, 188), XH(110.8, G.LEVRE)), ((30, 722), XH(110.3, G.BOUDIN_H)), ((0, 330), (110.3, -168.6)), ((977, 258), (29.7, -171.9))], (28, 114, -192, -128))
PHOTOS["h628"] = ("aile_LH_2066628.jpg", [((219, 106), XH(29.7, G.LEVRE)), ((1213, 333), (110.3, -168.2)), ((1217, 735), XH(110.3, G.BOUDIN_H)), ((193, 757), XH(29.7, G.BOUDIN_H)), ((190, 617), (30.1, -143.95)), ((409, 618), (47.0, -143.95))], (28, 118, -192, -128))


def homographie(P, Q):
    P, Q = np.asarray(P, float), np.asarray(Q, float); mp, mq = P.mean(0), Q.mean(0); sp, sq = P.std(), Q.std(); p, q = (P - mp) / sp, (Q - mq) / sq; A_ = []
    for (x, y), (u, v) in zip(p, q): A_ += [[x, y, 1, 0, 0, 0, -u * x, -u * y, -u], [0, 0, 0, x, y, 1, -v * x, -v * y, -v]]
    H = np.linalg.svd(np.array(A_))[2][-1].reshape(3, 3); Tp = np.array([[1 / sp, 0, -mp[0] / sp], [0, 1 / sp, -mp[1] / sp], [0, 0, 1]]); Tq = np.array([[sq, 0, mq[0]], [0, sq, mq[1]], [0, 0, 1]]); return Tq @ H @ Tp


def app(H, P): P = np.asarray(P, float).reshape(-1, 2); q = np.c_[P, np.ones(len(P))] @ H.T; return q[:, :2] / q[:, 2:]


def main(cle, sortie, ppi=10.0, contraste=1.0):
    f, C, (x0, x1, a0, a1) = PHOTOS[cle]; im = Image.open(os.path.join(D, f)).convert("RGB"); P, Q = [c[0] for c in C], [c[1] for c in C]
    if len(C) == 2:                                                              # deux plaques seulement : similitude (vue de face)
        p, q = np.array(P, float), np.array(Q, float); zp, zq = complex(*(p[1] - p[0])), complex(*(q[1] - q[0])); m = zq.conjugate() / zp; w0 = complex(*q[0]).conjugate() - m * complex(*p[0]); H = np.array([[m.real, -m.imag, w0.real], [-m.imag, -m.real, -w0.imag], [0, 0, 1]])
    else: H = homographie(P, Q)
    r = np.linalg.norm(app(H, P) - np.array(Q, float), axis=1); print(cle, "ecarts (in)", np.round(r, 2)); Hi = np.linalg.inv(H)
    W, Ht = int((x1 - x0) * ppi), int((a1 - a0) * ppi); X = np.arange(W) / ppi; gauche = True; g = np.stack(np.meshgrid(x1 - X, a1 - np.arange(Ht) / ppi), -1).reshape(-1, 2); q = app(Hi, g); S = np.asarray(im, np.float32); u, v = np.clip(q[:, 0], 0, im.width - 1.01), np.clip(q[:, 1], 0, im.height - 1.01); i, j = u.astype(int), v.astype(int); fu, fv = (u - i)[:, None], (v - j)[:, None]
    B = S[j, i] * (1 - fu) * (1 - fv) + S[j, i + 1] * fu * (1 - fv) + S[j + 1, i] * (1 - fu) * fv + S[j + 1, i + 1] * fu * fv; hors = (q[:, 0] < 0) | (q[:, 0] > im.width - 1) | (q[:, 1] < 0) | (q[:, 1] > im.height - 1); B[hors] = 0; B = B.reshape(Ht, W, 3)
    if contraste > 1:                                                            # contraste local : divise par la moyenne voisine
        from scipy import ndimage as ND
        m = ND.gaussian_filter(B, (ppi * 1.2, ppi * 1.2, 0)); B = np.clip(150 + (B - m) * contraste, 0, 255)
    o = Image.fromarray(B.astype(np.uint8)); d = ImageDraw.Draw(o); fo = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15)
    for x in range(int(np.ceil(x0 / 10)) * 10, int(x1) + 1, 10): u = (x1 - x) * ppi; d.line([(u, 0), (u, Ht)], fill=(0, 140, 255), width=1); d.text((u + 2, 1), str(x), font=fo, fill=(0, 70, 220))
    for a in range(int(np.ceil(a0 / 10)) * 10, int(a1) + 1, 10): v = (a1 - a) * ppi; d.line([(0, v), (W, v)], fill=(0, 140, 255), width=1); d.text((2, v + 1), str(a), font=fo, fill=(0, 70, 220))
    o.save(sortie, quality=92); print(o.size); return H


if __name__ == "__main__": main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 10.0, float(sys.argv[4]) if len(sys.argv) > 4 else 1.0)

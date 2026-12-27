import sys; sys.path.insert(0, ".")
import numpy as np, math, photos as PH, cales as CA
from mobiles import *
TH = dict(E=16.45, D=15.8, B=-11.65, V=15.75, J=15)
def proj(im, X): return PH.proj(im, X) if im in "EDBAF" else CA.proj2(im, X)
def cam(im): return PH.rayon(im, [(0, 0)])[0] if im in "EDBAF" else CA.rayon2(im, [(0, 0)])[0]
G = np.stack(np.meshgrid(np.linspace(.01, .99, 393), np.arange(0, 1, 1 / 720), indexing="ij"), -1).reshape(-1, 2); SP, SN = S(G), Nor(G)
def sur(im, px):
    """point de la surface du pommeau vu au pixel"""
    M = m_levier(TH[im]); X = app(M, SP); n = SN @ (M[:3, :3] * MM).T; c = np.asarray(cam(im), float).ravel(); v = ((c - X) * n).sum(1) > 0; q = proj(im, X); o = []
    for p in np.atleast_2d(px): d = np.where(v, ((q - p) ** 2).sum(1), 1e18); k = d.argmin(); o.append((SP[k], SN[k], G[k], math.sqrt(d[k])))
    return o
if __name__ == "__main__":
    print("TO/GA bouton :", {im: proj(im, app(m_levier(TH[im]), C_TOGA[None])).round(0).tolist() for im in "EDBV"})
    V0 = lambda x, y: (380 + x / 4, 20 + y / 4)
    for nom, L in (("AT DISC V : bas gauche, bas droite, haut gauche, haut droite", ((322, 246), (512, 212), (330, 224), (508, 195))), ("TO/GA V : T bas, T haut, A bas, A haut", ((92, 440), (132, 432), (92, 330), (133, 318))), ("fleche V : pointe, bas, haut", ((42, 380), (72, 422), (72, 342)))):
        print(nom)
        for p, n, ab, e in sur("V", [V0(*q) for q in L]): print("   ", p.round(1), n.round(2), ab.round(3), "ecart px %.1f" % e)
    D0 = lambda x, y: (2410 + (x - 952) / 6, 2405 + y / 6); print("GA sur D : G gauche bas, G droite, A haut droite")
    for p, n, ab, e in sur("D", [D0(*q) for q in ((1062, 135), (1135, 125), (1165, 70), (1095, 160))]): print("   ", p.round(1), n.round(2), ab.round(3), "ecart px %.1f" % e)

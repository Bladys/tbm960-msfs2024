"""camera hls corrigee localement (correction d'image d'ordre 2 calee sur limite, glace, couture, bouton, bouche) : ph3(X) -> px hls_bas, rh3(px) -> rayon"""
import numpy as np, camhls as H
from crete2 import *
_u = np.load("hls_corr2.npy").reshape(6, 2)
b2h = lambda q: np.array([q[0] / 2.5, 520 + q[1] / 2.5])
def _B(q): x, y = (q[..., 0] - 850) / 400, (q[..., 1] - 700) / 400; return np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], -1)
def ph3(X): q = (H.phls(X) - [0, 520]) * 2.5; return q + _B(q) @ _u
def rh3(px):
    px = np.array(px, float); q = px.copy()
    for _ in range(30): q = px - _B(q) @ _u
    return H.rhls(b2h(q))
def plan(px, x): o, d = rh3(px); t = (x - o[0]) / d[0]; return o + t * d
if __name__ == "__main__":
    f = lambda P: "(a %.2f y %.2f)" % (P[2], P[1])
    print("verif", ph3(np.array([[23.58, 6.05, -124.45]])).round(0), plan((865, 684), 23.58).round(2))
    for x in (22.3, 22.6, 22.9, 23.2):
        A, B = plan((455, 903), x), plan((800, 682), x); print("x %.1f filet" % x, f(A), f(B), "pente %.1f deg long %.2f" % (np.degrees(np.arctan2(B[1] - A[1], B[2] - A[2])), np.linalg.norm(B - A)), "bout av", f(plan((835, 700), x)), "bas av", f(plan((735, 792), x)), "coupe ar", f(plan((640, 800), x)), "ar", f(plan((420, 955), x)), "bas ar", f(plan((450, 978), x)), f(plan((500, 975), x)))
    for x in (23.4, 23.7, 24.0): print("x %.1f rosace" % x, *[f(plan(p, x)) for p in ((440, 853), (380, 985), (435, 985))], "| dessus noir", f(plan((462, 868), x)), f(plan((600, 795), x)), f(plan((790, 681), x)))
    for x in (23.6, 23.9): print("x %.1f PULL" % x, *[f(plan(p, x)) for p in ((660, 632), (690, 632), (690, 600), (740, 587), (770, 600), (795, 660), (740, 612), (775, 660))])
    for x in (23.4, 23.7): print("x %.1f HOLD" % x, *[f(plan(p, x)) for p in ((803, 676), (838, 622), (888, 596), (925, 620), (938, 655), (828, 686), (850, 645), (888, 624), (912, 635), (925, 662))], "bague", *[f(plan(p, x)) for p in ((865, 684), (870, 748), (832, 725), (905, 665), (895, 655))])

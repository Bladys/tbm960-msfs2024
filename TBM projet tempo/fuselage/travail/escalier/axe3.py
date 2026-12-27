from axe2 import *
import axe
PT2 = []
for P, f, t, piv in ((AV[1:], 8.05, 0, None), (AV[1:], 7.11, 0, None), (AR[1:], -8.05, 0, None), (AR[1:], -7.11, 0, None), (MI, 6.5, tb[0], K.P1), (MI, -6.5, tb[0], K.P1), (BA, 6.6, tb[1], K.P2), (BA, -6.6, tb[1], K.P2)):
    q = h(P, f); q = q if piv is None else F.applique(K.tourne(piv, t), q); PT2.append(q)
PT2 = np.concatenate(PT2); axe.PT = PT2
for u in (-1.2, -1.1, -1.0):
    for th in (134, 135, 136, 137, 138, 139, 140):
        q, *e = axe.bilan([u, .72, 5.4, -.8, th], True); print(u, th, [round(float(x.max()), 2) for x in e], "x max depasse en", np.round(q[e[0].argmax()], 1), "x min", np.round(q[e[2].argmax()], 1))

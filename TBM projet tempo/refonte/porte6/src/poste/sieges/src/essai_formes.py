# -*- coding: utf-8 -*-
import sys, time; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
from cuirs import *
O = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/travail/"
def nap(F, ts, qs, ret=False, pose=None):
    T, Q = np.meshgrid(ts, qs, indexing="ij"); G = (lambda t, q: pose(F(t, q))) if pose else F; P = G(T, Q).reshape(-1, 3); f = grille(len(ts), len(qs), ret); return P, np.vstack([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
L = []; beige = (222, 212, 202); bleu = (30, 90, 170); gris = (150, 148, 146)
def ajoute(P, tri, col, lisse_=True):
    n = np.zeros_like(P); fn = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]])
    for i in range(3): np.add.at(n, tri[:, i], fn)
    n = u(n); L.append((P, tri, n[tri] if lisse_ else None, col))
def coussin(c, pose=None):
    r = c.sens < 0
    ts = np.linspace(0, c.L, 90)
    for a, b, k, col in ((-2, -1, 14, beige), (-1, 1, 24, (214, 204, 194)), (1, 2, 14, beige), (-3, -2, 12, bleu), (2, 3, 12, bleu)): ajoute(*nap(c.dessus, ts, np.linspace(a, b, k), r, pose), col)
    F = c.flanc; ajoute(*nap(F, ts, np.linspace(0, 1, 10), r, pose), beige); G = lambda t, w: F(t, w) * np.array([-1, 1, 1]); ajoute(*nap(G, ts, np.linspace(0, 1, 10), not r, pose), beige)
a, d = assise(), dossier(); coussin(a); coussin(d, pose_dossier); q = Coque(d); ajoute(*nap(q.S, np.linspace(-30, 640, 60), np.linspace(-1, 1, 50), False, pose_dossier), gris); h = AppuieTete()
ajoute(*nap(h.bande, np.linspace(0, .86, 70), np.linspace(-1, 1, 16), True, pose_dossier), beige)
for sg in (1, -1): ajoute(*nap(lambda r, t: h.joue(np.sin(r * np.pi / 2), t) * np.array([sg, 1, 1]), np.linspace(1, 0, 14), np.linspace(0, 1, 90), sg < 0, pose_dossier), (205, 195, 186))
print("profil assise", a.L, "dossier", d.L)
c = (0, 60, 120)
if __name__ == "__main__":
    import sys
    v = {"34": (900, 520, 1300), "cote": (1900, 100, 100), "face": (0, 420, 1700), "dos": (-700, 520, -1500), "dessus": (0, 1800, 160)}
    from PIL import Image
    I = [vue(L, e, c, haut=(0, 1, 0) if k != "dessus" else (0, 0, 1), f=2.6, L=620, H=760) for k, e in v.items()]; w = Image.new("RGB", (620 * 3, 760 * 2), "white")
    for i, im in enumerate(I): w.paste(im, (620 * (i % 3), 760 * (i // 3)))
    w.save(O + "formes1.jpg", quality=92)

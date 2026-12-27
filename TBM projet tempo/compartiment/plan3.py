"""Lecture directe en pixels de l'image de la video : projection d'un point du modele, intersection d'un rayon avec un plan quelconque du modele."""
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import mesure as M
import numpy as np
def proj(im, P): return np.round(M.pj(M.Q[im], M.vraie(P), im), 1)
def ray(im, u):
    c, d = M.rayon(im, np.array(u, float)); a, b = np.array(c, float), np.array(c, float) + 50 * np.array(d, float); a[2], b[2] = M.SM(-3.85 - a[2]), M.SM(-3.85 - b[2]); return a, (b - a) / np.linalg.norm(b - a)
def plan(im, u, p0, n): o, d = ray(im, u); p0, n = np.array(p0, float), np.array(n, float); return o + d * ((p0 - o) @ n) / (d @ n)
def tri(L):
    A, b = np.zeros((3, 3)), np.zeros(3); R = [ray(i, u) for i, u in L.items()]
    for o, d in R: m = np.eye(3) - np.outer(d, d); A += m; b += m @ o
    X = np.linalg.solve(A, b); return X, [round(float(np.linalg.norm(np.cross(X - o, d))), 2) for o, d in R]
def q(box, W, X, Y): k = W / (box[2] - box[0]); return box[0] + X / k, box[1] + Y / k      # pixel d'un gros plan -> pixel de l'image
B874, B906, B877 = (290, 620, 520, 860), (440, 520, 700, 800), (420, 330, 940, 640)

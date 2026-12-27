# -*- coding: utf-8 -*-
"""redresse la photo N2PD (ou ho / dh) sur un plan du repere local de l'escalier : redresse.py <n2|ho|dh> <plan> <valeur> <u0,u1,v0,v1> <px par pouce> sortie.jpg
plan w : axes u, v (vu de l'arriere si w > 0 : l'exterieur a gauche ; option m pour miroir) ; plan v : axes f (vers la droite = arriere) et u"""
import sys, numpy as np, calage as C
from PIL import Image, ImageDraw
V = C.W + "/fuselage/recherche/photos/vues/"
q = np.load("calage.npy"); G, w, c, ph, pd = C.decode(q)
SRC = {"n2": [(V + "n2pd_pied.png", 814.4, 4270., 1.6), (V + "n2pd_marches.png", 651., 3720., 1.0625)], "ho": [(C.W + "/fuselage/vues_fus/ho_escalier.jpg", 0, 0, 1.)], "dh": [(C.W + "/fuselage/vues_fus/dh_escalier.jpg", 0, 0, 1.)]}
def px(v, P):
    if v == "n2":
        R = C.rx("z", c[5]) @ C.rx("x", c[4]) @ C.rx("y", c[3]); X = (P - c[:3]) @ R.T; return np.stack([1920 + c[6] * X[..., 0] / X[..., 2], 2880 + c[6] * X[..., 1] / X[..., 2]], -1)
    R, o = C.pose(ph if v == "ho" else pd); return C.projv("ho_escalier" if v == "ho" else "dh_escalier", P @ R.T + o)
def prend(v, U):
    out = np.zeros(U.shape[:2] + (3,)); fait = np.zeros(U.shape[:2], bool)
    for f, x0, y0, k in SRC[v]:
        A = np.asarray(Image.open(f).convert("RGB"), float); X, Y = (U[..., 0] - x0) * k, (U[..., 1] - y0) * k; ok = (X > 1) & (Y > 1) & (X < A.shape[1] - 2) & (Y < A.shape[0] - 2) & ~fait
        xi, yi = np.where(ok, X, 1).astype(int), np.where(ok, Y, 1).astype(int); fx, fy = (np.where(ok, X, 1) - xi)[..., None], (np.where(ok, Y, 1) - yi)[..., None]
        B = A[yi, xi] * (1 - fx) * (1 - fy) + A[yi, xi + 1] * fx * (1 - fy) + A[yi + 1, xi] * (1 - fx) * fy + A[yi + 1, xi + 1] * fx * fy; out[ok] = B[ok]; fait |= ok
    return out
def carte(v, plan, val, z, k, s, miroir=False):
    a0, a1, b0, b1 = z; na, nb = int((a1 - a0) * k), int((b1 - b0) * k); a = a0 + (np.arange(na) + .5) / k; b = b1 - (np.arange(nb) + .5) / k; A, B = np.meshgrid(a, b)
    if plan == "w": P = np.stack([A, B, np.full_like(A, -val)], -1)
    elif plan == "v": P = np.stack([B, np.full_like(A, val), -A], -1)      # abscisse = w (arriere a droite), ordonnee = u
    else: u0, v0, ang = val; t = np.radians(ang); P = np.stack([u0 + B * np.cos(t), v0 + B * np.sin(t), -A], -1)      # plan incline contenant w : ordonnee = distance le long de la pente
    I = prend(v, px(v, P)).astype(np.uint8); im = Image.fromarray(I)
    if miroir: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    d = ImageDraw.Draw(im); f = (255, 0, 255)
    for t in np.arange(np.ceil(a0), a1): X = (t - a0) * k if not miroir else na - (t - a0) * k; d.line([(X, 0), (X, 14 if t % 5 == 0 else 7)], fill=f); d.text((X + 2, 0), "%d" % t, fill=f)
    for t in np.arange(np.ceil(b0), b1): Y = (b1 - t) * k; d.line([(0, Y), (14 if t % 5 == 0 else 7, Y)], fill=f); d.text((2, Y), "%d" % t, fill=f)
    im.save(s, quality=92); print(s, im.size)
if __name__ == "__main__":
    a = sys.argv; val = float(a[3]) if "," not in a[3] else [float(x) for x in a[3].split(",")]; carte(a[1], a[2], val, [float(x) for x in a[4].split(",")], float(a[5]), a[6], "m" in a[7:])

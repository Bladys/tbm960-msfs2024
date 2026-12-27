import sys, json
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
W = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad'; D = W + '/relecture_nez/moteur'
CAM = json.load(open(W + '/compartiment/cams9.json')); S = np.array([1, 1, 1.03413]); T = np.array([0, 0, 1.280])
def proj(n, P):
    """points (x, y, a) du modele -> pixels de l'image redressee (sans distorsion) et profondeur"""
    c = CAM[n]; P = np.atleast_2d(np.array(P, float)) * S + T; Q = (P - np.array(c['C'])) @ np.array(c['R']).T; return np.c_[Q[:, 0] / Q[:, 2] * c['f'] + c['cx'], Q[:, 1] / Q[:, 2] * c['f'] + c['cy'], Q[:, 2]]
def rayon(n, u):
    """pixel redresse -> origine et direction dans le repere du modele"""
    c = CAM[n]; d = np.array(c['R']).T @ np.array([(u[0] - c['cx']) / c['f'], (u[1] - c['cy']) / c['f'], 1.0]); o = (np.array(c['C']) - T) / S; d = d / S; return o, d / np.linalg.norm(d)
def plan(n, u, axe, v):
    """intersection du rayon avec le plan x, y ou a = v"""
    o, d = rayon(n, u); k = 'xya'.index(axe); return o + d * (v - o[k]) / d[k]
def triangule(L):
    A, b = np.zeros((3, 3)), np.zeros(3)
    for n, u in L.items():
        o, d = rayon(n, u); M = np.eye(3) - np.outer(d, d); A += M; b += M @ o
    X = np.linalg.solve(A, b); return X, {n: float(np.linalg.norm(proj(n, X)[0, :2] - u)) for n, u in L.items()}
def photo(n):
    if n == '865':
        g, d = Image.open(W + '/compartiment/video/865g.jpg').convert('RGB'), Image.open(W + '/compartiment/video/865d.jpg').convert('RGB'); ph = Image.new('RGB', (1676, 943)); ph.paste(g, (0, 0)); ph.paste(d, (int(1200 * 1152 / 2640), 0)); return ph
    return Image.open(W + '/compartiment/video/%s.jpg' % n).convert('RGB')
def redresse(n, x0, y0, x1, y1, k=1.0):
    c = CAM[n]; f, cx, cy, k1 = c['f'], c['cx'], c['cy'], c['k1']; A = np.asarray(photo(n), float); w, h = round((x1 - x0) * k), round((y1 - y0) * k)
    X, Y = np.meshgrid(x0 + (np.arange(w) + .5) / k, y0 + (np.arange(h) + .5) / k); xu, yu = (X - cx) / f, (Y - cy) / f; xd, yd = xu.copy(), yu.copy()
    for _ in range(8): q = 1 - k1 * (xd ** 2 + yd ** 2); xd, yd = xu / q, yu / q
    return np.stack([map_coordinates(A[..., i], [yd * f + cy - .5, xd * f + cx - .5], order=1, cval=255) for i in range(3)], -1)
def modele(n, x0, y0, x1, y1, k=1.0, pre='v'):
    c = CAM[n]; M = np.asarray(Image.open(D + '/%s%s.png' % (pre, n)).convert('RGB'), float); kx, ky = M.shape[1] / c['taille'][0], M.shape[0] / c['taille'][1]; w, h = round((x1 - x0) * k), round((y1 - y0) * k)
    X, Y = np.meshgrid(x0 + (np.arange(w) + .5) / k, y0 + (np.arange(h) + .5) / k); return np.stack([map_coordinates(M[..., i], [Y * ky - .5, X * kx - .5], order=1, cval=255) for i in range(3)], -1)

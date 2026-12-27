# -*- coding: utf-8 -*-
"""Douze cameras calees (neuf de cams9.json, trois du relecteur), photos redressees, triangulation, planches."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
from scipy.spatial.transform import Rotation as Ro
W = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad'; D = W + '/nez3/arriere'; RM = W + '/relecture_nez/moteur'
CAM = json.load(open(W + '/compartiment/cams9.json')); S = np.array([1, 1, 1.03413]); T = np.array([0, 0, 1.280])
for n, v in json.load(open(RM + '/cams_872.json')).items():
    CAM[n] = dict(taille=[1655, 938], f=v[6], cx=v[7], cy=v[8], k1=0.0, R=Ro.from_rotvec(v[:3]).as_matrix().tolist(), C=v[3:6])
json.dump(CAM, open(D + '/outils/cams12.json', 'w'))


def proj(n, P):
    """points (x, y, a) -> pixels de l'image redressee et profondeur"""
    c = CAM[n]; P = np.atleast_2d(np.array(P, float)) * S + T; Q = (P - np.array(c['C'])) @ np.array(c['R']).T; return np.c_[Q[:, 0] / Q[:, 2] * c['f'] + c['cx'], Q[:, 1] / Q[:, 2] * c['f'] + c['cy'], Q[:, 2]]


def rayon(n, u):
    c = CAM[n]; d = np.array(c['R']).T @ np.array([(u[0] - c['cx']) / c['f'], (u[1] - c['cy']) / c['f'], 1.0]); o = (np.array(c['C']) - T) / S; d = d / S; return o, d / np.linalg.norm(d)


def plan(n, u, axe, v):
    o, d = rayon(n, u); k = 'xya'.index(axe); return o + d * (v - o[k]) / d[k]


def tri(L):
    """{camera: (u, v)} -> point (x, y, a), ecart en pixels par camera"""
    A, b = np.zeros((3, 3)), np.zeros(3)
    for n, u in L.items():
        o, d = rayon(n, u); M = np.eye(3) - np.outer(d, d); A += M; b += M @ o
    X = np.linalg.solve(A, b); return X, {n: round(float(np.linalg.norm(proj(n, X)[0, :2] - u)), 1) for n, u in L.items()}


def brute(n):
    if n in ('872', '880', '892'): return Image.open(RM + '/w%s.png' % n).convert('RGB')
    if n == '865':
        g, d = Image.open(W + '/compartiment/video/865g.jpg').convert('RGB'), Image.open(W + '/compartiment/video/865d.jpg').convert('RGB'); ph = Image.new('RGB', (1676, 943)); ph.paste(g, (0, 0)); ph.paste(d, (int(1200 * 1152 / 2640), 0)); return ph
    return Image.open(W + '/compartiment/video/%s.jpg' % n).convert('RGB')


def photo(n, x0, y0, x1, y1, k=1.0):
    """Morceau de la photo redressee, agrandi k fois, coordonnees de l'image redressee."""
    c = CAM[n]; f, cx, cy, k1 = c['f'], c['cx'], c['cy'], c['k1']; A = np.asarray(brute(n), float); w, h = round((x1 - x0) * k), round((y1 - y0) * k)
    X, Y = np.meshgrid(x0 + (np.arange(w) + .5) / k, y0 + (np.arange(h) + .5) / k); xu, yu = (X - cx) / f, (Y - cy) / f; xd, yd = xu.copy(), yu.copy()
    for _ in range(8): q = 1 - k1 * (xd ** 2 + yd ** 2); xd, yd = xu / q, yu / q
    return Image.fromarray(np.clip(np.stack([map_coordinates(A[..., i], [yd * f + cy - .5, xd * f + cx - .5], order=3 if k > 1.5 else 1, mode='nearest') for i in range(3)], -1), 0, 255).astype(np.uint8))


def modele(n, x0, y0, x1, y1, k=1.0, dossier=None):
    """Meme morceau dans le rendu Blender m_<n>.png."""
    c = CAM[n]; M = Image.open((dossier or D + '/vues') + '/m_%s.png' % n).convert('RGB'); kx, ky = M.width / c['taille'][0], M.height / c['taille'][1]
    return M.crop((round(x0 * kx), round(y0 * ky), round(x1 * kx), round(y1 * ky))).resize((round((x1 - x0) * k), round((y1 - y0) * k)), Image.LANCZOS)


def gradue(im, x0, y0, k, coul=(255, 0, 255)):
    d = ImageDraw.Draw(im); pas = next((p for p in (2, 5, 10, 20, 50, 100, 200) if p * k > 60), 200); x1, y1 = x0 + im.width / k, y0 + im.height / k
    for v in range(int(x0 // pas + 1) * pas, int(x1), pas): u = (v - x0) * k; d.line([(u, 0), (u, 9)], fill=coul, width=2); d.text((u + 3, 0), str(v), fill=coul)
    for v in range(int(y0 // pas + 1) * pas, int(y1), pas): u = (v - y0) * k; d.line([(0, u), (9, u)], fill=coul, width=2); d.text((12, u - 6), str(v), fill=coul)
    return im


def cote(ims, vertical=False, ec=6):
    if vertical: o = Image.new('RGB', (max(i.width for i in ims), sum(i.height for i in ims) + ec * (len(ims) - 1)), 'white'); y = 0
    else: o = Image.new('RGB', (sum(i.width for i in ims) + ec * (len(ims) - 1), max(i.height for i in ims)), 'white'); y = 0
    for i in ims:
        o.paste(i, (0, y) if vertical else (y, 0)); y += (i.height if vertical else i.width) + ec
    return o


if __name__ == '__main__':
    # cam.py zoom <camera> x0 y0 x1 y1 k sortie [m=dossier] : photo redressee graduee, et rendu du modele a cote
    a = sys.argv; n = a[2]; b = tuple(map(float, a[3:7])); k = float(a[7]); L = [gradue(photo(n, *b, k), b[0], b[1], k)]
    if len(a) > 9: L.append(gradue(modele(n, *b, k, None if a[9] == 'm' else a[9]), b[0], b[1], k))
    o = cote(L, vertical=(b[2] - b[0]) > 1.6 * (b[3] - b[1])); o.save(D + '/img/' + a[8]); print(a[8], o.size)

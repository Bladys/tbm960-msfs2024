# sur.py : contours d'une famille (forme haute) sur une photo calee, sans remonter toute la scene. Cameras : E, D, 03e, 05c
import sys, json, io, contextlib, math; sys.dont_write_bytecode = True
Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/"; sys.path[:0] = [Z + "travail", Z + "src"]
import numpy as np, ortho as O
from lobe import inv
from PIL import Image
R_ = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/images/"
POSE = {"frein": (-319.3, -41.23), "statique": (316.6, -43.2)}; INCL = math.radians(5.0)
def monde(nom, V, incl=None):                            # mm du repere incline (axe du bouton = Z) -> pouces H
    u, v = POSE[nom]; P0 = O.H_de("bas", np.array([u]), np.array([v]), 0.0)[0]; V = np.atleast_2d(np.asarray(V, float)); c, s = math.cos(INCL if incl is None else incl), math.sin(INCL if incl is None else incl)
    return P0 + np.c_[-V[:, 0], V[:, 1] * c + V[:, 2] * s, V[:, 1] * s - V[:, 2] * c] / 25.4
def camera(k):
    if k in ("E", "D", "A", "B"): return (lambda P: O.proj(O.C[k], O.Pinv(P))), inv(O.C[k][:3]), O.photo(k)
    g = {}; av = sys.argv
    if k == "05c":
        sys.argv = ["cal05c.py"]
        with contextlib.redirect_stdout(io.StringIO()): exec(open(Z + "travail/cal05c.py", encoding="utf-8").read().split("S=[]")[0], g)
        p = np.array(json.load(open(Z + "travail/cal05c.json"))[0]); pr = g["proj"]; near = np.array([8, 9, 13, 7]); d = (g["Q"] - pr(p, g["X"]))[near].mean(0); im = R_ + "05c_bas_droit_prise_statique.png"
    else:
        sys.argv = ["frein_03e.py"]; t = open(Z + "travail/frein_03e.py", encoding="utf-8").read().replace("sys.argv=[\"cal03e.py\",\"-17.8\"]", "sys.argv=[\"cal03e.py\",\"-17.8\"]")
        with contextlib.redirect_stdout(io.StringIO()): exec(t, g)
        p = g["CAMS"]["centre libre"]; pr = g["proj"]; loc = g["loc"]; m = g["m"]; d = (m - pr(p, O.H_de("bas", loc[:, 0], loc[:, 1], 0.0))).mean(0); im = [R_ + f for f in __import__("os").listdir(R_) if f.startswith("03e")][0]
    sys.argv = av; return (lambda P: pr(p, P) + d), p[:3], np.asarray(Image.open(im).convert("RGB")).astype(float)
def dessine(k, nom, pieces, cadre, z, gam=1.6, epais=1, cam=None):
    """pieces : [(V mm locaux, faces, couleur)] ; cadre en pixels de la photo ; rend (image nue, image avec contours)"""
    pr, c0, ph = cam or camera(k); x0, y0, x1, y1 = cadre; W, H = int((x1 - x0) * z), int((y1 - y0) * z); from scipy.ndimage import map_coordinates
    X, Y = np.meshgrid(x0 + (np.arange(W) + .5) / z, y0 + (np.arange(H) + .5) / z); im = np.stack([map_coordinates(ph[..., i], [Y - .5, X - .5], order=1, mode="nearest") for i in range(3)], 2) / 255; im = np.clip(im, 0, 1) ** (1 / gam)
    ZB = np.full((H, W), np.inf); ID = np.zeros((H, W), int); NO = np.zeros((H, W, 3)); 
    for no, (V, F, col) in enumerate(pieces, 1):
        T = np.array([(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)]); P = monde(nom, V); p = (pr(P) - (x0, y0)) * z; d = np.linalg.norm(P - c0, axis=1); A, B, C = p[T[:, 0]], p[T[:, 1]], p[T[:, 2]]; N = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
        for i in range(len(T)):
            a0, b0 = np.maximum(np.floor(np.minimum(np.minimum(A[i], B[i]), C[i])).astype(int), 0); a1, b1 = np.minimum(np.ceil(np.maximum(np.maximum(A[i], B[i]), C[i])).astype(int) + 1, (W, H))
            if a1 <= a0 or b1 <= b0: continue
            D = (B[i, 0] - A[i, 0]) * (C[i, 1] - A[i, 1]) - (B[i, 1] - A[i, 1]) * (C[i, 0] - A[i, 0])
            if abs(D) < 1e-9: continue
            XX, YY = np.meshgrid(np.arange(a0, a1) + .5, np.arange(b0, b1) + .5); w1 = ((XX - A[i, 0]) * (C[i, 1] - A[i, 1]) - (YY - A[i, 1]) * (C[i, 0] - A[i, 0])) / D; w2 = ((B[i, 0] - A[i, 0]) * (YY - A[i, 1]) - (B[i, 1] - A[i, 1]) * (XX - A[i, 0])) / D; g = (w1 >= -1e-6) & (w2 >= -1e-6) & (w1 + w2 <= 1 + 1e-6)
            if not g.any(): continue
            dz = d[T[i, 0]] * (1 - w1 - w2) + d[T[i, 1]] * w1 + d[T[i, 2]] * w2; s = np.s_[b0:b1, a0:a1]; r = g & (dz < ZB[s]); ZB[s][r] = dz[r]; ID[s][r] = no; NO[s][r] = N[i]
    ar = np.zeros((H, W), bool); pl = np.zeros((H, W)); Zp = np.where(np.isfinite(ZB), ZB, 0)
    ar[:-1] |= ID[1:] != ID[:-1]; ar[:, :-1] |= ID[:, 1:] != ID[:, :-1]; ar[:-1] |= (np.abs(Zp[1:] - Zp[:-1]) > .05) & (ID[1:] > 0) & (ID[:-1] > 0); ar[:, :-1] |= (np.abs(Zp[:, 1:] - Zp[:, :-1]) > .05) & (ID[:, 1:] > 0) & (ID[:, :-1] > 0)
    if epais > 1: from scipy.ndimage import binary_dilation; ar = binary_dilation(ar, iterations=epais - 1)
    lum = np.array([.35, .75, .55]); lum /= np.linalg.norm(lum); omb = np.clip((NO * (np.array([.45, .7, -.55]) / np.linalg.norm([.45, .7, -.55]))).sum(2), 0, 1); modele = np.where((ID > 0)[..., None], (.18 + .75 * omb)[..., None] * np.ones(3), im); modele[ar] = [0, 1, .35]
    out = im.copy(); out[ar] = [0, 1, .35]; f = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); return f(im), f(out), f(modele)

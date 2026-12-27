# -*- coding: utf-8 -*-
"""Mesures seulement : cuir des poignees releve a plat (mm) d'apres une photo calee. Rend une image interne et l'espacement des points, des rides et des cellules."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from projette import *
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
from scipy.interpolate import PchipInterpolator
Image.MAX_IMAGE_PIXELS = None; PH = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/images/"; SO = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
ST = np.array([4.0, 4.15, 4.5, 5.1, 5.8, 6.5, 7.5, 8.2, 8.9, 9.1]); SA = np.array([69., 70, 76, 91, 101, 105, 97, 91, 86, 85]); seam = PchipInterpolator(ST, SA)
def plat(im, fich, k, sx, t0=4.15, t1=9.0, px=10., demi=26.):
    """image (long de la couture, travers) en px par mm ; centre : la couture"""
    q, vu, d = vue(im, k, sx); i = np.nonzero((tt >= t0) & (tt <= t1))[0]; T = tt[i]; A = np.radians(seam(T)); P = M[i]; n = len(th); w = np.arange(-n // 2, n // 2)
    L = []; Q = []; W = []; Y = []; ks = np.degrees(A) / 360 * n
    for r in range(len(i)):
        c = np.array([np.interp((ks[r] + w) % n, np.arange(n + 1), np.r_[P[r, :, a], P[r, 0, a]]) for a in range(3)]).T; e = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; e -= np.interp(0, w, e); u = np.arange(-demi, demi, 1 / px); f = lambda z: np.interp(np.interp(u, e, w) + ks[r], np.arange(-n, 2 * n + 1), np.r_[z, z, z, z[:1]]); Q.append(np.c_[f(q[i[r], :, 0]), f(q[i[r], :, 1])]); W.append(f(vu[i[r]].astype(float))); L.append(np.array([np.interp(0, w, c[:, a]) for a in range(3)]))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(L), axis=0), axis=1))]; ss = np.arange(0, s[-1], 1 / px); Q, W = np.array(Q), np.array(W); g = lambda Z: np.array([np.interp(ss, s, Z[:, j]) for j in range(Z.shape[1])]).T; X, Y, V_ = g(Q[..., 0]), g(Q[..., 1]), g(W)
    I = np.asarray(Image.open(PH + fich).convert("RGB")).astype(np.float32); O = np.stack([map_coordinates(I[..., c], [Y, X], order=3, mode="nearest") for c in range(3)], -1); ech = np.hypot(np.gradient(X, axis=0), np.gradient(Y, axis=0)) * px, np.hypot(np.gradient(X, axis=1), np.gradient(Y, axis=1)) * px; O[V_ < .5] = 0; return O, V_ > .5, ss, ech
if __name__ == "__main__":
    R_ = {}
    for nom, a in {"E_g_ext": ("E", "01b_planche_FHAHF_plein_jour.jpg", 1, 1), "E_g_int": ("E", "01b_planche_FHAHF_plein_jour.jpg", 1, -1)}.items():
        O, V_, ss, e = plat(*a); print(nom, O.shape, "longueur %.0f mm" % ss[-1], "px photo par mm : long %.1f, travers %.1f" % (np.median(e[0][V_]), np.median(e[1][V_])), "visible", V_.mean().round(2)); Image.fromarray(np.clip(O, 0, 255).astype(np.uint8)).save(SO + "plat_%s.png" % nom); np.savez_compressed(SO + "plat_%s.npz" % nom, O=O.astype(np.uint8), V=V_)

import numpy as np, os, geo as G, rend as R, vue as V
np.set_printoptions(precision=3, suppress=True); MOD = "../sortie/model"
A_, B_ = R.avion(), R.avion(MOD); nt = len(np.concatenate(A_.M)); t = np.empty(nt, object)
for deb, k, mod, nd, (i, pr), nom, mat in A_.T: t[deb:deb + k] = nom
for cam in ("PILOTE_VFR", "PILOTE_IFR", "PILOTE_ATTERRISSAGE"):
    a, b = R.image(A_, cam, None, 1600, 900)[1], R.image(B_, cam, None, 1600, 900)[1]; k = (b[..., 0] >= nt) & (a[..., 0] >= 0); n = t[a[..., 0].astype(int)[k]]; (x, y, z), (tan, cap), zoom = R.CAM[cam]; o = G.OEIL + np.array([-x, y, z]); g = np.tan(np.arctan(zoom * 3.3125) / 2); h, p = np.radians(cap), np.radians(tan); f = np.array([-np.sin(h) * np.cos(p), np.sin(p), np.cos(h) * np.cos(p)]); r = np.array([-np.cos(h), 0, -np.sin(h)]); u = np.cross(r, f)
    yy, xx = np.nonzero(k); d = f + r * (((xx + .5) / 1600 * 2 - 1) * g * 16 / 9)[:, None] + u * ((1 - (yy + .5) / 450) * g)[:, None]; d /= np.linalg.norm(d, axis=1)[:, None]; q = o + d * a[yy, xx, 3][:, None]; noms = sorted(set(n))
    pan = (n == "CABINE_MESH"); print(cam, noms, "| CABINE_MESH", pan.sum(), "" if not pan.any() else "bornes %s %s, pixels x %d-%d y %d-%d" % (q[pan].min(0), q[pan].max(0), xx[pan].min(), xx[pan].max(), yy[pan].min(), yy[pan].max()), "| planche (z > -2,95) :", int((q[:, 2] > -2.95).sum()))
    s = (b[..., 0] >= nt) & (a[..., 0] < 0)
    if s.any(): Y, X_ = np.nonzero(s); j = Y.argmin(); e = f + r * ((X_ + .5) / 1600 * 2 - 1)[:, None] * g * 16 / 9 + u * ((1 - (Y + .5) / 450) * g)[:, None]; e /= np.linalg.norm(e, axis=1)[:, None]; print("     dehors cache : site le plus haut %.1f deg, cap de %.0f a %.0f" % (np.degrees(np.arcsin(e[:, 1])).max(), np.degrees(np.arctan2(-e[:, 0], e[:, 2])).min(), np.degrees(np.arctan2(-e[:, 0], e[:, 2])).max()))

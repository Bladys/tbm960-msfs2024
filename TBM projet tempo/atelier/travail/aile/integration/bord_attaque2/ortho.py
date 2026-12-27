"""ortho.py : vues redressees (RIAT 700A des deux ailes, D-FBNV aile droite) autour d'un point (x, a), avec les cercles attendus. Lecture seule des cameras de recherche/cotes."""
import sys, importlib.util; sys.dont_write_bytecode = True
s = importlib.util.spec_from_file_location("od", "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/ortho_dessous.py"); od = importlib.util.module_from_spec(s); s.loader.exec_module(od)
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates, gaussian_filter
C, B = od.C, od.B; U = sys.argv[1]
xr = np.load(C + "riat_cam2.npy"); xf = np.load(C + "fb_cam.npy"); R = B + "TBM700A_XO125_RIAT2019_dessous_train_rentre_6720.jpg"; Fb = B + "TBM940_D-FBNV_2025-09-24_dessous_train_sorti_4032.jpg"
CAM = dict(riat_g=(R, xr[:7], od.rotR, xr[7], xr[8], -1), riat_d=(R, xr[:7], od.rotR, xr[7], xr[9], 1), fbnv_d=(Fb, xf[:7], od.rotF, xf[7], xf[8], 1)); IM = {}
def vue(n, x, a, l, h, k=40, cercles=(), croix=(), lisse=1.0, contraste=30):
    """k px par pouce ; x vers la droite = bout d'aile, a vers le haut = nez ; l, h en pouces"""
    src, p, rot, z0, fl, sg = CAM[n]
    if src not in IM: IM[src] = np.asarray(Image.open(src).convert("RGB")).astype(float)
    im = IM[src]; H, W = im.shape[:2]; X = x + (np.arange(int(l * k)) / k - l / 2); Aa = a + h / 2 - np.arange(int(h * k)) / k; XX, AA = np.meshgrid(X, Aa); Y = XX * .0254; arm = (43.25 - AA) * .0254; z = od.zinf(arm.ravel(), Y.ravel(), z0, fl); q = od.proj(p, np.c_[arm.ravel(), sg * Y.ravel(), z], rot, W, H)
    o = np.stack([map_coordinates(im[..., c], [q[:, 1], q[:, 0]], order=1).reshape(XX.shape) for c in range(3)], -1); g = gaussian_filter(o.mean(-1), lisse * k / 10); m = gaussian_filter(g, k * 1.6); sd = np.sqrt(gaussian_filter((g - m) ** 2, k * 2.5)) + .8; L = np.clip(128 + contraste * (g - m) / sd, 0, 255)
    e = np.linalg.norm(np.diff(od.proj(p, np.array([[(43.25 - a) * .0254, sg * x * .0254, z.mean()], [(43.25 - a) * .0254, sg * (x + 1) * .0254, z.mean()], [(42.25 - a) * .0254, sg * x * .0254, z.mean()]]), rot, W, H)[[1, 0, 2]], axis=0), axis=1)
    lo, hi = np.percentile(o, [.5, 99.5]); A_ = Image.fromarray(np.uint8(np.clip((o - lo) / (hi - lo + 1), 0, 1) ** .8 * 255)); B_ = Image.fromarray(np.uint8(L)).convert("RGB")
    for I in (A_, B_):
        d = ImageDraw.Draw(I); P = lambda u, v: ((u - x + l / 2) * k, (a + h / 2 - v) * k)
        for cx, ca, D in cercles:
            t = np.linspace(0, 2 * np.pi, 73); r = D / 50.8
            for i in range(0, 72, 3): d.line([P(cx + r * np.cos(t[i]), ca + r * np.sin(t[i])), P(cx + r * np.cos(t[i + 1]), ca + r * np.sin(t[i + 1]))], fill=(255, 40, 40), width=2)
        for cx, ca in croix: u, v = P(cx, ca); d.line([(u - 9, v), (u + 9, v)], fill=(255, 40, 40), width=1); d.line([(u, v - 9), (u, v + 9)], fill=(255, 40, 40), width=1)
        for i in range(int(np.ceil(x - l / 2)), int(x + l / 2) + 1): u, v = P(i, a - h / 2); d.line([(u, v - (12 if i % 5 == 0 else 5)), (u, v)], fill=(255, 210, 0)); (d.text((u + 2, v - 14), str(i), fill=(255, 210, 0)) if i % 5 == 0 else None)
        for i in range(int(np.ceil(a - h / 2)), int(a + h / 2) + 1): u, v = P(x - l / 2, i); d.line([(0, v), (12 if i % 5 == 0 else 5, v)], fill=(255, 210, 0)); (d.text((14, v - 6), str(i), fill=(255, 210, 0)) if i % 5 == 0 else None)
    O = Image.new("RGB", (A_.width, A_.height * 2 + 6)); O.paste(A_, (0, 0)); O.paste(B_, (0, A_.height + 6)); return O, e

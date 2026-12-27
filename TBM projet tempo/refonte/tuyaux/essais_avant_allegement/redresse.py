# -*- coding: utf-8 -*-
"""Redresse une image de la video le long d'un axe droit : abscisse t en long, rayon r en travers (pouces), avec quadrillage. On y lit directement le profil d'un raccord."""
from atelier import *
import pieces_alentour as PA
from scipy import ndimage as ND


def bande(vue, P0, axe, t0, t1, rmax, res=90):
    im = np.asarray(Image.open(VD + "v%s.png" % vue).convert("RGB")).astype(float); axe = norme(axe); o = mire.oeil(vue); W = int((t1 - t0) * res); H = int(2 * rmax * res); T_ = np.linspace(t0, t1, W); R_ = np.linspace(rmax, -rmax, H); G = np.zeros((H, W, 2))
    for i, t in enumerate(T_):
        c = np.asarray(P0) + axe * t; cs = H2S(c[None])[0]; v = cs - o; v = np.array([v[0], v[1], -v[2]]); n = norme(np.cross(axe, v)); n = n if n[1] > 0 else -n
        # point de tangence d'un cylindre de rayon r : le regard touche la silhouette en c + r n (a peu pres, l'oeil est loin)
        G[:, i] = pix(vue, H2S(c + n * R_[:, None]))[0]
    return np.stack([ND.map_coordinates(im[..., k], [G[..., 1], G[..., 0]], order=1, mode="nearest") for k in range(3)], -1), T_, R_


def planche(L, sortie, res=90, clair=.8):
    """L : [(titre, vue, P0, axe, t0, t1, rmax)]"""
    ims = []; f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 13)
    for titre, vue, P0, axe, t0, t1, rm in L:
        a, _, _ = bande(vue, P0, axe, t0, t1, rm, res); im = Image.fromarray(np.uint8(255 * (np.clip(a, 0, 255) / 255) ** clair)); d = ImageDraw.Draw(im)
        for t in np.arange(math.ceil(t0 * 2) / 2, t1 + 1e-6, .5):
            x = (t - t0) * res; e = abs(t - round(t)) < 1e-6; d.line((x, 0, x, im.height), fill=(0, 200, 255) if e else (0, 110, 140)); d.text((x + 2, 1), "%g" % t, fill=(255, 255, 0), font=f)
        for r in np.arange(-math.floor(rm * 4) / 4, rm + 1e-6, .25):
            y = (rm - r) * res; e = abs(r - round(r)) < 1e-6; d.line((0, y, im.width, y), fill=(255, 0, 255) if e else (150, 90, 0)); d.text((1, y - 15), "%.2g" % r, fill=(255, 200, 200), font=f)
        o = Image.new("RGB", (im.width, im.height + 18), "white"); o.paste(im, (0, 18)); ImageDraw.Draw(o).text((3, 0), titre + "  " + vue, fill="black", font=f); ims.append(o)
    o = Image.new("RGB", (max(i.width for i in ims), sum(i.height + 4 for i in ims)), "white"); y = 0
    for i in ims: o.paste(i, (0, y)); y += i.height + 4
    o.save(sortie, quality=94); print(sortie[-24:], o.size); return o.size


if __name__ == "__main__":
    Q = PA._q2(); C2, Z = Q[:3, 3], Q[:3, 2]; b0, b1 = PA._bas(47.2), PA._bas(37.4)
    planche([("rotule 1 sous la vanne carree (C1, D1)", v, PA.C1, PA.D1, .8, 6.0, 1.5) for v in ("906", "874", "877")], REF + "b_c1.jpg", 130)
    planche([("axe de la vanne horizontale", v, C2, Z, -11, -2, 1.6) for v in ("906", "874", "877")], REF + "b_q_av.jpg", 130)
    planche([("axe de la vanne horizontale", v, C2, Z, -3, 9.6, 1.6) for v in ("906", "874", "877")], REF + "b_q_ar.jpg", 115)
    planche([("branche verticale", v, C2, -Q[:3, 1], .6, 7, 1.2) for v in ("906", "874", "877")], REF + "b_v.jpg", 150)
    planche([("ligne basse", v, b0, b1 - b0, -1, 10.5, 1.1) for v in ("906", "874", "877")], REF + "b_b.jpg", 125)
    planche([("au-dessus de la vanne carree", v, PA.C1, PA.D1, -7, 0, 1.6) for v in ("906", "874", "877")], REF + "b_c0.jpg", 120)

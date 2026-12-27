# -*- coding: utf-8 -*-
"""sonde.py : profondeur sous la peau, le long de la normale, des pieces interieures actuelles (relevees sur photos par l'atelier de l'exterieur). Sert de gabarit a la retopologie."""
from noyau import *
from coupe import charge
from PIL import Image, ImageDraw
E = charge()
def rayons(O, Dn, noms, tmax=12.0, lot=400):
    """premiere distance t > 0 le long de O + t Dn ; indice de piece"""
    V = np.concatenate([E[n][0][E[n][1]] for n in noms]); I = np.concatenate([np.full(len(E[n][1]), i) for i, n in enumerate(noms)]); a, e1, e2 = V[:, 0], V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]; T_ = np.full(len(O), np.inf); K = np.full(len(O), -1)
    for i in range(0, len(O), lot):
        o, d = O[i:i + lot, None], Dn[i:i + lot, None]; p = np.cross(d, e2[None]); det = (e1[None] * p).sum(2); ok = np.abs(det) > 1e-9; inv = np.where(ok, 1 / np.where(ok, det, 1), 0); s = o - a[None]; u = (s * p).sum(2) * inv; q = np.cross(s, e1[None]); v = (d * q).sum(2) * inv; t = (e2[None] * q).sum(2) * inv; h = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 1e-4) & (t < tmax); t = np.where(h, t, np.inf); k = t.argmin(1); m = t[np.arange(len(k)), k]; T_[i:i + lot] = m; K[i:i + lot] = np.where(np.isfinite(m), I[k], -1)
    return T_, K
def carte(noms, s_, a_, d0=-9.0):
    A, B = np.meshgrid(s_, a_, indexing="ij"); P = peau(A, B, d0).reshape(-1, 3); N = norm_peau(A, B).reshape(-1, 3); t, k = rayons(P, N, noms); return (d0 + t).reshape(A.shape), k.reshape(A.shape)
if __name__ == "__main__":
    noms = ["PP_GARNITURE_HAUT", "PP_GARNITURE_BAS", "PP_ACCOUDOIR", "PP_BORDS_EMBRASURE", "PP_HABILLAGE_CLAIR", "PP_HABILLAGE_GRIS", "PP_PEAU", "VITRE_PILOTE", "PP_CADRE", "PP_LEVIER_INT", "PP_BAGUE_BOUTON"]
    s_ = np.arange(20, 63, .25); a_ = np.arange(-150, -111, .25); D_, K = carte(noms, s_, a_); np.savez("sonde_porte.npz", D=D_, K=K, s=s_, a=a_); ech = 6
    im = np.zeros(D_.shape + (3,), np.uint8); g = np.clip((-D_ - .0) / 7.0, 0, 1); im[..., 0] = (255 * (1 - g)).astype(np.uint8); im[..., 1] = (255 * (1 - np.abs(g - .4) * 1.4)).clip(0, 255).astype(np.uint8); im[..., 2] = (255 * g).astype(np.uint8); im[~np.isfinite(D_)] = 0
    q = np.floor(-D_ / .5); b = np.zeros(D_.shape, bool); b[1:] |= q[1:] != q[:-1]; b[:, 1:] |= q[:, 1:] != q[:, :-1]; im[b] = (im[b] * .55).astype(np.uint8)
    I = Image.fromarray(im.transpose(1, 0, 2)[::-1]).resize((len(s_) * ech, len(a_) * ech), Image.NEAREST); d = ImageDraw.Draw(I)
    for s in range(20, 63, 5): d.text(((s - 20) * 4 * ech, 2), str(s), fill="white")
    for a in range(-150, -111, 5): d.text((2, (-111.25 - a) * 4 * ech), str(a), fill="white")
    for i in range(0, len(s_), 10):
        for j in range(0, len(a_), 10):
            if np.isfinite(D_[i, j]): d.text((i * ech, (len(a_) - 1 - j) * ech), "%.1f" % -D_[i, j], fill="black")
    I.save("images/sonde_porte.png"); print(I.size)

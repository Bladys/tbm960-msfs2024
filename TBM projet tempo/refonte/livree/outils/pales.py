# -*- coding: utf-8 -*-
"""Pales : retire le logo Hartzell et les bouts blancs (le noir de la pale est prolonge), pose sur la face avant l'emblème rouge cercle de blanc et le trait jaune, en pouces reels sur la pale. Le petit tiret jaune de la face arriere reste."""
import numpy as np
import avion as A, decor as D, uvmap as U, peintre as PE

CENTRE, DEMI, CERCLE = (1594.5, 1992.5), (132.5, 217.5), 34                                  # emblème en texels 4K : exactement l'ovale en relief de l'ancien autocollant (4,36 x 2,65 po, rayon 27,0 po = 0,60 du bout, comme sur 03_Avant) ; cercle blanc de 0,34 po
RHO_TRAIT, EP_TRAIT = 41.9, .43                                                              # trait jaune : 90,2 % de l'envergure visible, 14 px sur 1115


def pale():
    """une pale dans son repere : (rho, tau, z) en pouces et UV"""
    L = A.complet(modules=("TBM960_HELICE",), garde=lambda a, b, c, d: d == "TBM960_HELICE_ALBD.png", tour_helice=0.); z = L.UV[..., 0].max(1) < .53; P, N, uv = L.P[z], L.N[z], L.UV[z]; Q = (P - A.AXE[:3, 3] / A.IN) @ A.AXE[:3, :3]; c = Q.mean(1); ang = np.degrees(np.arctan2(c[:, 1], c[:, 0])); far = np.hypot(c[:, 0], c[:, 1]) > 25; a0 = np.median(ang[far & (np.abs(ang - ang[far][0]) < 20)]); d = np.abs((ang - a0 + 180) % 360 - 180) < 34
    er = np.array([np.cos(np.radians(a0)), np.sin(np.radians(a0)), 0]); et = np.array([-er[1], er[0], 0]); return np.stack([Q[d] @ er, Q[d] @ et, Q[d][..., 2]], 2), uv[d]


def verifie(n):
    """les constantes en texels ne valent que si la pale a toujours la meme disposition : le centre de l'embleme doit etre au rayon 27,0 po, sinon arret net"""
    P, uv = pale(); M, ok = PE.affines(P, uv); C = U.remplit(uv, n); t = C[int(CENTRE[1]), int(CENTRE[0])]; assert t >= 0, "disposition UV de la pale changee : revoir CENTRE, tapis et noircit dans pales.py"
    p = CENTRE[0] / n * M[t, 0] + CENTRE[1] / n * M[t, 1] + M[t, 2]; assert abs(p[0] - 27.0) < .3, "embleme au rayon %.1f po au lieu de 27,0 : disposition UV de la pale changee" % p[0]


def tapis(x, l):
    """carreau de peinture noire de la pale (lignes 900 a 1700, colonnes 1160 a 2140), replie en miroir : remplit une fenetre sans couture"""
    z = x[900:1700, 1160:2140]; h, w = l; i = np.arange(h) % (2 * z.shape[0]); j = np.arange(w) % (2 * z.shape[1]); i = np.where(i < z.shape[0], i, 2 * z.shape[0] - 1 - i); j = np.where(j < z.shape[1], j, 2 * z.shape[1] - 1 - j); return z[i][:, j]


def noircit(a, c):
    """bouts blancs et autocollant Hartzell remplaces par le noir de la pale ; le bord d'attaque metallique et l'occlusion restent"""
    y1, x0, x1 = 700, 1067, 2146; A_, C_ = a[:y1, x0:x1], c[:y1, x0:x1]; T, G = tapis(a, A_.shape[:2]).astype(float), tapis(c, A_.shape[:2]); pm = 1 - C_[..., 2:3] / 255.; l = A_.astype(int).max(2); clair = (l > 48) & (C_[..., 2] < 200); A_[clair] = np.round(T * pm + 149. * (1 - pm))[clair].astype(np.uint8); g = clair & (C_[..., 2] < 40); C_[..., 1][g] = G[..., 1][g]
    y0, y1, x0, x1 = 1755, 2230, 1430, 1775; A_, C_ = a[y0:y1, x0:x1], c[y0:y1, x0:x1]; T, G = tapis(a, A_.shape[:2]), tapis(c, A_.shape[:2]); h, w = A_.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; f = np.clip(np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) / 14., 0, 1)[..., None]; A_[:] = np.round(A_ * (1 - f) + T * f); C_[..., 1:2] = np.round(C_[..., 1:2] * (1 - f) + G[..., 1:2] * f)


def peint(a, c, sur=4, bavard=True):
    """a : ALBD 4096 ; c : COMP 4096 (0.7.0) ou 2048 (helice refaite le 25/12/2026) ; la pale garde ses UV"""
    if c.shape[0] * 2 == a.shape[0]:
        d = np.repeat(np.repeat(c, 2, 0), 2, 1); e = d.copy(); r = peint(a, d, sur, bavard); k = c.shape[0]; w = (d != e).any(2).reshape(k, 2, k, 2).any((1, 3)); c[w] = np.round(d.reshape(k, 2, k, 2, 3).mean((1, 3)))[w].astype(np.uint8); return r
    n = a.shape[0]; assert c.shape[0] == n == 4096; verifie(n); noircit(a, c); lin = D.lin(np.arange(256)).astype(np.float32); o = (np.arange(sur) + .5) / sur; du, dv = [k.ravel() for k in np.meshgrid(o, o)]; srgb = lambda q: np.round(np.where(q <= .0031308, q * 12.92, 1.055 * np.power(np.maximum(q, 1e-9), 1 / 2.4) - .055) * 255).astype(np.uint8)
    yy, xx = np.mgrid[int(CENTRE[1] - DEMI[1] - 3):int(CENTRE[1] + DEMI[1] + 4), int(CENTRE[0] - DEMI[0] - 3):int(CENTRE[0] + DEMI[0] + 4)]; yy, xx = yy.ravel(), xx.ravel(); u, v = xx[:, None] + du - CENTRE[0], yy[:, None] + dv - CENTRE[1]; k = lambda e: (u / (DEMI[0] - e)) ** 2 + (v / (DEMI[1] - e)) ** 2 < 1; r = k(CERCLE); w = k(0) & ~r; R_, B = r.mean(1)[:, None], w.mean(1)[:, None]; a[yy, xx] = srgb(lin[a[yy, xx]] * (1 - R_ - B) + R_ * D.lin(D.ROUGE) + B * D.lin(D.BLANC))
    P, uv = pale(); M, ok = PE.affines(P, uv); C = U.remplit(uv, n); q = uv.mean(1) * n; face = (q[:, 0] > 1100) & (q[:, 0] < 2146) & (q[:, 1] < 1000); E = PE.etend_vite(C, 20, face); yy, xx = np.nonzero((E[300:760] >= 0) & face[np.maximum(E[300:760], 0)]); yy += 300; t = M[E[yy, xx]]; u, v = (xx[:, None] + du) / n, (yy[:, None] + dv) / n; rho = u * t[:, 0, 0][:, None] + v * t[:, 1, 0][:, None] + t[:, 2, 0][:, None]; J = (np.abs(rho - RHO_TRAIT) < EP_TRAIT / 2).mean(1)[:, None] * (c[yy, xx, 2:3] < 128); g = J[:, 0] > 0; a[yy[g], xx[g]] = srgb(lin[a[yy[g], xx[g]]] * (1 - J[g]) + J[g] * D.lin(D.JAUNE))
    if bavard: tc = C[int(CENTRE[1]), int(CENTRE[0])]; m = M[tc]; p = CENTRE[0] / n * m[0] + CENTRE[1] / n * m[1] + m[2]; print("   pale : emblème au rayon %.1f po sur %.1f, %.2f x %.2f po ; trait jaune au rayon %.1f po, lignes %d a %d, %d texels" % (p[0], P[..., 0].max(), 2 * DEMI[1] / n * np.linalg.norm(m[1]), 2 * DEMI[0] / n * np.linalg.norm(m[0]), RHO_TRAIT, yy[g].min(), yy[g].max(), g.sum()))


if __name__ == "__main__":
    import rendu as R
    from PIL import Image
    a = np.array(Image.open(R.NOIR + "/TBM960_HELICE_ALBD.png")); c = np.array(Image.open(R.NOIR + "/TBM960_HELICE_COMP.png")); peint(a, c); Image.fromarray(np.concatenate([a[:2400, 0:2200], c[:2400, 0:2200]], 1)).resize((1650, 900), Image.LANCZOS).save(A.TRAVAIL + "/pales_tex.png")

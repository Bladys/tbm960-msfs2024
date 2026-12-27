# -*- coding: utf-8 -*-
"""Cuirs du module cabine_meubles : passe de relief de la planche G, entre la cuisson et la peinture.
       <python avec numpy, scipy, Pillow> relief_meubles.py <dossier de travail>
Lit meubles_position.npy et les cartes cuites, puis ajoute a meubles_normale.png, meubles_ao.png, meubles_orm.png et meubles_couleur.png :
  1. ce que le cuir fait de lui-meme : ondulations tres lentes, rides fines et obliques par plages (cible du joueur) ;
  2. ce que les coutures lui font : sillon sous le fil, petits plis de tension en travers, le long des surpiqures et des bords roules.
Memes lois et memes pas que relief_sieges.py : parois, accoudoirs et sieges sont le meme cuir. Le grain fin reste celui du carreau CUIR.
Les cartes cuites d'origine sont gardees (meubles_*_cuite.png) : la passe se relance autant de fois qu'on veut. Lignes : coutures.json, ecrit par coutures.py depuis le module."""
import json, math, os, sys, time
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from scipy import ndimage as ND
from scipy.spatial import cKDTree
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ICI = os.path.dirname(os.path.abspath(__file__)); SF = os.path.normpath(os.path.join(ICI, "..", "..", "avion", "src", "fuselage"))
IN = 25.4
CUIRS = ("z_cuir_paroi", "z_cuir_ebene")                  # finitions de finitions.py qui recoivent le relief
NOMS = ("couleur", "orm", "normale", "ao")
# genre : (profondeur du sillon, demi-largeur, hauteur des plis, pas des plis, portee), en mm
COUTURE = dict(point=(.24, .90, .15, 8.0, 10.0), bord=(0.0, .80, .085, 10.5, 15.0))
ONDES, RIDES, PLIS = .75, 1.45, 1.35                        # force des ondulations lentes, des rides fines, des plis de couture, par rapport aux sieges : la carte de relief du jeu est en 2048 (1,3 mm par pixel), elle adoucit les rides de moitie
TENDU, REMBOURRE = .16, 1.0                               # part des rides : panneaux tendus sur leur support [P] F-HAHF, presque lisses ; accoudoirs rembourres, comme les sieges
FORCE = float(os.environ.get("RELIEF", "1.0"))            # essai : 0 enleve tout


def lisse(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)


class Bruit:
    """bruit lisse periodique (B-spline cubique sur une grille de tirages), centre, ecart type 1 ; coordonnees en mailles"""

    def __init__(s, dim, graine):
        n = {1: 8192, 2: 512, 3: 72}[dim]; s.f = np.random.default_rng(graine).standard_normal((n,) * dim).astype(np.float32); s.k = 1.0; z = np.random.default_rng(1).random((dim, 20000)) * n; s.k = 1 / float(s(*z).std())

    def __call__(s, *x): x = np.broadcast_arrays(*x); return s.k * ND.map_coordinates(s.f, np.stack([np.ravel(v) for v in x]), order=3, mode="grid-wrap", prefilter=False).reshape(np.shape(x[0]))


def vie(p, n, B, k):
    """relief propre du cuir, en mm ; p : (x, y, a) en mm, n : orientation, k : part des rides (cuir tendu sur un panneau, ou rembourre). Une seule nappe pour toute la paroi : les rides passent d'un panneau a l'autre sans se repeter"""
    b1, b2, b3 = B; bout = np.abs(n[:, 2]) > .7; u = np.where(bout, p[:, 0], p[:, 2]); v = np.where(bout, p[:, 1], p[:, 1] + np.abs(p[:, 0]))          # developpement : la hauteur, puis le dessus des accoudoirs vers le mur
    h = ONDES * (.13 * b3(p[:, 0] / 34, p[:, 1] / 34, p[:, 2] / 34) + .16 * b3(p[:, 0] / 78 + 9, p[:, 1] / 78, p[:, 2] / 78)); m = lisse(b2(u / 52 + 5, v / 40 + 3), -.7, .9)
    for an, l, z in ((.42, 4.4, .050), (-.62, 5.4, .042), (.10, 7.2, .036)):
        c, s = math.cos(an), math.sin(an); w = .8 * b2(u / 30 + 9 * an + 40, v / 30); q = b2((-u * s + v * c) / l + w, (u * c + v * s) / (3.4 * l) + 31 * an + 60); h = h + RIDES * k * z * m * (1.0 - 1.25 * np.sqrt(q * q + .015))
    return h


def plis(genre, d, s, g, B):
    """relief (mm) et ombre (0 a 1) autour d'une couture : sillon ou le fil tire le cuir, petits plis en travers, irreguliers, qui meurent sur le panneau"""
    p, w, amp, pas, portee = COUTURE[genre]; b1, b2, _ = B; g = g * 37.7; h = -p * np.exp(-(d / w) ** 2); k = .75 + .55 * np.clip(b1(s / 34.0 + g), -1.3, 1.6); r = portee * (1 + .30 * b1(s / 21.0 + g + 400)); y = s + .30 * d * b1(s / 46.0 + g + 900)
    v = b2(2 * y / pas, d / (1.5 * portee) + g); v2 = b2(2 * y / (2.3 * pas) + 70, d / (3.0 * portee) + g + 9); f = (np.sqrt(v * v + .05) - .75) * .75 + .25 * v; f2 = np.sqrt(v2 * v2 + .05) - .75; m = 1 - np.exp(-(d / 1.6) ** 2); r = np.maximum(r, 2.0)
    return h + PLIS * amp * np.clip(k, 0, 1.7) * m * (f * np.exp(-(d / r) ** 1.4) + .8 * f2 * np.exp(-(d / (1.9 * r)) ** 1.6)), np.exp(-(d / (1.5 * w)) ** 2) * (p > 0)


class Fil:
    """toutes les lignes d'un genre : distance d'un point a la plus proche, abscisse le long de la ligne, numero"""

    def __init__(s, L, pas=.9):
        P, T, S, G = [], [], [], []
        for i, q in enumerate(L):
            q = np.asarray(q, float) * IN; e = np.linalg.norm(np.diff(q, axis=0), axis=1); q = q[np.r_[True, e > 1e-6]]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = np.linspace(0, l[-1], int(l[-1] / pas) + 2); x = np.stack([np.interp(t, l, q[:, j]) for j in range(3)], 1); d = np.gradient(x, t, axis=0); P.append(x); T.append(d / np.linalg.norm(d, axis=1, keepdims=True)); S.append(t); G.append(np.full(len(t), i))
        s.P, s.T, s.S, s.G = (np.concatenate(v) for v in (P, T, S, G)); s.k = cKDTree(s.P)

    def __call__(s, p, loin):
        d, i = s.k.query(p, distance_upper_bound=loin); ok = np.isfinite(d); i = i[ok]; q = p[ok] - s.P[i]; t = (q * s.T[i]).sum(1); return np.flatnonzero(ok), np.sqrt(np.maximum((q * q).sum(1) - t * t, 0)), s.S[i] + t, s.G[i]


def relief(D, prefixe="meubles"):
    sys.path.insert(0, SF)
    from finitions import F as FI
    t0 = time.time(); f = lambda s: os.path.join(D, prefixe + "_" + s); note = f("relief.json"); anc = json.load(open(note)) if os.path.exists(note) else {}
    for n in NOMS:                                        # cartes brutes : relues telles quelles si la cuisson n'a pas ete refaite depuis
        a, b = f(n + ".png"), f(n + "_cuite.png")
        if not os.path.exists(b) or anc.get(n) != os.path.getmtime(a): open(b, "wb").write(open(a, "rb").read())
    lis = lambda n, m="RGB": np.asarray(Image.open(f(n + "_cuite.png")).convert(m)); lin = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4); srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 1e-9, 1) ** (1 / 2.4) - .055); o8 = lambda x: np.clip(np.round(x * 255), 0, 255).astype(np.uint8)
    q = np.load(f("position.npy"))[::-1]; P = np.stack([q[..., 0], q[..., 2], -q[..., 1]], -1).astype(np.float32); plein = q.min(2) > -99; H = P.shape[0]; o = np.asarray(Image.open(f("orient.png")).convert("RGB"), np.float32) / 255 * 2 - 1; N = np.stack([o[..., 0], o[..., 2], -o[..., 1]], -1); del q, o
    C8, O8, N8, A8 = lis("couleur"), lis("orm"), lis("normale"), lis("ao", "L"); TAB = lin(np.arange(256) / 255).astype(np.float32); C = TAB[C8]; metal = O8[..., 2] > 115
    # ilots de cuir : la teinte du cuir, et non celle du plastique moule, qui est la meme en plus sombre ; juge sur tout l'ilot
    lab, n = ND.label(plein); cuir = np.zeros(plein.shape, bool); px = np.zeros(n + 1); lus = 0
    for i, z in enumerate(ND.find_objects(lab), 1):
        m = lab[z] == i; c = C[z][m]; ok = None
        if len(c) < 60 or metal[z][m].mean() > .3: continue
        for nom in CUIRS:
            if nom not in FI: continue
            c0 = np.asarray(FI[nom][0], np.float32); k = c @ c0 / (c0 @ c0); r = np.abs(c - k[:, None] * c0).max(1)
            if np.median(r) < .03 * c0.max() + .0015 and .87 < np.percentile(k, 70) < 1.15: ok = nom
        if not ok: continue
        cuir[z] |= m; lus += 1; pz = P[z]; g = [np.linalg.norm(np.diff(pz, axis=ax), axis=2)[(np.diff(m.astype(np.int8), axis=ax) == 0) & (m[:, 1:] if ax else m[1:])] for ax in (1, 0)]; px[i] = np.median(np.concatenate(g)) * IN
    if not lus: print("aucun cuir : rien a faire"); return
    I, J = np.nonzero(cuir); p = P[I, J].astype(np.float64) * IN; nn = N[I, J]; ids = lab[I, J]; print("planche %d ; cuir : %d ilots sur %d, %.1f millions de pixels, un pixel = %.3f mm ; %.1f s" % (H, lus, n, len(I) / 1e6, np.median(px[px > 0]), time.time() - t0), flush=True)
    B = (Bruit(1, 5), Bruit(2, 6), Bruit(3, 7)); L = json.load(open(os.path.join(ICI, "coutures.json"))); FILS = {g: Fil([l["P"] for l in L if l["genre"] == g]) for g in COUTURE if any(l["genre"] == g for l in L)}; print("lignes :", {g: int(f_.G.max()) + 1 for g, f_ in FILS.items()}, flush=True); h = np.zeros(len(I), np.float32); om = np.zeros(len(I), np.float32)
    part = np.full(n + 1, TENDU); z = np.arange(0, len(I), 7); pres = np.zeros(len(z)); pres[FILS["point"](p[z], 55.0)[0]] = 1; part[np.bincount(ids[z], pres, n + 1) > .35 * np.maximum(np.bincount(ids[z], None, n + 1), 1)] = REMBOURRE; print("ilots rembourres :", int((part[np.unique(ids)] == REMBOURRE).sum()))

    def lot(z):
        hh = vie(p[z], nn[z], B, part[ids[z]]); oo = np.zeros(len(z))
        for g, fil in FILS.items():
            j, d, s, k = fil(p[z], 2.6 * COUTURE[g][4])
            if len(j): r, a = plis(g, d, s, k, B); np.add.at(hh, j, r); oo[j] = np.maximum(oo[j], a)
        h[z] = hh * FORCE; om[z] = oo * min(1, FORCE)
    with ThreadPoolExecutor(6) as ex: list(ex.map(lot, np.array_split(np.arange(len(I)), max(1, len(I) // 150000))))
    print("relief calcule : %.1f s" % (time.time() - t0), flush=True)
    # pentes, sans deborder d'un ilot sur l'autre
    HH = np.zeros((H, H), np.float32); HH[I, J] = h; K = np.where(cuir, lab, 0); PX = px[K]; PX[PX == 0] = 1; G = []
    for ax in (1, 0):
        q = np.diff(HH, axis=ax); a, b = ((slice(None), slice(1, None)), (slice(None), slice(None, -1))) if ax else ((slice(1, None),), (slice(None, -1),)); v = (K[a] == K[b]) & (K[a] > 0); q = np.where(v, q, 0); s, c = np.zeros((H, H), np.float32), np.zeros((H, H), np.float32); s[a] += q; c[a] += v; s[b] += q; c[b] += v; G.append((s / np.maximum(c, 1) / PX)[I, J])
    no = N8[I, J].astype(np.float32) / 255 * 2 - 1; X, Y = (no[:, i] / np.maximum(no[:, 2], .25) - G[i] for i in (0, 1)); r = np.sqrt(X * X + Y * Y + 1); NO = N8.copy(); NO[I, J] = o8(np.stack([.5 + .5 * X / r, .5 + .5 * Y / r, .5 + .5 / r], 1))
    # creux et cretes des rides : le creux est un peu plus sombre et plus mat, la crete un peu plus lustree
    pm = float(np.median(px[px > 0])); M = cuir.astype(np.float32); flou = lambda a, s: ND.gaussian_filter(a, s / pm) / np.maximum(ND.gaussian_filter(M, s / pm), 1e-3); e = ((flou(HH, .5) - flou(HH, 3.2)) * M)[I, J]; creux, crete = np.clip(-e / .055, 0, 1), np.clip(e / .055, 0, 1)
    k = (1 - .055 * creux + .015 * crete) * (1 - .22 * om); CO, OO, AO = C8.copy(), O8.copy(), A8.copy(); CO[I, J] = o8(srgb(C[I, J] * k[:, None])); OO[I, J, 1] = o8(np.clip(O8[I, J, 1] / 255 + .085 * creux - .055 * crete + .04 * om, .3, .75)); AO[I, J] = o8(A8[I, J] / 255 * (1 - .14 * creux) * (1 - .35 * om))
    for n_, im in zip(NOMS, (CO, OO, NO, AO)): Image.fromarray(im).save(f(n_ + ".png"), compress_level=3); anc[n_] = os.path.getmtime(f(n_ + ".png"))
    json.dump(anc, open(note, "w")); s = np.degrees(np.arctan(np.hypot(*G))); print("pente du relief : mediane %.1f deg, 95 %% %.1f deg, plus grande %.0f deg ; hauteurs %.2f a %.2f mm ; %.1f s" % (*np.percentile(s, [50, 95, 100]), h.min(), h.max(), time.time() - t0))


if __name__ == "__main__":
    relief(sys.argv[1])

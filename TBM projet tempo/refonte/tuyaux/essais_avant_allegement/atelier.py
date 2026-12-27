# -*- coding: utf-8 -*-
"""Atelier sans Blender : fabrique les pieces avec la bibliotheque de l'avion et les dessine en deux secondes par-dessus les images calees de la video (contours en couleur) ou a cote."""
import sys, os, math, time
from unittest.mock import MagicMock
sys.dont_write_bytecode = True
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; MOI = T + "refonte/tuyaux/"; REF = MOI + "essais/ref/"
for m in ("bpy", "bmesh", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
sys.path.insert(0, T + "refonte/moteur/travail"); import mathutils_np; sys.modules["mathutils"] = sys.modules["mathutils.geometry"] = mathutils_np
sys.path.insert(0, T + "refonte/avion/src"); sys.path.insert(0, MOI + "essais")
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import geo, formes, pieces_bati
from formes import *
from finitions import F as FIN
import mire
from mire import pix, rayon, camera, VD, Q as CAM
H2S = lambda P: np.c_[np.asarray(P, float)[:, :2], -3.85 - np.asarray(P, float)[:, 2]]


def triangles(p):
    """faces d'une Piece -> triangles (indices), finition par triangle."""
    F, M = [], []
    for f, m in zip(p.f, p.m):
        for i in range(1, len(f) - 1): F.append((f[0], f[i], f[i + 1])); M.append(m)
    return np.asarray(p.v, float), np.asarray(F, int), M


def compte(p): return sum(len(f) - 2 for f in p.f)


def rasterise(q, z, W, H):
    """tampon de profondeur : q (n, 3, 2) en pixels, z (n, 3) ; rend (numero du triangle + 1, profondeur)."""
    zb = np.full((H, W), 1e9, np.float32); idt = np.zeros((H, W), np.int32); x0, x1 = np.floor(q[..., 0].min(1)).astype(int), np.ceil(q[..., 0].max(1)).astype(int); y0, y1 = np.floor(q[..., 1].min(1)).astype(int), np.ceil(q[..., 1].max(1)).astype(int)
    ok = (z.min(1) > .5) & (x1 >= 0) & (y1 >= 0) & (x0 < W) & (y0 < H) & (x1 - x0 < 4 * W); a, b, c = q[:, 0], q[:, 1], q[:, 2]; ar = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); w = 1 / z
    for i in np.nonzero(ok & (np.abs(ar) > 1e-9))[0]:
        u0, u1, v0, v1 = max(x0[i], 0), min(x1[i] + 1, W), max(y0[i], 0), min(y1[i] + 1, H)
        if u0 >= u1 or v0 >= v1: continue
        X = np.arange(u0, u1) + .5; Y = (np.arange(v0, v1) + .5)[:, None]; A, B, C = a[i], b[i], c[i]; l1 = ((X - A[0]) * (C[1] - A[1]) - (Y - A[1]) * (C[0] - A[0])) / ar[i]; l2 = ((B[0] - A[0]) * (Y - A[1]) - (B[1] - A[1]) * (X - A[0])) / ar[i]; l0 = 1 - l1 - l2; m = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
        if not m.any(): continue
        d = 1 / (l0 * w[i, 0] + l1 * w[i, 1] + l2 * w[i, 2]); s = zb[v0:v1, u0:u1]; m &= d < s; s[m] = d[m]; idt[v0:v1, u0:u1][m] = i + 1
    return idt, zb


def dessine(pieces, vue, cadre=None, zoom=1.0, fond=None):
    """rend (photo, image du modele, masque des traits) ; tampon de profondeur exact ; traits : changement de piece ou de matiere, saut de profondeur, arete de plus de 35 degres."""
    im = Image.open(VD + "v%s.png" % vue).convert("RGB"); b = cadre or (0, 0, im.width, im.height); W, H = int((b[2] - b[0]) * zoom), int((b[3] - b[1]) * zoom); ph = im.crop(b).resize((W, H), Image.LANCZOS); oeil = mire.oeil(vue); T_, D_, N_, I_, K_ = [], [], [], [], []; noms = {}
    for k, p in enumerate(pieces):
        P, F, M = triangles(p); S_ = H2S(P); q, z = pix(vue, S_); q = (q - np.array(b[:2])) * zoom; X = S_[F]; n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; d = X.mean(1) - oeil; d /= np.linalg.norm(d, axis=1)[:, None]; de = (n * d).sum(1); T_.append(q[F]); D_.append(z[F]); L = norme((.35, .82, .30)); s = np.where(de[:, None] < 0, n, -n)
        col = np.array([FIN[m][0] if m in FIN else (.8, 0, .8) for m in M]) ** (1 / 2.2); ec = .42 + .38 * np.clip(s @ L, 0, 1) + .35 * np.clip(-(s * d).sum(1), 0, 1) ** 3; N_.append(np.clip(col * ec[:, None] * 255, 0, 255)); I_ += [noms.setdefault((k, m), len(noms) + 1) for m in M]; K_.append(s)
    T_, D_, N_, K_ = np.concatenate(T_), np.concatenate(D_), np.concatenate(N_), np.concatenate(K_); idt, zb = rasterise(T_, D_, W, H); v = idt > 0; o = np.asarray(ph).copy() if fond == "photo" else np.full((H, W, 3), (60, 60, 62), np.uint8); o[v] = N_[idt[v] - 1]; I_ = np.r_[0, I_][idt]; K_ = np.vstack([np.zeros(3), K_])[idt]; m = np.zeros((H, W), bool)
    for a, e in ((np.s_[:, 1:], np.s_[:, :-1]), (np.s_[1:], np.s_[:-1])): m[a] |= (I_[a] != I_[e]) | (np.abs(zb[a] - zb[e]) > .22) & (v[a] | v[e]) | (((K_[a] * K_[e]).sum(-1) < .82) & v[a] & v[e])
    return ph, Image.fromarray(o), m


def sur_photo(pieces, vue, sortie, cadre=None, zoom=1.0, couleur=(0, 255, 60), haut=None, legende=""):
    """trois images : photo, photo + contours du modele, modele."""
    ph, im, m = dessine(pieces, vue, cadre, zoom); a = np.asarray(ph).copy(); a[m] = couleur; q = Image.fromarray(a); L = [ph, q, im]; h = 22; o = Image.new("RGB", (sum(x.width for x in L) + 8, L[0].height + h), "white"); x = 0; d = ImageDraw.Draw(o); f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 16)
    for i, t in zip(L, ("vrai 960, %s s" % vue, "contours du modele sur la photo", "modele " + legende)): o.paste(i, (x, h)); d.text((x + 4, 0), t, fill="black", font=f); x += i.width + 4
    o.save(sortie, quality=93); return o.size

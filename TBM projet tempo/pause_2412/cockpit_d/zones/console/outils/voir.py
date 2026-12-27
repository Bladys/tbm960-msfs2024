# -*- coding: utf-8 -*-
"""voir.py : rendu rapide sans Blender (tampon de profondeur en numpy) dans la camera d'une photo calee, a cote de la photo et par-dessus.
python voir.py <photo> x0 y0 x1 y1 k sortie [positions]"""
import sys, math, numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation as R
import photos as PH, cales as CA, fixes, mobiles
from cotes import *
Image.MAX_IMAGE_PIXELS = None
COUL = dict(console_grain=(46, 45, 44), noir_satin=(40, 40, 42), noir_mat=(20, 20, 21), console_neutre=(46, 45, 44), bouton_gris=(78, 73, 67), alu_tige=(189, 193, 204), cuir_pommeau=(44, 42, 42), bras_chromate=(150, 140, 90), fil_gris=(98, 101, 106), noir_brillant=(24, 24, 26), alu_satine=(170, 172, 176), toile=(30, 30, 34), simili=(58, 57, 58), noir_grain=(34, 34, 35), plastique_pommeau=(62, 62, 64), alu_peint_gris=(189, 193, 204), cuir_noir=(44, 42, 42), caoutchouc=(26, 26, 27), blanc_casse=(212, 202, 197), chrome=(200, 202, 206), volant_noir=(36, 36, 38), verre_gris=(70, 72, 76), fil_noir=(30, 30, 30), blanc_poussoir=(225, 225, 222), moquette=(111, 91, 74), rouge_vif=(206, 24, 40))
RB = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/"


def camera(n):
    """rend f(X en H) -> (u, v, profondeur) et le chemin de l'image"""
    if n in PH.CAMS:
        c = PH.CAMS[n]; M = R.from_rotvec(c[3:6]).as_matrix() @ PH.S0; return (lambda X: np.c_[PH.proj(n, X), ((PH.H2P(X) - c[:3]) @ M.T)[:, 2]]), PH.C + PH.FIC[n]
    v = CA.CAL[n]; M = R.from_rotvec(v[3:6]).as_matrix() @ CA.S0; return (lambda X: np.c_[CA.pj(v, X), ((X - v[:3]) @ M.T)[:, 2]]), RB + CA.PTS[n][0]


def scene(N=0, pos=None):
    """toutes les pieces dans H, avec les positions demandees : {noeud: matrice locale en mm}"""
    pos = pos or {}; L = []
    for k, (p, M) in fixes.toutes(N).items(): L.append((k, app(M, p.v), p.f, p.m))
    mo = mobiles.toutes(N)
    for k, (p, M, parent) in mo.items():
        A = pos.get(k, np.eye(4)); W = M @ A
        if parent and parent in pos: M0 = mo[parent][1]; W = M0 @ pos[parent] @ np.linalg.inv(M0) @ W
        L.append((k, app(W, p.v), p.f, p.m))
    return L


def tableau(L, cam, W, H, x0, y0, k, lum=(.35, .8, -.5)):
    """image ombree, profondeur, numero de piece, faces a l'envers en magenta"""
    Z = np.full((H, W), 1e9); I = np.zeros((H, W, 3), np.float32); ID = np.full((H, W), -1, np.int32); l = np.asarray(lum, float); l /= np.linalg.norm(l); env = 0
    for n, (nom, V, F, m) in enumerate(L):
        q = cam(V); q[:, 0] = (q[:, 0] - x0) * k; q[:, 1] = (q[:, 1] - y0) * k
        T = np.array([(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)]); C = [c for f, c in zip(F, m) for _ in range(len(f) - 2)]; nn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-12)[:, None]; P = q[T]
        ok = (P[:, :, 2] > 1).all(1) & (P[:, :, 0].max(1) > 0) & (P[:, :, 0].min(1) < W) & (P[:, :, 1].max(1) > 0) & (P[:, :, 1].min(1) < H); s = (P[:, 1, 0] - P[:, 0, 0]) * (P[:, 2, 1] - P[:, 0, 1]) - (P[:, 2, 0] - P[:, 0, 0]) * (P[:, 1, 1] - P[:, 0, 1])
        for t in np.nonzero(ok & (np.abs(s) > 1e-9))[0]:
            a, b, c = P[t]; u0, u1 = max(0, int(min(a[0], b[0], c[0]))), min(W - 1, int(max(a[0], b[0], c[0])) + 1); v0, v1 = max(0, int(min(a[1], b[1], c[1]))), min(H - 1, int(max(a[1], b[1], c[1])) + 1)
            if u1 < u0 or v1 < v0: continue
            X, Y = np.meshgrid(np.arange(u0, u1 + 1) + .5, np.arange(v0, v1 + 1) + .5); w1 = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / s[t]; w2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / s[t]; w0 = 1 - w1 - w2; g = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not g.any(): continue
            z = 1 / (w0 / a[2] + w1 / b[2] + w2 / c[2]); S = Z[v0:v1 + 1, u0:u1 + 1]; g &= z < S
            if not g.any(): continue
            S[g] = z[g]; e = .38 + .62 * max(0, float(nn[t] @ l)) + .12 * abs(float(nn[t, 0])); col = np.array(COUL.get(C[t], (255, 160, 0)), float) * e * 1.5
            if s[t] > 0 : col = np.array([255, 0, 255.]); env += 1                      # vue de dos (image : y vers le bas)
            I[v0:v1 + 1, u0:u1 + 1][g] = col; ID[v0:v1 + 1, u0:u1 + 1][g] = n
    return np.clip(I, 0, 255), Z, ID, env


def compare(n, x0, y0, x1, y1, k, sortie, L, gamma=1.6):
    cam, fic = camera(n); W, H = int((x1 - x0) * k), int((y1 - y0) * k); ph = Image.open(fic).convert("RGB").crop((x0, y0, x1, y1)).resize((W, H), Image.LANCZOS); a = 255 * (np.asarray(ph) / 255.) ** (1 / gamma); I, Z, ID, env = tableau(L, cam, W, H, x0, y0, k)
    b = np.where((ID >= 0)[..., None], 255 * (I / 255) ** (1 / gamma), a * .55); z = np.where(ID < 0, 0, Z); e = np.zeros((H, W), bool); d1, d2 = np.abs(np.diff(z, axis=1)) > .12, np.abs(np.diff(z, axis=0)) > .12; e[:, 1:] |= d1; e[1:] |= d2; e[:, 1:] |= ID[:, 1:] != ID[:, :-1]; e[1:] |= ID[1:] != ID[:-1]; c = a.copy(); c[e] = (0, 255, 90)
    lum = I.sum(2); g = np.zeros((H, W), bool); g[:, 1:] |= np.abs(np.diff(lum, axis=1)) > 26; g[1:] |= np.abs(np.diff(lum, axis=0)) > 26; c[g & ~e & (ID >= 0)] = (255, 210, 0)
    Image.fromarray(np.clip(np.concatenate([a, b, c], 1), 0, 255).astype(np.uint8)).save(sortie, quality=88); print(sortie, "faces vues de dos :", env)


if __name__ == "__main__":
    n = sys.argv[1]; x = list(map(int, sys.argv[2:6])); k = float(sys.argv[6]); pos = eval(sys.argv[8]) if len(sys.argv) > 8 else {}; compare(n, *x, k, sys.argv[7], scene(0, pos))

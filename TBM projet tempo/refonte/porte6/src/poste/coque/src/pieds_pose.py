# -*- coding: utf-8 -*-
"""pieds_pose.py ($PY) : range les ilots des deux panneaux de pieds dans l'atlas CKP_COQUE a la place des anciens, peint sortie/texture_final/ (repart de texture_plafond) et ecrit travail/pieds_maille.npz. Teinte z_cuir_paroi 165 151 134, rugosite de finitions.py, grain GARNITURE, meme densite que le plafond (1,1 px/mm)."""
import sys, os, json, numpy as np
from PIL import Image, ImageDraw
from scipy.signal import fftconvolve
from scipy import ndimage as nd
sys.dont_write_bytecode = True; T = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/"; sys.path.insert(0, T + "../avion/src/fuselage"); from finitions import F as FI
Q = T + "src/poste/coque/"; N = 4096; DENS = 1.1; MG = 8; Z = np.load(Q + "travail/pieds.npz"); d = np.load(Q + "plafond_neuf.npz"); I = json.loads(str(d["info"])); im = Image.new("L", (N, N)); D = ImageDraw.Draw(im)
for k, o in enumerate(I):
    if o["type"] != "MESH" or o["nom"].startswith("COQ_PIEDS"): continue
    q = d["%d_uv" % k] * [N, -N] + [0, N]
    for a, b, m in zip(d["%d_ls" % k], d["%d_lt" % k], d["%d_mi" % k]):
        if o["mats"][m].startswith("CKP_COQUE"): D.polygon([tuple(p) for p in q[a:a + b]], fill=1, outline=1)
garde = np.asarray(im) > 0; occ = nd.binary_dilation(garde, iterations=MG); occ[:MG] = occ[-MG:] = 1; occ[:, :MG] = occ[:, -MG:] = 1
def place(u, F):
    global occ
    u = u - u.min(0); w, h = np.ceil(u.max(0)).astype(int) + 2
    for rot in (0, 1):
        v = u if not rot else np.stack([u[:, 1].max() - u[:, 1], u[:, 0]], 1); w, h = np.ceil(v.max(0)).astype(int) + 2; pm = Image.new("L", (int(w), int(h))); E = ImageDraw.Draw(pm); [E.polygon([tuple(p) for p in v[f[f >= 0]]], fill=1, outline=1) for f in F]; B0 = np.asarray(pm) > 0; q4 = 4; A = occ.reshape(N // q4, q4, N // q4, q4).max((1, 3)).astype(np.float32); B = np.pad(B0, ((0, -h % q4), (0, -w % q4))); B = B.reshape(B.shape[0] // q4, q4, B.shape[1] // q4, q4).max((1, 3)).astype(np.float32); r = fftconvolve(A, B[::-1, ::-1], "valid"); y, x = np.where(r < .5)
        if len(y): i = np.argmin(y * 1.0 + x * .001); X, Y = x[i] * q4, y[i] * q4; m = np.zeros((N, N), bool); m[Y:Y + h, X:X + w] = B0; occ = occ | nd.binary_dilation(m, iterations=MG); return v + [X, Y], m
    raise SystemExit("pas de place")
def signe(u, F, V, Nn):      # meme sens que les pieces existantes : l'orientation UV (y vers le bas) des faces du plafond est positive
    t = F[:, :3]; a, b = u[t[:, 1]] - u[t[:, 0]], u[t[:, 2]] - u[t[:, 0]]; return np.sign((a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum())
np_, sens0 = np.load(Q + "travail/plafond.npz"), None; sens0 = signe(np.c_[np_["UV"][:, 0], np_["UV"][:, 1]], np_["F"], 0, 0); clair = np.zeros((N, N), bool); noir = np.zeros((N, N), bool); S = {}
nu = np.array([[0, 0], [96, 0], [96, 40], [0, 40.]]); patch, pm_ = place(nu, np.array([[0, 1, 2, 3]])); noir |= pm_; c0 = patch.min(0) + [4, 4]
for g in "GD":
    P_, N_, U_, T_, f_ = [], [], [], [], []
    def met(V, Nn, F, u, fin):
        for f in F: j = f[f >= 0]; P_.append(V[j]); N_.append(Nn[j]); U_.append(u[j] / N); T_.append(len(j)); f_.append(fin)
    V, Nn, F, u = (Z["%s_panneau_%s" % (g, k)] for k in ("V", "N", "F", "UV")); u = u * DENS
    if signe(u, F, V, Nn) != sens0: u = u * [-1, 1]
    sys.path.insert(0, T + "src"); import peau as K; e = K.vers_carte(V)[1]; ch = np.array([e[x[x >= 0]].min() < -1.62 for x in F]); FA, FC = F[~ch], F[ch]; vu = np.unique(FA[FA >= 0]); mp = np.full(len(V) + 1, -1); mp[vu] = np.arange(len(vu)); FA = mp[FA]
    u, m = place(u[vu], FA); clair |= m; met(V[vu], Nn[vu], FA, u, 0); car = np.array([[0, 0], [1, 0], [1, 1], [0, 1.]]); car = car if signe(car, np.array([[0, 1, 2, 3]]), 0, 0) == sens0 else car[:, ::-1]      # chant : noir, sur le carre noir
    for x in FC: x = x[x >= 0]; met(V[x], Nn[x], np.arange(len(x))[None], c0 + car[:len(x)] * [88, 32], 1)
    V, Nn, F = (Z["%s_collerette_%s" % (g, k)] for k in "VNF"); th, L = Z[g + "_th"], Z[g + "_L"]; ns, nr = len(th), len(L); rr = np.repeat(np.arange(nr), ns); tt = np.tile(np.arange(ns), nr); ray = 1.72 * 25.4 + (L[10] - L)      # anneau : rayon deroule
    fa = F[(rr[F] <= 10).all(1)]; ro = ray[rr]; u = np.stack([ro * np.cos(th[tt]), ro * np.sin(th[tt])], 1) * DENS
    if signe(u, fa, V, Nn) != sens0: u = u * [-1, 1]
    vus = np.unique(fa); mp = np.full(len(V), 0); mp[vus] = np.arange(len(vus)); u, m = place(u[vus], mp[fa]); clair |= m; met(V[vus], Nn[vus], mp[fa], u, 0)
    fb = F[(rr[F] >= 10).all(1)]; W2, u2, F2 = [], [], []      # paroi du puits, deroulee en bande
    for f in fb: t = tt[f].astype(float); t[(t == 0) & (tt[f].max() == ns - 1)] = ns; F2.append(np.arange(4) + len(W2) * 4); W2.append(f); u2.append(np.stack([t * 1.72 * 25.4 * 2 * np.pi / ns, L[rr[f]] - L[10]], 1))
    W2, u2, F2 = np.concatenate(W2), np.concatenate(u2) * DENS, np.array(F2)
    if signe(u2, F2, 0, 0) != sens0: u2 = u2 * [-1, 1]
    u2, m = place(u2, F2); clair |= m; met(V[W2], Nn[W2], F2, u2, 0)
    for n in ("fond", "joint0", "joint1", "haut"):
        if g + "_" + n + "_V" not in Z: continue
        V, Nn, F = (Z["%s_%s_%s" % (g, n, k)] for k in "VNF"); w = V[:, [2, 1]]; w = (w - w.min(0)) / np.ptp(w, axis=0)
        if signe(w, F, 0, 0) != sens0: w[:, 0] = 1 - w[:, 0]
        met(V, Nn, F, c0 + w * [88, 32], 1)
    for k, v in (("P", P_), ("N", N_), ("U", U_)): S[g + k] = np.concatenate(v)
    S[g + "T"], S[g + "f"] = np.array(T_), np.array(f_); print(g, "faces", len(T_), "triangles", int((S[g + "T"] - 2).sum()))
rug = FI["z_cuir_paroi"][1]; print("z_cuir_paroi", FI["z_cuir_paroi"][:3]); srgb = lambda c: np.where(np.array(c) <= .0031308, np.array(c) * 12.92, 1.055 * np.array(c) ** (1 / 2.4) - .055) * 255; coul = srgb(FI["z_cuir_paroi"][0]); print("sRVB", coul.round(1), "rugosite", rug)
r = np.random.default_rng(7); b = nd.zoom(r.standard_normal((41, 41)), N / 41 + .02, order=3)[:N, :N]; b /= b.std(); zo = nd.binary_dilation(clair, iterations=6); nz = noir | nd.binary_dilation(pm_, iterations=4); os.makedirs(Q + "sortie/texture_final", exist_ok=True)
for s in ("ALBD", "COMP", "NORM"):
    a = np.asarray(Image.open(Q + "sortie/texture_plafond/CKP_COQUE_%s.png" % s).convert("RGB")).copy(); a0 = a.copy()
    if s == "ALBD": a[zo] = np.clip(coul * (1 + .006 * b[zo][:, None]) + r.uniform(-.5, .5, (zo.sum(), 1)), 0, 255).round(); a[nz] = (12, 12, 13)
    elif s == "COMP": a[zo] = np.stack([np.full(zo.sum(), 255), np.round(rug * 255 + 2 * b[zo]).clip(0, 255), np.zeros(zo.sum())], 1); a[nz] = (255, 230, 0)
    else: a[zo | nz] = (128, 128, 255)
    print(s, "recouvre une piece gardee", int(((zo | nz) & garde).sum()), "change ailleurs", int(((a != a0).any(-1) & ~(zo | nz)).sum())); Image.fromarray(a).save(Q + "sortie/texture_final/CKP_COQUE_%s.png" % s, compress_level=6)
np.savez(Q + "travail/pieds_maille.npz", **S)

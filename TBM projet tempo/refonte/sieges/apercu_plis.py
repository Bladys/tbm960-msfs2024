# -*- coding: utf-8 -*-
"""Apercu rapide des plis du cuir, sans Blender : les nappes et leur relief peint, eclaires, vus d'un cote.   python apercu_plis.py <image> <MI|AR> <oeil x,y,z> <vise x,y,z> <mm de large> <noms de nappes>"""
import sys, os, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage")
import relief_sieges as RS
from relief_sieges import u
from PIL import Image
S, rang = sys.argv[1:3]; o, c = (np.array([float(x) for x in s.split(",")]) for s in sys.argv[3:5]); L = float(sys.argv[5]); noms = sys.argv[6].split(","); W, H = 1200, 900; px = L / W; pas = px * .62
ka, na = RS.nappes_assise(rang); kd, nd = RS.nappes_dossier(rang); kt, nt = RS.nappes_tete(rang); dos = RS.nappe_dos("MI"); bras = RS.nappes_bras(); N = {n.nom: n for n in na + nd + nt}; N[dos[1].nom] = dos[1]; FI, PAR = RS.fils_mi((ka, kd, kt, N, dos, bras)); num = {n: i for i, n in enumerate(FI)}; b1, b2, b3 = RS.Bruit(1, 5), RS.Bruit(2, 6), RS.Bruit(3, 7)
d = u(c - o); r = u(np.cross(d, [0, 1, 0])); h = np.cross(r, d); Z = np.full((H, W), 1e9); I = np.zeros((H, W, 3)); lum = [(u(-.55 * r + .75 * h - .35 * d), 1.0), (u(.8 * r + .25 * h - .5 * d), .28)]
for nom in noms:
    n = N[nom]; T, Q = np.meshgrid(np.linspace(n.ts.min(), n.ts.max(), 200), np.linspace(n.qs.min(), n.qs.max(), 60), indexing="ij"); G = n.F(T, Q); lt, lq = np.linalg.norm(np.diff(G, axis=0), axis=2).sum(0).max(), np.linalg.norm(np.diff(G, axis=1), axis=2).sum(1).max(); nt_, nq = int(lt / pas), int(lq / pas); t, q = np.meshgrid(np.linspace(n.ts.min(), n.ts.max(), nt_), np.linspace(n.qs.min(), n.qs.max(), nq), indexing="ij"); f = t.shape
    P = n.F(t.ravel(), q.ravel()); M = n.normale(t.ravel(), q.ravel()); hh = RS.vie(n, P, t.ravel(), q.ravel(), (b2, b3)) + (RS.fronces_fines(n, t.ravel(), q.ravel()) if n.genre == "bourrelet" else 0); om = np.zeros(len(P))
    for m in PAR.get(nom, []):
        g, fil = FI[m]; dd, ss, co = fil(P, M); j = np.flatnonzero(dd < 60)
        if len(j): a, b = RS.plis_de_couture(g, dd[j], ss[j], co[j], num[m], (b1, b2)); hh[j] += a; om[j] = np.maximum(om[j], b * (1 if g == "joint" else .35))
        if g == "ruban": I_r = dd < 3.3; om[I_r] = -1
        if g in ("ruban",): om[(np.abs(dd - 8.4) < .5) & (ss % 4.4 < 3)] = -2
    P3, h3 = P.reshape(*f, 3), hh.reshape(f); Pt, Pq = np.gradient(P3, axis=0), np.gradient(P3, axis=1); ht, hq = np.gradient(h3, axis=0), np.gradient(h3, axis=1); m3 = M.reshape(*f, 3); a = (Pt * Pt).sum(-1); b = (Pt * Pq).sum(-1); e = (Pq * Pq).sum(-1); D = np.maximum(a * e - b * b, 1e-9); g = ((ht * e - hq * b) / D)[..., None] * Pt + ((hq * a - ht * b) / D)[..., None] * Pq; m = u(m3 - g).reshape(-1, 3)
    v = P - o; z = v @ d; x = ((v @ r) / px + W / 2).astype(int); y = (H / 2 - (v @ h) / px).astype(int); ok = (x >= 0) & (x < W) & (y >= 0) & (y < H) & ((m3.reshape(-1, 3) @ -d) > -.05); s = .10 + sum(k * np.clip(m @ l, 0, 1) for l, k in lum); hv = [(u(l - d), k) for l, k in lum]; sp = sum(k * .55 * np.clip(m @ l, 0, 1) ** 26 for l, k in hv); C = (s[:, None] * np.array((.05, .055, .065)) * 2.2 + sp[:, None] * np.array((.55, .6, .7))) * (1 - .6 * np.clip(om, 0, 1))[:, None]; C[om == -1] = s[om == -1][:, None] * np.array((.6, .05, .05)); C[om == -2] = s[om == -2][:, None] * np.array((.8, .2, .2))
    i = np.flatnonzero(ok); i = i[np.argsort(-z[i])]; ce = z[i] < Z[y[i], x[i]]; i = i[ce]; I[y[i], x[i]] = C[i]; Z[y[i], x[i]] = z[i]
Image.fromarray((np.clip(I, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(S); print(S)

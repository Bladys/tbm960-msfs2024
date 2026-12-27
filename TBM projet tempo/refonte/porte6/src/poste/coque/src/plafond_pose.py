# -*- coding: utf-8 -*-
"""plafond_pose.py ($PY) : etape 2. Prend travail/plafond.npz, garde les quatre vis de l'ancienne piece (reposees sur la face neuve), range le panneau dans la place liberee de l'atlas CKP_COQUE, peint les cartes.
Ecrit travail/plafond_maille.npz (pour plafond_blend.py) et sortie/texture_plafond/CKP_COQUE_{ALBD,COMP,NORM}.png (repart de sortie/texture). Teinte z_sable = LIGHT SAND 205 193 173, rugosite .58, grain CKP_COQUE__GARNITURE."""
import sys, json, os, numpy as np
from PIL import Image, ImageDraw
from scipy.signal import fftconvolve
from scipy import ndimage as nd
sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import plafond_forme as G; K = G.K
Q = G.T + "src/poste/coque/"; N = 4096; DENS = 1.4; MG = 8
z = np.load(G.W + "plafond.npz"); V, NN, F, UV = z["V"], z["N"], z["F"], z["UV"]; d = np.load(Q + "neuf.npz"); I = json.loads(str(d["info"])); g = {o["nom"]: k for k, o in enumerate(I)}; k = g["COQ_PLAFOND"]
c = d["%d_co" % k] / .0254; H = np.c_[c[:, 0], c[:, 2], -c[:, 1]]; n = d["%d_no" % k]; n = np.c_[n[:, 0], n[:, 2], -n[:, 1]]; vi, ls, lt, fi, uv0 = (d["%d_%s" % (k, s)] for s in ("vi", "ls", "lt", "f", "uv")); FIN = [f[0] for f in json.loads(I[k]["fin"])]
# ---- vis
P_, N_, U_, T_, f_, m_ = [], [], [], [], [], []; cen = [((11.64, -132.04), None), ((-11.64, -132.04), None), ((3.73, -122.56), -124.7), ((-3.73, -122.56), -124.7)]; nb = 0
for (x, a), a2 in cen:
    s = [i for i in range(len(ls)) if FIN[fi[i]] in ("chrome", "coque_noir_satin") and np.linalg.norm(H[vi[ls[i]:ls[i] + lt[i]]].mean(0)[[0, 2]] - [x, a]) < .5]; ch = np.concatenate([np.arange(ls[i], ls[i] + lt[i]) for i in s]); X = H[vi[ch]]; M = n[ch]; w = [j for i in s if FIN[fi[i]] == "chrome" for j in range(ls[i], ls[i] + lt[i])]; ax = n[w].mean(0); ax /= np.linalg.norm(ax); o = X.mean(0); haut = ((X - o) @ ax); o = o + ax * np.percentile(haut, 55)
    q = K.dessus(x if a2 is None else x, a if a2 is None else a2); p, b = K._pose(q, 0.0, G.relief); p, b = p[0], b[0]; v = np.cross(ax, b); co = ax @ b; S = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); R = np.eye(3) + S + S @ S / (1 + co)
    print("vis", x, a, "->", p.round(2), "faces", len(s), "rayon mm", round(float(np.linalg.norm((X - o) - np.outer((X - o) @ ax, ax), axis=1).max() * 25.4), 1), "hauteur au-dessus", round(float(((X - o) @ ax).max() * 25.4), 1), "dessous", round(float(((X - o) @ ax).min() * 25.4), 1)); j = 0
    for i in s: r = np.arange(ls[i], ls[i] + lt[i]); P_.append((H[vi[r]] - o) @ R.T + p + b * .02); N_.append(n[r] @ R.T); U_.append(uv0[r] * [1, -1] + [0, 1]); T_.append(lt[i]); f_.append(fi[i]); m_.append(0); nb += 1
def pm0(u):
    p = Image.new("L", (N, N)); E = ImageDraw.Draw(p)
    for f in F: E.polygon([tuple(q) for q in u[f[f >= 0]]], fill=1, outline=1)
    return p
# ---- place dans l'atlas
im = Image.new("L", (N, N)); D = ImageDraw.Draw(im)
for kk, o in enumerate(I):
    if o["type"] != "MESH" or o["nom"] in ("COQ_PAROI_G", "COQ_PAROI_D", "COQ_PLAFOND"): continue
    q = d["%d_uv" % kk] * [N, -N] + [0, N]
    for a, b, m in zip(d["%d_ls" % kk], d["%d_lt" % kk], d["%d_mi" % kk]):
        if o["mats"][m].startswith("CKP_COQUE"): D.polygon([tuple(p) for p in q[a:a + b]], fill=1, outline=1)
for u in U_: D.polygon([tuple(p) for p in u * N], fill=1, outline=1)
occ = nd.binary_dilation(np.asarray(im) > 0, iterations=MG); print("atlas occupe sans parois ni ancien plafond : %.1f %%" % (100 * occ.mean()))
for dens in (1.6, 1.5, DENS, 1.3, 1.2, 1.1, 1.0, .9):
    U = (UV - UV.min(0)) * dens; fait = False
    for rot in (0, 1):
        u = U if not rot else np.stack([U[:, 0].max() * 0 + U[:, 1].max() - U[:, 1], U[:, 0]], 1); w, h = np.ceil(u.max(0)).astype(int) + 1; pm = Image.new("L", (int(w), int(h))); E = ImageDraw.Draw(pm)
        for f in F: E.polygon([tuple(p) for p in u[f[f >= 0]]], fill=1, outline=1)
        q4 = 4; A = occ[:N, :N].reshape(N // q4, q4, N // q4, q4).max((1, 3)).astype(np.float32); B = np.asarray(pm); B = np.pad(B, ((0, -h % q4), (0, -w % q4))); B = B.reshape(B.shape[0] // q4, q4, B.shape[1] // q4, q4).max((1, 3)).astype(np.float32); r = fftconvolve(A, B[::-1, ::-1], "valid"); y, x = np.where(r < .5)
        if len(y): fait = True; break
    if fait: break
else: raise SystemExit("pas de place")
print("place : densite", dens, "rot", rot, "x y", x[0] * q4, y[0] * q4, "taille", w, h); u = u + [x[0] * q4, y[0] * q4]; mir = lambda t: float(((u[t[1]] - u[t[0]])[0] * (u[t[2]] - u[t[0]])[1] - (u[t[1]] - u[t[0]])[1] * (u[t[2]] - u[t[0]])[0])); print("sens des UV", np.sign([mir(f) for f in F[:: len(F) // 40]]).sum(), "sur 41")
for f in F: j = f[f >= 0]; P_.append(V[j]); N_.append(NN[j]); U_.append((u[j]) / N); T_.append(len(j)); f_.append(FIN.index("coque_ciel")); m_.append(1)
# ---- fond noir ferme derriere le panneau d'interrupteurs (un petit vide au bout droit du panneau laissait voir dehors)
from scipy.spatial import Delaunay
class _P:
    def __init__(self, c): self.a, self.b = c, np.roll(c, -1, 0)
    def contains_points(self, p): p = np.atleast_2d(p); x, y = p[:, :1], p[:, 1:]; a, b = self.a, self.b; k = (a[:, 1] > y) != (b[:, 1] > y); return (k & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / np.where(b[:, 1] == a[:, 1], 1e-12, b[:, 1] - a[:, 1]) + a[:, 0])).sum(1) % 2 == 1
    def contains_point(self, p): return bool(self.contains_points(p)[0])
libre = nd.binary_dilation((occ | (nd.binary_dilation(np.asarray(pm0(u)) > 0, iterations=MG))), iterations=2); pw, ph = 96, 32; r_ = nd.uniform_filter(libre[::4, ::4].astype(np.float32), (ph // 4 + 4, pw // 4 + 4)); r_[:12] = r_[-12:] = 1; r_[:, :20] = r_[:, -20:] = 1; yy, xx = np.unravel_index(r_.argmin(), r_.shape); assert r_.min() < 1e-6; cx, cy = xx * 4, yy * 4; print("carre noir du fond a", cx, cy)
b = G.boucle(G.O, .06); qb = b.a(np.linspace(0, b.longueur_mm, 65)[:-1]); rb = G.relief(qb); haut, bas = K.point(qb, rb - 2.5), K.point(qb, rb - 40.0); mi = (qb.min(0) + qb.max(0)) / 2; et = np.ptp(qb, axis=0); uvb = lambda q, k: np.array([cx, cy]) + (q - mi) / et * [pw - 12, ph - 12] * k
nk = K.normale(qb); tri_ = Delaunay(qb).simplices; tri_ = tri_[_P(qb).contains_points(qb[tri_].mean(1))]
def face(X, dirn, UU):
    X = np.array(X); UU = np.array(UU); n_ = np.cross(X[1] - X[0], X[2] - X[0]); l_ = np.linalg.norm(n_)
    if l_ < 1e-9: return
    if n_ @ dirn < 0: X, UU, n_ = X[::-1], UU[::-1], -n_
    P_.append(X); N_.append(np.repeat((n_ / l_)[None], len(X), 0)); U_.append(UU / N); T_.append(len(X)); f_.append(FIN.index("coque_noir_mat")); m_.append(0)
for t in tri_: face(bas[t], nk[t].mean(0), uvb(qb[t], .6))
ce = K.point(mi[None], 0.0)[0]; tgc = np.roll(qb, -1, 0) - np.roll(qb, 1, 0)
for i in range(64):
    j = (i + 1) % 64; m2 = (qb[i] + qb[j]) / 2; d2 = np.array([-(qb[j] - qb[i])[1], (qb[j] - qb[i])[0]]); d2 = d2 / np.linalg.norm(d2) * .05; d2 = d2 if _P(qb).contains_point(m2 + d2) else -d2
    face([haut[i], haut[j], bas[j], bas[i]], K.point((m2 + d2)[None])[0] - K.point(m2[None])[0], [uvb(qb[i], 1), uvb(qb[j], 1), uvb(qb[j], .62), uvb(qb[i], .62)])
print("fond : faces", len(tri_) + 64)
np.savez(G.W + "plafond_maille.npz", P=np.concatenate(P_), N=np.concatenate(N_), U=np.concatenate(U_), T=np.array(T_), f=np.array(f_), m=np.array(m_)); print("faces", len(T_), "triangles", int((np.array(T_) - 2).sum()))
# ---- cartes
qv, ev = K.vers_carte(V); ev = ev - G.relief(qv); cote = np.array([ev[f[f >= 0]].min() < -1.62 for f in F]); face_ = np.array([np.sign(ev[f[f >= 0]]).size and ev[f[f >= 0]].max() > -.02 and ev[f[f >= 0]].min() < -2.5 for f in F]); print("faces de chant", int(cote.sum()))
pc = Image.new("L", (N, N)); E = ImageDraw.Draw(pc)      # chants (caches dans le joint) : noir mat, pour un joint noir et non un filet clair
for f in F[cote]: E.polygon([tuple(p) for p in u[f[f >= 0]]], fill=1, outline=1)
pf = Image.new("L", (N, N)); E = ImageDraw.Draw(pf)
for f in F[~cote]: E.polygon([tuple(p) for p in u[f[f >= 0]]], fill=1)
ch = nd.binary_dilation(np.asarray(pc) > 0, iterations=4) & ~(np.asarray(pf) > 0)
pm = Image.new("L", (N, N)); E = ImageDraw.Draw(pm)
for f in F: E.polygon([tuple(p) for p in u[f[f >= 0]]], fill=1, outline=1)
m = np.asarray(pm) > 0; zo = nd.binary_dilation(m, iterations=6); r = np.random.default_rng(4); b = nd.zoom(r.standard_normal((41, 41)), N / 41 + .02, order=3)[:N, :N]; b /= b.std(); os.makedirs(Q + "sortie/texture_plafond", exist_ok=True)
for s in ("ALBD", "COMP", "NORM"):
    a = np.asarray(Image.open(Q + "sortie/texture/CKP_COQUE_%s.png" % s).convert("RGB")).copy(); a0 = a.copy()
    if s == "ALBD": a[zo] = np.clip(np.array([205, 193, 173.]) * (1 + .006 * b[zo][:, None]) + r.uniform(-.5, .5, (zo.sum(), 1)), 0, 255).round(); a[ch] = (26, 26, 27)
    elif s == "COMP": a[zo] = np.stack([np.full(zo.sum(), 255), np.round(148 + 2 * b[zo]).clip(140, 156), np.zeros(zo.sum())], 1)
    else: a[zo] = (128, 128, 255)
    a[cy - ph // 2:cy + ph // 2, cx - pw // 2:cx + pw // 2] = {"ALBD": (12, 12, 13), "COMP": (255, 230, 0), "NORM": (128, 128, 255)}[s]; zo2 = zo.copy(); zo2[cy - ph // 2:cy + ph // 2, cx - pw // 2:cx + pw // 2] = True
    print(s, "pixels changes hors du panneau", int(((a != a0).any(-1) & ~zo2).sum()), "recouvre une piece gardee", int((zo2 & (np.asarray(im) > 0)).sum())); Image.fromarray(a).save(Q + "sortie/texture_plafond/CKP_COQUE_%s.png" % s, compress_level=6)

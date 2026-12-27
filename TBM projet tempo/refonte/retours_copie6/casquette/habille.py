# -*- coding: utf-8 -*-
"""habille.py : UV de la casquette (une seule feuille detendue, 1,1 px/mm, partagee par les deux cotes), rangement dans l'atlas CKP_COQUE a la place de l'ancienne, peinture des trois cartes. Ecrit pose.npz et texture/CKP_COQUE_*.png (dossier d'essai)."""
import sys, os, numpy as np; from PIL import Image, ImageDraw; from scipy.signal import fftconvolve; from scipy import ndimage as nd; from scipy.interpolate import RectBivariateSpline
import maille as M; from forme import K, plan, NU, NV; import atlas
N, DENS, MG, IN = 4096, 1.1, 8, 25.4; SRC = M.sys.argv[1] if len(M.sys.argv) > 1 else "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/sortie/texture/"; m = np.load("maille.npz"); os.makedirs("texture", exist_ok=True)
# ---- feuille detendue sur la grille d'origine (cote gauche)
td = np.r_[np.linspace(M.T0, 0, 61)[:-1], np.arange(0, NU + 1)]; jd = np.arange(NV + 1.); G = M.base(np.repeat(td, len(jd)), np.tile(jd, len(td))).reshape(len(td), len(jd), 3); a, b = G.shape[:2]; ID = np.arange(a * b).reshape(a, b)
JC = M.JC; GB = G.copy(); GB[:, :, 1] += M.bosse_h(G.reshape(-1, 3))[0].reshape(a, b)      # le dessus porte la bosse
def etirement(V, U, F):
    P = V[F] * IN; q = U[F] if U.ndim == 2 else U; x = M.unit(P[:, 1] - P[:, 0]); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ar = np.linalg.norm(n, axis=1); y = M.unit(np.cross(n, x)); L = np.stack([np.stack([((P[:, i] - P[:, 0]) * w).sum(1) for w in (x, y)], -1) for i in (1, 2)], -1); L = L + np.eye(2) * 1e-9; J = np.stack([q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]], -1) @ np.linalg.inv(L); s = np.linalg.svd(J, compute_uv=False); return s, ar / 2
FE = []
for j0, j1, jm in ((0, JC, 20), (JC, NV, 8)):
    H = (GB if j0 else G)[:, j0:j1 + 1]; b2 = H.shape[1]; ID = np.arange(a * b2).reshape(a, b2); Fq = np.stack([ID[:-1, :-1], ID[1:, :-1], ID[1:, 1:], ID[:-1, 1:]], -1).reshape(-1, 4); sm = np.r_[0, np.cumsum(np.linalg.norm(np.diff(H[:, jm], axis=0), axis=1))]; sv = np.c_[np.zeros(a), np.cumsum(np.linalg.norm(np.diff(H, axis=1), axis=2), axis=1)]; U0_ = np.stack([np.repeat(sm[:, None], b2, 1), sv - sv[:, jm:jm + 1]], -1).reshape(-1, 2) * IN
    k = K.Maille(H.reshape(-1, 3), H.reshape(-1, 3) * 0, Fq, U0_); [k := K.detend(k, 60) for _ in range(4)]; UV = k.UV.reshape(a, b2, 2); s, ar = etirement(k.V, k.UV, k.triangles()); g = ar > 1e-3; o_ = np.argsort(s[g, 0] / s[g, 1]); print("feuille", j0, j1, "allongement (aire) p95 p99", (s[g, 0] / s[g, 1])[o_][np.searchsorted(np.cumsum(ar[g][o_]) / ar[g].sum(), [.95, .99])].round(3)); FE.append([RectBivariateSpline(td, np.arange(j0, j1 + 1.), UV[:, :, i], kx=1, ky=1, s=0) for i in (0, 1)])
feuille = lambda A, h: np.stack([q.ev(A[:, 0], A[:, 1]) for q in FE[h]], 1) * DENS
# ---- place dans l'atlas
occ = nd.binary_dilation(atlas.garde(), iterations=MG); garde = atlas.garde(); occ[:MG] = occ[-MG:] = 1; occ[:, :MG] = occ[:, -MG:] = 1
def place(tris, rots=(0, 1)):
    global occ
    for rot in rots:
        v = tris if not rot else np.stack([-tris[..., 1], tris[..., 0]], -1); o = v.min((0, 1)); v = v - o + 1; w, h = np.ceil(v.max((0, 1))).astype(int) + 2; im = Image.new("L", (int(w), int(h))); D = ImageDraw.Draw(im); [D.polygon([tuple(p) for p in t], fill=1, outline=1) for t in v]; B0 = np.asarray(im) > 0; q = 4; A = occ.reshape(N // q, q, N // q, q).max((1, 3)).astype(np.float32); B = np.pad(B0, ((0, -h % q), (0, -w % q))); B = B.reshape(B.shape[0] // q, q, B.shape[1] // q, q).max((1, 3)).astype(np.float32); r = fftconvolve(A, B[::-1, ::-1], "valid"); y, x = np.where(r < .5)
        if len(y): i = np.argmin(-y * 1. - x * .001); X, Y = x[i] * q, y[i] * q; z = np.zeros((N, N), bool); z[Y:Y + h, X:X + w] = B0; occ |= nd.binary_dilation(z, iterations=MG); return v + [X, Y], z, rot, o, np.array([X, Y])
    raise SystemExit("pas de place")
sens = lambda T_, U: np.sign(np.sum((U[:, 1, 0] - U[:, 0, 0]) * (U[:, 2, 1] - U[:, 0, 1]) - (U[:, 1, 1] - U[:, 0, 1]) * (U[:, 2, 0] - U[:, 0, 0])))
va = np.load("casq_avant.npz"); s0 = sens(None, va["U"][(va["fin"] == 0) & (va["T"][:, :, 0].mean(1) > 0)]); out = dict(T=[], N=[], U=[], F=[]); clair = np.zeros((N, N), bool); FEU = {}
VR = []
for h in (0, 1):
    u = lambda c: feuille(m[c + "_A"], h)[m[c + "_F"][m[c + "_haut"] == h]]; mir = 1 if sens(None, u("G")) == s0 else -1; pl, z, rot, o, XY = place(np.concatenate([u("G"), u("D")]) * [mir, 1]); clair |= z; print("feuille", h, "rangee en", XY, "rot", rot, "taille", np.ptp(pl, axis=(0, 1)).round())
    VR.append(lambda A, h=h, mir=mir, rot=rot, o=o, XY=XY: (lambda v: (np.stack([-v[..., 1], v[..., 0]], -1) if rot else v) - o + 1 + XY)(feuille(A, h) * [mir, 1]))
def coins(c): F, ha = m[c + "_F"], m[c + "_haut"]; return np.where(ha[:, None, None], VR[1](m[c + "_A"])[F], VR[0](m[c + "_A"])[F])
noirp, zn, *_ = place(np.array([[[0, 0], [120, 0], [120, 40]], [[0, 0], [120, 40], [0, 40.]]])); c0 = noirp.min((0, 1)) + 6
sig = {}      # reperes de position pour l'ombre
for c, sg in (("G", 1), ("D", -1)):
    A, F, no, V, Nn, n0 = (m[c + "_" + k_] for k_ in ("A", "F", "noir", "V", "N", "n")); U = coins(c); T_ = V[F] * [sg, 1, 1]; NN = Nn[F].copy(); NN[no] = n0[F][no]; NN = NN * [sg, 1, 1]; s, ar = etirement(V, U[~no], F[~no]); g = ar > .02; print(c, "densite px/mm p1 p50 p99", np.percentile(np.sqrt(s[g].prod(1)), [1, 50, 99]).round(3), "allongement p50 p95 p99", np.percentile(s[g, 0] / s[g, 1], [50, 95, 99]).round(2))
    if sg < 0: T_, NN, U = T_[:, ::-1], NN[:, ::-1], U[:, ::-1]
    U[no] = c0 + (U[no] - U[no].min((0, 1))) * .02 % 1 ; q = np.array([[0, 0], [20, 0], [0, 20.]]); U[no] = c0 + (q if s0 > 0 else q[:, ::-1]); out["T"].append(T_); out["N"].append(NN); out["U"].append(U); out["F"].append(no.astype(int))
for c, sg in (("G", 1), ("D", -1)):
    g_ = m[c + "_dos_G"]; f_ = m[c + "_dos_F"]
    if sg > 0:      # meme feuille des deux cotes : les colonnes sont les memes
        v0 = g_[::-1].reshape(-1, 3); lo = np.r_[0, np.cumsum(np.linalg.norm(np.diff(g_[-1], axis=0), axis=1))]; ha = np.linalg.norm(np.diff(g_, axis=0), axis=2); ha = np.concatenate([np.cumsum(ha[::-1], 0)[::-1], np.zeros((1, len(lo)))]); u = np.stack([np.repeat(lo[None], len(g_), 0), ha], -1).reshape(-1, 2) * IN; kd = K.Maille(g_.reshape(-1, 3), g_.reshape(-1, 3) * 0, np.c_[f_, np.full(len(f_), -1)], u); [kd := K.detend(kd, 60) for _ in range(4)]; u = kd.UV * DENS; u = u if sens(None, u[f_]) == s0 else u * [-1, 1]
    else: print("dos : ecart des deux cotes (mm)", np.abs(g_ - m["G_dos_G"]).max() * IN if g_.shape == m["G_dos_G"].shape else "FORMES DIFFERENTES"); u = ug
    if sg > 0: ug = u; p, z, rd, od, XD = place(u[f_] , rots=(0,)); clair |= nd.binary_dilation(z, iterations=8); lim = p.max((0, 1))
    U = u[f_] - od + 1 + XD; U = np.clip(U, None, lim); T_, NN = m[c + "_dos_V"][f_] * [sg, 1, 1], m[c + "_dos_N"][f_] * [sg, 1, 1]
    if sg < 0: T_, NN, U = T_[:, ::-1], NN[:, ::-1], U[:, ::-1]
    s, ar = etirement(T_.reshape(-1, 3), U, np.arange(len(T_) * 3).reshape(-1, 3)); g = ar > .3; print("dos de la bosse", c, "densite", np.percentile(np.sqrt(s[g].prod(1)), [5, 50, 95]).round(2), "allongement p50 p95", np.percentile(s[g, 0] / s[g, 1], [50, 95]).round(2)); out["T"].append(T_); out["N"].append(NN); out["U"].append(U); out["F"].append(np.zeros(len(T_), int))
q = np.array([[0, 0], [20, 0], [0, 20.]]); q = q if s0 > 0 else q[:, ::-1]; nt = len(m["N_T"]); out["T"].append(m["N_T"]); out["N"].append(m["N_N"]); out["U"].append(np.tile(c0 + q, (nt, 1, 1))); out["F"].append(np.ones(nt, int))
# ---- la bosse HOMESAFE : ses ilots reduits a la meme densite, avec leurs cartes
B_U, B_L = m["B_U"] * N, m["B_L"]; gr = []
for l in np.unique(B_L):
    i = B_L == l; bb = np.r_[B_U[i].min((0, 1)), B_U[i].max((0, 1))]; w = [g_ for g_ in gr if (g_[1][:2] < bb[2:]).all() and (bb[:2] < g_[1][2:]).all()]
    if w: w[0][0].append(l); w[0][1] = np.r_[np.minimum(w[0][1][:2], bb[:2]), np.maximum(w[0][1][2:], bb[2:])]
    else: gr.append([[l], bb])
def dens(T_, U): return np.sqrt(np.abs((U[:, 1, 0] - U[:, 0, 0]) * (U[:, 2, 1] - U[:, 0, 1]) - (U[:, 1, 1] - U[:, 0, 1]) * (U[:, 2, 0] - U[:, 0, 0])).sum() / (np.linalg.norm(np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]), axis=1).sum() * IN * IN))
d0 = dens(m["B_T"], B_U); sc = DENS / d0; print("bosse : densite", d0.round(3), "ilots", len(gr)); U2 = np.zeros_like(B_U); rep = []
for ls, bb in gr:
    i = np.isin(B_L, ls); p, z, _, o2, XY2 = place(B_U[i] * sc, rots=(0,)); U2[i] = p; rep.append((z, o2, XY2))
out["T"].append(m["B_T"]); out["N"].append(m["B_N"]); out["U"].append(U2); out["F"].append(np.zeros(len(U2), int)); R = {k_: np.concatenate(v) for k_, v in out.items()}
# ---- ombre : contact avec la paroi et la planche, position lue sur la feuille
omb = np.full((N, N), 1.0); im = Image.new("F", (N, N), 0.)
A, F, V, d = m["G_A"], m["G_F"], m["G_V"], M.dist0(m["G_P"], M.mur(1))[0]; d[np.unique(F[m["G_noir"]])] = 1.0; print("ombre : distance vraie a la paroi, t < 20 min mm", d[A[:, 0] < 20].min().round(1)); dp, kp = M.pied(m["G_P"], A[:, 1]); pc = np.where(m["G_P"][:, 0] > 18.7, np.maximum(plan(V[:, 1]) - V[:, 2], 0) * IN, 99.); pc = np.where(A[:, 1] < 30, pc, 99.); O_ = (1 - .55 * np.exp(-np.maximum(d, 0) / 9)) * (1 - .5 * np.exp(-pc / 9)); 
from scipy.interpolate import LinearNDInterpolator
for h in (0, 1):
    v = np.unique(F[m["G_haut"] == h]); UU = VR[h](A[v]); x0, y0 = np.floor(UU.min(0)).astype(int); x1, y1 = np.ceil(UU.max(0)).astype(int); yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]; w = LinearNDInterpolator(UU, O_[v])(xx, yy); ii = nd.distance_transform_edt(np.isnan(w), return_distances=False, return_indices=True); w = nd.gaussian_filter(w[tuple(ii)], 1.5); c_ = np.zeros((N, N), bool); D_ = Image.new("L", (N, N)); E_ = ImageDraw.Draw(D_); [E_.polygon([tuple(p) for p in t], fill=1, outline=1) for t in VR[h](A)[F[m["G_haut"] == h]]]; c_ = nd.binary_dilation(np.asarray(D_) > 0, iterations=6)[y0:y1 + 1, x0:x1 + 1]; omb[y0:y1 + 1, x0:x1 + 1] = np.where(c_, w, omb[y0:y1 + 1, x0:x1 + 1])
zo = nd.binary_dilation(clair, iterations=6); nz = nd.binary_dilation(zn, iterations=5); rg = np.random.default_rng(3); b = nd.zoom(rg.standard_normal((61, 61)), N / 61 + .02, order=3)[:N, :N]; b /= b.std()
for s in ("ALBD", "COMP", "NORM"):
    im = Image.open(SRC + "CKP_COQUE_%s.png" % s).convert("RGB"); a = np.asarray(im).copy(); a0 = a.copy()
    if s == "ALBD": a[zo] = np.clip(np.array([28, 27.5, 30.]) + .35 * b[zo][:, None] + rg.uniform(-.5, .5, (zo.sum(), 1)), 0, 255).round(); a[nz] = (12, 12, 13)
    elif s == "COMP": a[zo] = np.stack([(omb[zo] * 255).round(), np.round(.80 * 255 + 1.5 * b[zo]).clip(0, 255), np.zeros(zo.sum())], 1); a[nz] = (150, 225, 0)
    else: a[zo | nz] = (128, 128, 255)
    for z, o2, XY2 in rep:
        y, x = np.nonzero(nd.binary_dilation(z, iterations=6)); px = (np.stack([x, y], 1) + .5 - XY2 - 1 + o2) / sc - .5; a[y, x] = np.stack([nd.map_coordinates(nd.gaussian_filter(a0[:, :, c].astype(np.float32)[int(px[:, 1].min()) - 4:int(px[:, 1].max()) + 5, int(px[:, 0].min()) - 4:int(px[:, 0].max()) + 5], .45), [px[:, 1] - int(px[:, 1].min()) + 4, px[:, 0] - int(px[:, 0].min()) + 4], order=1, mode="nearest") for c in range(3)], 1).round()
        if s == 'ALBD': a[y, x] = np.array([28, 27.5, 30.]).round()
        if s == 'COMP': a[y, x, 1] = round(.80 * 255)
    tt = zo | nz; 
    for z, *_ in rep: tt = tt | nd.binary_dilation(z, iterations=6)
    print(s, "sur une piece gardee", int((tt & garde).sum()), "change ailleurs", int(((a != a0).any(-1) & ~tt).sum())); Image.fromarray(a).save("texture/CKP_COQUE_%s.png" % s, compress_level=4)
# ---- quelques triangles couches au pied de la bosse (12 par cote, 0,1 a 5 mm2) : la normale de sommet ne doit jamais tourner le dos a la face
gf = np.cross(R["T"][:, 1] - R["T"][:, 0], R["T"][:, 2] - R["T"][:, 0]); gl = np.linalg.norm(gf, axis=1); gf = gf / np.maximum(gl, 1e-12)[:, None]; R["N"] = M.unit(R["N"].astype(float)); cz = (R["N"] * gf[:, None]).sum(2); ma = (cz < .5) & (R["F"] == 0)[:, None] & (gl > 1e-7)[:, None]; R["N"] = np.where(ma[..., None], M.unit(R["N"] + gf[:, None] * (.75 - cz)[..., None]), R["N"]); print("normales redressees", int(ma.sum()), "coins ; pire cosinus apres", (R["N"] * gf[:, None]).sum(2)[(R["F"] == 0) & (gl > 1e-7)].min().round(2))
np.savez("pose.npz", T=R["T"], N=R["N"], U=R["U"] / N, F=R["F"]); print("pose.npz", len(R["T"]), "triangles ; UV", R["U"].min().round(), R["U"].max().round())

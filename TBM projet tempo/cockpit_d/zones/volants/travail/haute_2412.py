# -*- coding: utf-8 -*-
"""Forme haute de la peau du volant (numpy, sans Blender) : corps, cuir (grain, plis, couture centrale, deux surpiqures, pince), bague, deux coques avec leur ligne de joint.
Ecrit travail/haute.npz : une grille par piece et par corne (0 exterieure, 1 interieure), en mm, repere du demi-volant x > 0 ; fils : points des surpiqures."""
import sys, time; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from corrige import *
from scipy.interpolate import make_interp_spline, PchipInterpolator, CubicSpline
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
SEAM_T = np.array([4.0, 4.15, 4.5, 5.1, 5.8, 6.5, 7.5, 8.2, 8.9, 9.1]); SEAM_A = np.array([69., 70, 76, 91, 101, 105, 97, 91, 86, 85])      # angle de la couture releve sur les photos
def seam(t): return PchipInterpolator(SEAM_T, SEAM_A, extrapolate=True)(t)
def surf(tt, th):
    """surface du tube a des t quelconques (le sens de la section se lit a t = 7)"""
    tt = np.asarray(tt, float); u = np.unique(np.r_[tt, 7.0]); return FV.surf(C, R, ex, u, th)[np.searchsorted(u, tt)]
def pas_t(t0, t1, pas, bords=(1, 1)):
    """rangs a pas constant (mm) entre t0 et t1, serres pres des bords"""
    tt = np.linspace(t0, t1, 600); P = surf(tt, np.radians([90., 180, 270, 0])).mean(1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = s[-1]; f = np.array([0, .08, .16, .25, .35, .46, .6, .76, .95, 1.2, 1.5, 1.85]); m = np.linspace(2.2 if bords[0] else 0, L - (2.2 if bords[1] else 0), int((L - 4) / pas) + 1); q = np.unique(np.r_[f if bords[0] else [], m, L - f if bords[1] else []]); return np.interp(q, s, tt), q, L
def cadre_tube(tt, na):
    th = np.linspace(0, 2 * np.pi, na, endpoint=False); P = surf(tt, th); return P, normales_ouvertes(P), np.degrees(th)
def normales_ouvertes(P):
    du = np.roll(P, -1, 1) - np.roll(P, 1, 1); dv = np.gradient(P, axis=0); n = np.cross(du, dv); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9); s = np.sign((n * (P - P.mean(1, keepdims=True))).sum(-1).mean()); return n * s
def arcs(P):
    """longueur d'arc le long de chaque anneau depuis l'angle 0, et tour complet"""
    d = np.linalg.norm(np.roll(P, -1, 1) - P, axis=-1); c = np.cumsum(d, 1); return np.concatenate([np.zeros((len(P), 1)), c[:, :-1]], 1), c[:, -1]
def bruit(rg, forme, sig):
    b = gaussian_filter(rg.standard_normal(forme), sig, mode=("nearest", "wrap")); return b / b.std()
def cuir(graine, na=400, pas=.30):
    rg = np.random.default_rng(graine); tt, s, L = pas_t(T_CUIR, T_BAG, pas); P, N, th = cadre_tube(tt, na); A, tour = arcs(P); nt = len(tt); sm = seam(tt); k = sm / 360 * na; i0 = np.floor(k).astype(int); fr = k - i0; r = np.arange(nt); As = A[r, i0] + fr * (np.where(i0 + 1 < na, A[r, (i0 + 1) % na], tour) - A[r, i0]); q = A - As[:, None]; q = (q + tour[:, None] / 2) % tour[:, None] - tour[:, None] / 2; S = np.broadcast_to(s[:, None], q.shape); aq = np.abs(q)
    # longueur d'arc le long de la couture : pas regulier des points
    X = np.stack([P[r, i0 % na, c] * (1 - fr) + P[r, (i0 + 1) % na, c] * fr for c in range(3)], 1); ss = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; pitch = 2.45; ph = 2 * np.pi * ss[:, None] / pitch
    h = np.full(q.shape, .30)
    # grain : petites bosses allongees autour du tube, sillons fins
    m = int(L * tour.mean() / 2.3); xy = np.c_[rg.uniform(-3, L + 3, m), rg.uniform(0, 1, m)]
    ta = tour.mean(); x = np.c_[xy[:, 0] / 1.05, xy[:, 1] * ta / 1.6]
    for _ in range(3):                                      # repartition reguliere (Lloyd approche)
        t_ = cKDTree(x); d_, j_ = t_.query(x, k=5); x = x + .35 * (x - x[j_[:, 1:]].mean(1))
    xt = np.vstack([x, x + [0, ta / 1.6], x - [0, ta / 1.6]]); Q = np.c_[(S / 1.05).ravel(), (A / tour[:, None] * ta / 1.6).ravel()]; w1 = bruit(rg, q.shape, 7).ravel() * .22; w2 = bruit(rg, q.shape, 7).ravel() * .22; d, _ = cKDTree(xt).query(Q + np.c_[w1, w2], k=2); g = np.tanh((d[:, 1] - d[:, 0]) / .42).reshape(q.shape); amp = .085 + .025 * np.clip(bruit(rg, q.shape, 40), -1.5, 1.5); h += amp * (g - .6)
    # plis : nombreux et serres a l'interieur du coude, rares ailleurs, tires depuis le bord du moyeu
    At = np.broadcast_to(th[None], q.shape); da = (At - 180 + 180) % 360 - 180; tm = np.interp(s, s, tt)
    def pli(sc, ac, long_, larg, prof, tilt):
        """creux fin : centre (s, arc), direction autour du tube penchee de tilt"""
        c, si = np.cos(tilt), np.sin(tilt); R_ = long_ * .6 + 3; i = np.nonzero(np.abs(s - sc) < R_)[0]
        if not len(i): return
        i = slice(i[0], i[-1] + 1); ds = S[i] - sc; dq = (A[i] - ac + tour[i, None] / 2) % tour[i, None] - tour[i, None] / 2; u = dq * c + ds * si; v = -dq * si + ds * c; v = v + .5 * np.sin(u / long_ * 4 + sc) * larg * 1.6; f = np.clip(1 - (2 * u / long_) ** 2, 0, 1) ** 1.5; h[i] -= prof * f * (np.exp(-(v / larg) ** 2) - .45 * np.exp(-(v / (2.6 * larg)) ** 2))
    n1 = 0
    for _ in range(1500):
        t = rg.uniform(T_CUIR + .05, T_BAG - .05); a = rg.uniform(0, 360); d18 = abs((a - 190 + 180) % 360 - 180); w = np.exp(-((t - 5.7) / .75) ** 2) * np.exp(-(d18 / 62) ** 2) + .06 + .25 * np.exp(-((t - 4.35) / .3) ** 2) * (d18 < 110)
        if rg.uniform() > w or abs((a - seam(t) + 180) % 360 - 180) < 17: continue
        i = np.searchsorted(tt, t); ac = a / 360 * tour[min(i, nt - 1)]; fort = np.exp(-((t - 5.7) / .7) ** 2) * np.exp(-(d18 / 55) ** 2); pli(np.interp(t, tt, s), ac, rg.uniform(4, 9) + 9 * fort * rg.uniform(.4, 1), rg.uniform(.32, .5), rg.uniform(.08, .16) + .16 * fort * rg.uniform(.3, 1), rg.normal(0, .22)); n1 += 1
    for _ in range(46):                                     # plis de tension partant du bord bas
        a = rg.uniform(0, 360)
        if abs((a - 70 + 180) % 360 - 180) < 16: continue
        Ln = rg.uniform(7, 19); pli(2.2 + Ln * .5, a / 360 * tour[0], Ln, rg.uniform(.35, .55), rg.uniform(.08, .20), np.pi / 2 + rg.normal(0, .16))
    # couture centrale : deux bords replies qui se touchent, puis deux surpiqures
    h += .22 / (1 + np.exp((aq - 4.4) / .35)); h += -.62 * np.exp(-((aq - .95) / .40) ** 2) + .10 * np.exp(-(q / .5) ** 2) - .30 * np.exp(-((aq - 3.3) / .42) ** 2) * (.72 + .28 * np.cos(ph)); h += .13 * np.exp(-((aq - 4.35) / .55) ** 2) * np.cos(ph) + .07 * np.exp(-((aq - 2.4) / .45) ** 2) * np.cos(ph)
    # pince du coude : couture sans fil, de la couture centrale a l'interieur du coude
    ap = np.clip((At - 100) / 78, 0, 1); tp = 5.80 - .20 * ap; sp = np.interp(tp, tt, s); dp = (S - sp); on = sst((At - 104) / 16) * sst((176 - At) / 16); h += on * (-.45 * np.exp(-(dp / .32) ** 2) + .07 * np.exp(-((np.abs(dp) - 1.1) / .55) ** 2)); lo = h.copy()
    # bords : roule sous lui-meme au moyeu avec un jonc, glisse sous la bague en haut
    b = S; e = L - S; h += .34 * np.exp(-((b - 1.25) / .62) ** 2) - .20 * np.exp(-((b - 2.9) / .8) ** 2); h -= 1.5 * np.clip(1 - b / .85, 0, 1) ** 2; h -= 1.3 * np.clip(1 - e / .75, 0, 1) ** 2; G = P + h[..., None] * N
    # points des surpiqures : segments au fond du sillon
    fils = []
    for sg in (-3.3, 3.3):
        n = int(ss[-1] / pitch)
        for m_ in range(1, n - 1):
            z = []
            for x_ in np.linspace(-.40, .40, 7):
                sv = (m_ + .5 + x_) * pitch; ir = np.interp(sv, ss, r); i = int(ir); f = ir - i; i2 = min(i + 1, nt - 1); ac = As[i] * (1 - f) + As[i2] * f + sg; tc = tour[i]; j_ = np.interp(ac % tc, np.r_[A[i], tc], np.arange(na + 1)); jj = int(j_) % na; g2 = j_ - int(j_); p = (P[i, jj] * (1 - g2) + P[i, (jj + 1) % na] * g2) * (1 - f) + (P[i2, jj] * (1 - g2) + P[i2, (jj + 1) % na] * g2) * f; z.append(np.r_[p + N[i, jj] * (.34 - .62 * abs(x_ / .40) ** 3), N[i, jj]])
            fils.append(z)
    return G, np.array(fils), dict(rangs=nt, longueur=L, tour=(tour.min(), tour.max()), plis=n1)
def arrondi_bord(d, r=.42, prof=.55): return -prof * np.clip(1 - d / r, 0, 1) ** 2
def tube_lisse(t0, t1, pas, na, bords, S=None, dec=0.0):
    tt, s, L = pas_t(t0, t1, pas, bords); P, N, th = cadre_tube(tt, na); h = np.full(P.shape[:2], dec)
    if bords[0]: h += arrondi_bord(s)[:, None]
    if bords[1]: h += arrondi_bord(L - s)[:, None]
    if S is not None:                                       # raccord au champ de la tete, progressif
        Q = S.proj(P, 3); w = sst((tt - (t1 - .55)) / .55)[:, None, None]; P = P * (1 - w) + Q * w
    return P + h[..., None] * N
def coque(P, S, k=11):
    """panneau de la tete, dense, bord arrondi sur la ligne de joint"""
    m, n = P.shape[:2]; f = np.array([0, .012, .025, .04, .058, .08, .105, .135, .17, .22, .28, .36, .46, .58, .72, .86]); g = lambda q: np.unique(np.r_[f, np.linspace(1, q - 2, (q - 3) * k + 1), q - 1 - f]); a, b = g(m), g(n); Q = make_interp_spline(np.arange(n), make_interp_spline(np.arange(m), P, k=3, axis=0)(a), k=3, axis=1)(b); B = Q.copy(); In = Q[1:-1, 1:-1]; Q[1:-1, 1:-1] = S.proj(In, 5, 1.0); v, gr = S.val(Q); N = gr / np.maximum(np.linalg.norm(gr, axis=-1, keepdims=True), 1e-9)
    d = np.minimum.reduce([np.linalg.norm(Q - Q[:1], axis=-1), np.linalg.norm(Q - Q[-1:], axis=-1), np.linalg.norm(Q - Q[:, :1], axis=-1), np.linalg.norm(Q - Q[:, -1:], axis=-1)]); return Q + arrondi_bord(d)[..., None] * N, N
if __name__ == "__main__":
    t0 = time.time(); S = Surface(np.load(V + "travail/champ_tete.npz")["f"].astype(float)); z = np.load(V + "travail/grille_bas.npz"); O = {}
    for c in (0, 1): O["cuir%d" % c], O["fils%d" % c], inf = cuir(11 + c); print("cuir", c, O["cuir%d" % c].shape, inf, "points", O["fils%d" % c].shape, "%.0f s" % (time.time() - t0), flush=True)
    O["corps"] = tube_lisse(0, T_CUIR, .9, 260, (0, 1)); O["bague"] = tube_lisse(T_BAG, T_COQ, .5, 260, (1, 1), S, .12); O["pil"], _ = coque(z["pil"].astype(float), S); O["nez"], _ = coque(z["nez"].astype(float), S); print({k: v.shape for k, v in O.items()}, "%.0f s" % (time.time() - t0)); np.savez_compressed(V + "travail/haute_neuf.npz", **{k: v.astype(np.float32) for k, v in O.items()}); import os; os.replace(V + "travail/haute_neuf.npz", V + "travail/haute.npz")

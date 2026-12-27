# -*- coding: utf-8 -*-
"""Cuir des poignees (forme haute, numpy et scipy), refait le 25/12 d'apres onze releves a plat des photos calees (deroule.py) :
   couture : ligne corrigee (l'ancienne s'ecartait jusqu'a 8 mm a mi-hauteur), points tous les 3,0 mm, deux rangs a 3,0 mm de l'axe ; pince du coude a t = 5,58 ; lacage cote nez, pas 5,2 mm (vu sur 01b) ;
   grain : cellules de 1,5 mm le long et 2,2 mm autour, rides en travers tous les 1,6 a 2 mm, sillons de 0,4 a 0,5 mm : meme echelle que le cuir commun de la cabine (sillons de 0,5 a 0,7 mm, un tous les 1,5 a 2 mm)."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
SEAM_T = np.array([4.0, 4.15, 4.5, 4.93, 5.38, 5.83, 6.3, 6.78, 7.28, 7.8, 8.35, 8.9, 9.1]); SEAM_A = np.array([70.3, 71.0, 74.4, 81.0, 85.2, 85.0, 82.6, 80.6, 79.5, 79.0, 78.8, 79.2, 79.5])
def seam(t): return PchipInterpolator(SEAM_T, SEAM_A, extrapolate=True)(t)
PAS, RANG, LACET, PAS_L, T_PINCE = 3.0, 3.0, 325.0, 5.2, 5.575
sst = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def tuile(rg, tour, L, px=.08):
    """creux du cuir a plat, de 0 a 1 ; raccordable autour du tube (x), libre le long (y)"""
    nx, ny = int(round(tour / px)), int(round((L + 10) / px)); dx, dy = tour / nx, px; X, Y = np.meshgrid((np.arange(nx) + .5) * dx, (np.arange(ny) + .5) * dy); fx, fy = np.meshgrid(np.fft.fftfreq(nx, dx), np.fft.fftfreq(ny, dy))
    def br(ech, sx=1., ang=0., larg=.45): c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang)); u, v = fx * c + fy * s, -fx * s + fy * c; r = np.hypot(u * sx, v); z = np.fft.ifft2(np.fft.fft2(rg.standard_normal((ny, nx))) * np.exp(-((r - 1 / ech) / (larg / ech)) ** 2)).real; return z / z.std()
    def ride(ech, sx, ang, w): z = br(ech, sx, ang, .32); g = np.hypot((np.roll(z, -1, 0) - np.roll(z, 1, 0)) / (2 * dy), (np.roll(z, -1, 1) - np.roll(z, 1, 1)) / (2 * dx)); return np.exp(-(z / np.maximum(g, .9 / ech) / w) ** 2)
    a = 2.2 / 1.5; m = int(L * tour / (1.5 * 2.2 * .92)); x = np.c_[rg.uniform(0, tour / a, m), rg.uniform(0, L + 10, m)]; bx = [tour / a, 1e6]
    for _ in range(4): t = cKDTree(x, boxsize=bx); d, j = t.query(x, k=6); e = x[:, None] - x[j[:, 1:]]; e[..., 0] -= np.round(e[..., 0] / bx[0]) * bx[0]; x = x + .33 * e.mean(1); x[:, 0] %= bx[0]; x[:, 1] = np.clip(x[:, 1], 0, L + 10)
    w1, w2 = .24 * br(5.5), .24 * br(5.5); d, j = cKDTree(x, boxsize=bx).query(np.c_[((X + w1) / a).ravel() % bx[0], np.clip(Y + w2, 0, 1e5).ravel()], k=2, workers=-1); b = ((d[:, 1] - d[:, 0]) / 2).reshape(X.shape); e = np.clip(b / .23, 0, 1); cel = (1 - e * e * (3 - 2 * e)) * (.45 + .55 * rg.random(m))[j[:, 0]].reshape(X.shape)
    force = 1 + .22 * np.clip(br(16, 1.6), -1.6, 1.6); S = np.maximum(np.maximum(1.0 * ride(3.9, 3.0, 7, .20) * np.clip(.82 + .30 * br(9, 1.6), .25, 1.1), .85 * ride(3.1, 2.5, -11, .17) * np.clip(.74 + .36 * br(8, 1.6), .15, 1.1)), .70 * cel) * force; return gaussian_filter(S, .055 / px, mode=("nearest", "wrap")), nx, dx, dy
def cuir(graine, FV, outils, T0, T1, na=520, pas=.22):
    """grille (rangs le long, na autour, xyz) et fils (points, 7, position et normale)"""
    pas_t, cadre_tube, arcs, bruit = outils; rg = np.random.default_rng(graine); tt, s, L = pas_t(T0, T1, pas); P, N, th = cadre_tube(tt, na); A, tour = arcs(P); nt = len(tt); r = np.arange(nt); ta = float(tour.mean())
    def ligne(deg):
        """arc de la ligne d'angle deg(t), position, et ecart signe de chaque point a cette ligne"""
        k = (np.asarray(deg, float) % 360) / 360 * na; i0 = np.floor(k).astype(int) % na; f = k - np.floor(k); i1 = (i0 + 1) % na; a0 = A[r, i0]; a1 = np.where(i0 + 1 < na, A[r, i1], tour); As = a0 + f * (a1 - a0); q = A - As[:, None]; q = (q + tour[:, None] / 2) % tour[:, None] - tour[:, None] / 2; X = P[r, i0] * (1 - f)[:, None] + P[r, i1] * f[:, None]; ss = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; return As, q, ss
    As, q, ss = ligne(seam(tt)); aq = np.abs(q); Al, ql, sl = ligne(np.full(nt, LACET)); al = np.abs(ql); S = np.broadcast_to(s[:, None], q.shape); h = np.full(q.shape, .30)
    # grain, efface dans la bande amincie de la couture et au ras du lacage
    G, nx, dx, dy = tuile(rg, ta, L); g = map_coordinates(G, [np.broadcast_to((s[:, None] + 5) / dy - .5, q.shape), A / tour[:, None] * nx - .5], order=1, mode="grid-wrap"); At = np.broadcast_to(th[None], q.shape); calme = (.28 + .72 * sst((aq - 2.9) / 1.0)) * (.35 + .65 * sst((al - .6) / 1.4)); h += .06 - .20 * g * calme * (1 + .15 * np.clip(bruit(rg, q.shape, 60), -1.5, 1.5)); h += .035 * bruit(rg, q.shape, 22) * calme + .006 * bruit(rg, q.shape, 1.1)
    def pli(sc, ac, long_, larg, prof, tilt):
        """creux fin : centre (s, arc), direction autour du tube penchee de tilt"""
        c, si = np.cos(tilt), np.sin(tilt); i = np.nonzero(np.abs(s - sc) < long_ * .6 + 3)[0]
        if not len(i): return
        i = slice(i[0], i[-1] + 1); ds = S[i] - sc; dq = (A[i] - ac + tour[i, None] / 2) % tour[i, None] - tour[i, None] / 2; u = dq * c + ds * si; v = -dq * si + ds * c; v = v + .5 * np.sin(u / long_ * 4 + sc) * larg * 1.6; f = np.clip(1 - (2 * u / long_) ** 2, 0, 1) ** 1.5; h[i] -= prof * f * (np.exp(-(v / larg) ** 2) - .45 * np.exp(-(v / (2.6 * larg)) ** 2))
    n1 = 0; loin = lambda a, b: abs((a - b + 180) % 360 - 180)
    for _ in range(1300):                                   # plis : serres a l'interieur du coude, rares ailleurs
        t = rg.uniform(T0 + .05, T1 - .05); a = rg.uniform(0, 360); d18 = loin(a, 190); w = np.exp(-((t - 5.7) / .75) ** 2) * np.exp(-(d18 / 62) ** 2) + .05 + .25 * np.exp(-((t - 4.35) / .3) ** 2) * (d18 < 110)
        if rg.uniform() > w or loin(a, seam(t)) < 15 or loin(a, LACET) < 9: continue
        i = min(np.searchsorted(tt, t), nt - 1); fort = np.exp(-((t - 5.7) / .7) ** 2) * np.exp(-(d18 / 55) ** 2); pli(np.interp(t, tt, s), a / 360 * tour[i], rg.uniform(5, 10) + 9 * fort * rg.uniform(.4, 1), rg.uniform(.34, .52), rg.uniform(.10, .19) + .17 * fort * rg.uniform(.3, 1), rg.normal(.05, .20)); n1 += 1
    for _ in range(46):                                     # plis de tension partant du bord cote moyeu
        a = rg.uniform(0, 360)
        if loin(a, 71) < 15 or loin(a, LACET) < 9: continue
        Ln = rg.uniform(7, 19); pli(2.2 + Ln * .5, a / 360 * tour[0], Ln, rg.uniform(.35, .55), rg.uniform(.10, .22), np.pi / 2 + rg.normal(0, .16))
    # couture : deux bords replies qui se touchent, bande amincie, deux rangs de points ; le cuir gonfle entre les trous et se creuse au droit de chaque trou
    ph = 2 * np.pi * ss[:, None] / PAS; bi = ph + .55 * (aq - RANG); h += .20 / (1 + np.exp((aq - RANG - 1.0) / .33)); h += -.60 * np.exp(-((aq - .85) / .36) ** 2) + .12 * np.exp(-(q / .45) ** 2) - .30 * np.exp(-((aq - RANG) / .42) ** 2) * (.72 + .28 * np.cos(ph)); h -= .19 * np.exp(-((aq - RANG - 1.05) / .62) ** 2) * np.cos(bi) + .08 * np.exp(-((aq - RANG + .9) / .45) ** 2) * np.cos(bi)
    # pince du coude : du rang de points vers l'interieur du coude, elle s'efface vers 170 degres
    sp = np.interp(T_PINCE, tt, s); a0 = float(seam(T_PINCE)); dp = S - sp - .5 * np.sin((At - a0) / 26.); on = sst((At - a0 - 8) / 5) * sst((172 - At) / 26); h += on * (-.46 * np.exp(-(dp / .32) ** 2) + .08 * np.exp(-((np.abs(dp) - 1.1) / .55) ** 2))
    # lacage cote nez : deux bords bout a bout, un trou de chaque cote tous les 5,2 mm, cuir pince entre les fils
    pl = 2 * np.pi * sl[:, None] / PAS_L; h -= .46 * np.exp(-(ql / .34) ** 2); h += .30 * np.exp(-((al - 1.5) / 1.0) ** 2) * (.5 - .5 * np.cos(pl)) ** 1.0 - .30 * np.exp(-((al - 2.3) / .50) ** 2) * (.5 + .5 * np.cos(pl)) ** 4
    # bords : roule sous lui-meme au moyeu avec un jonc, glisse sous la bague en haut
    e = L - S; h += .34 * np.exp(-((S - 1.25) / .62) ** 2) - .20 * np.exp(-((S - 2.9) / .8) ** 2); h -= 1.5 * np.clip(1 - S / .85, 0, 1) ** 2; h -= 1.3 * np.clip(1 - e / .75, 0, 1) ** 2; GR = P + h[..., None] * N; fils = []
    def point(sv, ar, sref, haut):
        """un point de fil a l'abscisse sv de sa ligne, decale de ar en travers, a la hauteur haut"""
        ir = np.interp(sv, sref[0], r); i = min(int(ir), nt - 2); f = ir - i; ac = sref[1][i] * (1 - f) + sref[1][i + 1] * f + ar; tc = tour[i]; j_ = np.interp(ac % tc, np.r_[A[i], tc], np.arange(na + 1)); jj = int(j_) % na; g2 = j_ - int(j_); p = (P[i, jj] * (1 - g2) + P[i, (jj + 1) % na] * g2) * (1 - f) + (P[i + 1, jj] * (1 - g2) + P[i + 1, (jj + 1) % na] * g2) * f; return np.r_[p + N[i, jj] * haut, N[i, jj]]
    for sg in (-RANG, RANG):                                # surpiqures : le fil sort d'un trou et rentre dans le suivant
        for m in range(1, int(ss[-1] / PAS) - 1): fils.append([point((m + .5 + x) * PAS, sg, (ss, As), .44 - .78 * abs(x / .42) ** 3) for x in np.linspace(-.42, .42, 7)])
    for m in range(1, int(sl[-1] / PAS_L) - 1):             # lacage : un brin droit en travers, puis un brin en biais
        fils.append([point(m * PAS_L, 2.3 * x, (sl, Al), .52 - .85 * abs(x) ** 4) for x in np.linspace(-1, 1, 7)])
    return GR, np.array(fils), dict(rangs=nt, longueur=round(L, 1), tour=(round(float(tour.min()), 1), round(float(tour.max()), 1)), plis=n1, relief=round(float(np.percentile(h, 98) - np.percentile(h, 2)), 2))

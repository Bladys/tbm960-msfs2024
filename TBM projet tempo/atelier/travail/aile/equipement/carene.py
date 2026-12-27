# ajuste la section du corps du dessous (profondeur D, exposant p) sur la silhouette basse de quatre photos et sur la fente de F-HEGM
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from langue import *
from scipy.interpolate import PchipInterpolator as PC
C_ = 2.3 * math.pi / 180; UR_ = np.array([0, math.sin(C_), math.cos(C_)]); NR_ = np.array([0, math.cos(C_), -math.sin(C_)]); OR2 = np.array([178, -4.26, -129.35]); RC = 5.90
DEC2 = {"hegm": np.array([0, 0, -.47]), "n694": np.array([0, .19, -.45]), "a980": np.array([0, .19, -.45]), "eb554": np.array([0, .19, -.45])}
def table(L): L = sorted(L); return PC([q[0] for q in L], [q[1] for q in L], extrapolate=True)
Bt = table([(-157, .05), (-154.02, .05), (-153.9, .62), (-153.6, 1.05), (-153.0, 1.50), (-151.4, 2.20), (-149.2, 2.95), (-146.5, 3.76), (-144, 4.42), (-141.5, 4.85), (-139, 5.18), (-136.5, 5.48), (-134, 5.76), (-131.8, 5.88), (-130.5, RC), (-124, RC)])
KD = np.array([-153.6, -152, -150, -147, -143.7, -140, -136.5, -133.0]); KP = np.array([-152, -147, -143.7, -139, -134]); KE = np.array([-153.6, -148, -143.7, -139, -134])
D0 = np.array([2.1, 2.5, 3.2, 4.05, 4.85, 5.35, 5.72, 5.92]); P0 = np.array([1.6, 1.6, 1.6, 1.8, 2.0]); E0 = np.array([1.85, 1.2, .55, .3, 0.0])
A = np.arange(-153.5, -128.9, .2); TH = np.radians(np.arange(2, 179, 2.0))
def corps(D, p, E, a=A):
    d = PC(np.r_[KD, -130.5, -124], np.r_[D, RC, RC])(a); q = PC(np.r_[KP, -131.5, -124], np.r_[p, 2, 2])(a); e = PC(np.r_[-157, KE, -130, -124], np.r_[E[0], E, 0, 0])(a); b = Bt(a); r = d - e
    c, s = np.cos(TH)[None], np.sin(TH)[None]; X = b[:, None] * np.sign(c) * np.abs(c) ** (2 / q[:, None]); H = -e[:, None] - r[:, None] * s ** (2 / q[:, None]); z = (a - OR2[2])[:, None] * np.ones_like(X)
    # point : x = 178+s, w.NR = H, w.UR = z  -> y, a
    z_ = (z - H * NR_[2]) / UR_[2]; return np.stack([178 + X, OR2[1] + H * NR_[1] + z_ * UR_[1], OR2[2] + H * NR_[2] + z_ * UR_[2]], -1)
def sil(k, S, x):      # y (px) le plus bas aux colonnes x
    c = dict(CA[k]); c["pos"] = CA[k]["pos"] + DEC2[k]; q = proj(c, S.reshape(-1, 3)).reshape(S.shape[:2] + (2,)); o = []
    for x_ in x:      # pour chaque angle, y interpolé le long de a
        m = []
        for j in range(q.shape[1]):
            u, v = q[:, j, 0], q[:, j, 1]; i = np.nonzero((u[:-1] - x_) * (u[1:] - x_) <= 0)[0]
            if len(i): i = i[0]; t = (x_ - u[i]) / (u[i + 1] - u[i] + 1e-12); m.append(v[i] + t * (v[i + 1] - v[i]))
        o.append(max(m) if m else np.nan)
    return np.array(o)
OB = {"eb554": np.array([(1290 + x / 4, 1110 + y / 4) for x, y in [(1400, 918), (1500, 913), (1600, 902), (1700, 892), (1800, 879), (1900, 859), (2000, 835), (2048, 822), (2100, 805.5), (2148, 791)]]),
      "hegm": np.array([(3700, 2396), (3760, 2372), (3800, 2350), (3850, 2326), (3900, 2302), (4000, 2247), (4100, 2180), (4140, 2155), (4200, 2112), (4250, 2067), (4300, 2032)], float),
      "n694": np.array([[2978.0, 2116.0], [2990.0, 2111.1], [3002.0, 2104.1], [3014.0, 2098.1], [3026.0, 2092.2], [3038.0, 2084.2], [3050.0, 2076.3], [3062.0, 2068.3], [3074.0, 2059.4], [3086, 2050.4]]),
      "a980": np.array([[3306.0, 791.3], [3318.0, 793.0], [3330.0, 793.7], [3342.0, 795.3], [3354.0, 797.0]])}
PPI = dict(eb554=12.1, hegm=112., n694=11.7, a980=8.5); SIG = dict(eb554=.10, hegm=.08, n694=.20, a980=.25)
FENTE = np.array([(4.43, -1.0), (4.22, -1.58), (3.85, -2.25), (3.26, -2.99), (2.66, -3.62), (2.07, -4.10), (1.48, -4.39)])
def dep(q): return q[:8], q[8:13], q[13:18], q[18:21]
def res(q, det=False):
    D, p, E, off = dep(q); S = corps(D, p, E); r = []; o = dict(eb554=off[0], n694=off[1], a980=off[2], hegm=0.0)
    for k, ob in OB.items():
        e = (sil(k, S, ob[:, 0]) - ob[:, 1]) / PPI[k]; e = np.where(np.isfinite(e), e, 0)
        if det: print(k, "decalage %.2f in ; ecart modele - photo (in, + = modele plus bas) :" % o[k], (e - o[k]).round(2))
        r.append((e - o[k]) / SIG[k])
    b, d, e, pp = 4.45, D[4], E[2], p[2]; r.append(((np.abs(FENTE[:, 0] / b) ** pp + np.abs((FENTE[:, 1] + e) / (d - e)) ** pp) ** (1 / pp) - 1) * 4 / .06)
    r += [np.diff(p) / .35, (p - 1.8) / 1.0, (E - E0) / .25, (D - D0) / .5, off / np.array([.12, .3, .3])]; return np.concatenate(r)
q0 = np.r_[D0, P0, E0, 0, 0, 0]; print("avant"); res(q0, True)
z = least_squares(res, q0, bounds=(np.r_[np.full(8, 1.9), np.full(5, 1.15), np.full(5, -.2), -.6, -1, -1], np.r_[np.full(8, 6.1), np.full(5, 2.4), np.full(5, 2.4), .6, 1, 1]), max_nfev=25)
D, p, E, off = dep(z.x); print("apres"); res(z.x, True); print("D", dict(zip(KD, D.round(2)))); print("p", dict(zip(KP, p.round(2)))); print("E", dict(zip(KE, E.round(2)))); print("off", off.round(2))
c = dict(CA["eb554"]); c["pos"] = CA["eb554"]["pos"] + DEC2["eb554"]
for a in (-152, -153, -154, -155): print("bout EBACE a", a, "x px", proj(c, np.array([[178, -7.2, a]]))[0].round(1))

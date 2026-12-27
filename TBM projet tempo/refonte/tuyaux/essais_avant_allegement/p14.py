from flanc import *
from scipy.optimize import least_squares
k = 60; S0, S1 = 56.6, 70.4; R, G = {}, {}; Y0, Y1 = -3.0, -.35
D = []
for v in ("877", "906", "874", "854", "876", "846"):
    i = redresse(v, Image.open(VD + "v%s.png" % v), 22.68, S0, S1, -5.4, 1.7, k); D.append(i); a = np.asarray(i.convert("L"), float); r0, r1 = int((1.7 - Y1) * k), int((1.7 - Y0) * k); a = a[r0:r1]; vide = (np.asarray(i)[r0:r1] == 60).all(-1).mean(0) > .02; y = Y1 - (np.arange(a.shape[0]) + .5) / k; P = []; A = []
    for j in range(a.shape[1]):
        c = a[:, max(0, j - 3):j + 4].mean(1); c = (c - c.mean()) * np.hanning(len(c)); z = [np.sum(c * np.exp(-2j * np.pi * f * y)) for f in (5.6, 5.75, 5.9, 6.05, 6.2, 6.4)]; P.append(np.angle(np.sum(c * np.exp(-2j * np.pi * 5.9 * y)))); A.append(max(abs(q) for q in z))
    sh = -np.unwrap(P) / (2 * np.pi * 5.9); sh -= np.median(sh[int(.8 * k):int(2.0 * k)]); R[v] = sh; G[v] = ~vide; print(v, ["%.2f" % sh[int((s - S0) * k)] if not vide[int((s - S0) * k)] else "--" for s in np.arange(61, 70, .4)], [int(A[int((s - S0) * k)]) for s in np.arange(61, 70, .8)])
o = Image.new("RGB", (D[0].width * 2 + 10, D[0].height * 3 + 20), "white")
for n, i in enumerate(D): o.paste(i, ((n % 2) * (i.width + 10), (n // 2) * (i.height + 10)))
o.save(REF + "flanc3.jpg", quality=92); print(o.size)
O = {v: np.array(mire.oeil(v), float) for v in R}; sa = S0 + (np.arange(int((S1 - S0) * k)) + .5) / k; ym = (Y0 + Y1) / 2
for v in R: print(v, np.round(O[v], 1), "coef hauteur %.3f" % ((ym - O[v][1]) / (O[v][0] - 22.68)), "coef longueur a 62 : %.2f" % ((62 - O[v][2]) / (O[v][0] - 22.68)))
N = np.array([58.95, 59.1, 59.25, 59.45, 59.7, 60.2, 60.8, 61.4, 62.0, 62.6, 63.2, 64.0, 65.0, 66.0, 67.0, 68.5]); VU = ["877", "906", "874", "854", "876", "846"]; SF = np.linspace(57.5, 69.5, 700); fin = {"877": 66.7, "906": 61.6, "874": 65.9, "854": 66.0, "876": 65.7, "846": 66.4}
def prevu(p, v, d=0):
    D = np.interp(SF, N, np.r_[0, p[:len(N) - 1]]); o = O[v]; w = D / (o[0] - 22.68 - D); return SF + (SF - o[2]) * w, (ym - o[1]) * w + d * np.interp(SF, [59, 68], [0, 1])
def aj(libre):
    def res(p):
        r = []
        for i, v in enumerate(VU):
            a, b = prevu(p, v, p[-1] if libre else 0); a = np.maximum.accumulate(a); m = np.r_[True, np.diff(a) > 1e-6]; g = (sa > 57.6) & (sa < fin[v]); r.append((np.interp(sa, a[m], b[m]) + p[len(N) - 1 + i] - R[v])[g])
        D = np.r_[0, p[:len(N) - 1]]; r.append(.004 * np.diff(np.diff(D) / np.diff(N))); return np.concatenate(r)
    s = least_squares(res, np.r_[np.linspace(.05, 1, len(N) - 1), np.zeros(len(VU)), [0]], loss="soft_l1", f_scale=.01); return s.x, float(np.abs(res(s.x)[:-14]).mean())
for l in (0, 1):
    p, e = aj(l); print("derive libre" if l else "sans derive", "ecart moyen %.4f in" % e, "derive a s 68 : %.3f" % p[-1], [(float(a), round(float(b), 2)) for a, b in zip(N, np.r_[0, p[:len(N) - 1]])])

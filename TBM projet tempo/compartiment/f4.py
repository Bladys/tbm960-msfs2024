"""meme ajustement, en rapide (courbes de 90 points, jacobienne creuse) et avec des points communs plus surs."""
import sys, time
import faisceau as B
from faisceau import *
import faisceau3 as G
from scipy.sparse import lil_matrix
NC = 10
def red(C, n): return dense(np.c_[C, np.zeros(len(C))] if C.shape[1] == 2 else C, n)
SECR = {k: red(v, 90)[:, :2] for k, v in SEC.items()}; AR3R = {k: red(v, 90)[:, :2] for k, v in AR3.items()}
def interp(T, s, k):
    s = float(np.clip(s, k[0], k[-1])); i = min(int((s - k[0]) / (k[1] - k[0])), len(k) - 2); w = (s - k[i]) / (k[i + 1] - k[i]); return T[round(float(k[i]), 3)] * (1 - w) + T[round(float(k[i + 1]), 3)] * w
def an_av(s): d = interp(SECR, s, SG); return np.c_[d, A(s) - .03 * d[:, 1]]
def an_ar(s): d = interp(AR3R, s, SK); return np.c_[d, np.full(len(d), A(s))]
TRI = []
for i, s in enumerate(SB): d = SDB[i]; m = d[np.argsort(d[:, 1])]; m = m[np.r_[True, np.diff(m[:, 1]) > 1e-9]]; TRI.append(m)
def ar_bas(y0, y1, sar):
    out = []
    for m, s in zip(TRI, SB):
        if s > sar + .2: break
        y = y0 + (y1 - y0) * (s - 31.5) / 37.8; out.append((np.interp(y, m[:, 1], m[:, 0]), y, A(s)))
    return np.array(out)
SOUR = red(SOUTE, 140)
B.COM.clear()
B.COM.update({
 "event_bout": {"854": z854([(662,1105)])[0], "846": z846([(617,886)])[0], "934": z934([(328,885)])[0], "906": z906([(1367,968)])[0]},
 "event_pied": {"854": z854([(705,1097)])[0], "846": z846([(650,881)])[0], "934": z934([(362,885)])[0], "906": z906([(1425,958)])[0]},
 "boite_av_haut": {"854": z854([(583,985)])[0], "846": z846([(535,790)])[0], "934": z934([(224,783)])[0], "906": z906([(1197,768)])[0]},
 "bourrelet_haut": {"854": z854([(725,1050)])[0], "846": z846([(668,838)])[0], "934": z934([(382,840)])[0], "906": z906([(1455,893)])[0]},
 "pli_bas": {"854": z854([(728,1365)])[0], "846": z846([(678,1090)])[0], "934": z934([(387,1095)])[0], "906": z906([(1470,1310)])[0]},
 "fleche": {"854": z854([(1160,808)])[0], "846": z846([(1083,649)])[0], "934": z934([(896,675)])[0]},
 "bielle_haut": {"854": z854([(505,775)])[0], "846": z846([(403,617)])[0], "906": z906([(880,478)])[0]},
 "tige_pressostat": {"854": z854([(677,705)])[0], "846": z846([(615,566)])[0], "906": z906([(1353,425)])[0]},
 "vanne_bas": {"854": z854([(550,990)])[0], "846": z846([(455,790)])[0], "906": z906([(970,765)])[0]},
 "collier_centre": {"854": z854([(735,795)])[0], "846": z846([(668,640)])[0], "934": z934([(345,690)])[0], "906": z906([(1440,565)])[0]},
 "tube_blanc_collier": {"854": z854([(952,650)])[0], "846": z846([(855,528)])[0]},
 "clip_bleu_ar": {"854": z854([(1072,418)])[0], "846": z846([(972,343)])[0]},
 "vanne_haut": {"854": z854([(525,825)])[0], "846": z846([(427,655)])[0], "906": z906([(925,540)])[0]}})
NOM = list(B.COM); COM = B.COM
X0 = {"event_bout": (23, 0, -56), "event_pied": (22, 0, -56), "boite_av_haut": (21, 3, -52), "bourrelet_haut": (22, 1, -57), "pli_bas": (22, -6, -57), "fleche": (25.5, 2, -75), "bielle_haut": (18, 5, -45), "tige_pressostat": (17, 7, -52), "vanne_bas": (18, 1, -47), "collier_centre": (17, 4.5, -54), "tube_blanc_collier": (15, 8, -60), "clip_bleu_ar": (15, 12.5, -66), "vanne_haut": (18, 4, -46)}
XP = np.array([X0[n] for n in NOM], float); STP, SST = G.STP, G.SST; proj3 = G.proj3
def res(p, ims, libre_soute=False):
    st = p[:4]; R = {}; X = p[4 + NC * len(ims):].reshape(-1, 3); ar = an_ar(st[0]); av = an_av(st[1]); ba = ar_bas(st[2], st[3], st[0])
    for i, im in enumerate(ims):
        q = p[4 + NC * i:4 + NC * (i + 1)]
        if im in AR: R[im, "ar"] = ecart(AR[im], proj3(q, ar, im))
        if im in SOU: R[im, "soute"] = ecart(SOU[im], proj3(q, SOUR, im))
        if im in AVT: R[im, "av"] = ecart(AVT[im], proj3(q, av, im))
        R[im, "bas"] = ecart(BAS[im], proj3(q, ba, im))
        for j, n in enumerate(NOM):
            if im in COM[n]: R[im, "p:" + n] = proj3(q, X[j:j + 1], im) - COM[n][im]
    return R
def ajuste(ims, dep, w, n=60, sk=.06, sc=25, lie=.03, f0=1400, sf=.2, tmax=200, st=STP, sst=SST):
    def fun(p):
        R = res(p, ims); a = [v.ravel() * (w.get(k[1], 1.0) if not k[1].startswith("p:") else w.get("pts", 1.0)) for k, v in R.items()]; Q = p[4:4 + NC * len(ims)].reshape(-1, NC); m = Q[:, 6].mean()
        return np.r_[np.concatenate(a), (p[:4] - st) / sst * 2, (Q[:, 6] - m) / lie, (m - np.log(f0)) / sf, Q[:, 7] / sk, Q[:, 8:].ravel() / sc, ((p[4 + NC * len(ims):].reshape(-1, 3) - XP) / 8).ravel()]
    N = len(dep); R = res(dep, ims); M = len(fun(dep)); J = lil_matrix((M, N), dtype=int); r = 0
    for (im, n_), v in R.items():
        i = ims.index(im); k = v.size; J[r:r + k, 4 + NC * i:4 + NC * (i + 1)] = 1
        if n_.startswith("p:"): j = NOM.index(n_[2:]); J[r:r + k, 4 + NC * len(ims) + 3 * j:4 + NC * len(ims) + 3 * j + 3] = 1
        elif n_ != "soute": J[r:r + k, :4] = 1
        r += k
    J[r:, :] = 1; J[r:r + 4, 4:] = 0; J[r + 4:, :4] = 0
    xs = np.r_[.2, .2, .1, .1, np.tile([.02, .02, .02, 2, 2, 2, .05, .03, 10, 10], len(ims)), np.full(XP.size, 1.0)]
    return least_squares(fun, dep, loss="soft_l1", f_scale=1.5, max_nfev=n, x_scale=xs)
def montre(p, ims):
    print("structure sar %.2f sav %.2f y0 %.2f y1 %.2f" % tuple(p[:4]))
    for i, im in enumerate(ims): q = p[4 + NC * i:4 + NC * (i + 1)]; print("  camera", im, q[3:6], "f %.0f k1 %.3f dc %.0f %.0f" % (np.exp(q[6]), *q[7:]))
    X = p[4 + NC * len(ims):].reshape(-1, 3)
    for n, x in zip(NOM, X): print("   %-18s x %.2f y %.2f a %.2f (s %.2f)" % (n, x[0], x[1], x[2], -3.85 - x[2]))
G.NOM = NOM; G.COM = COM
if __name__ == "__main__":
    ims = sys.argv[1].split(","); wS = float(sys.argv[2]); out = sys.argv[3]; meil = None; G.XP = XP
    for f0 in [float(x) for x in sys.argv[4].split(",")]:
        k = f0 / 1450; cams = {"934": ((22 + 80 * k, 3, -62 - 50 * k), (22, 0, -66)), "846": ((22 + 62 * k, 2, -62 - 46 * k), (22, 2, -58)), "854": ((22 + 40 * k, 2, -62 - 36 * k), (22, 1, -58)), "906": ((18 + 42 * k, 9, -46 + 8 * k), (18, 3, -48))}
        t = time.time(); P = [STP.copy()] + [np.r_[regarde(np.array(cams[im][0], float), np.array(cams[im][1], float), f0), 0, 0, 0] for im in ims]; s = ajuste(ims, np.r_[np.concatenate(P), XP.ravel()], dict(soute=wS), 70, f0=1400); print("f0", f0, "cout %.1f" % s.cost, "nfev", s.nfev, "%.0f s" % (time.time() - t), flush=True)
        if meil is None or s.cost < meil.cost: meil = s; np.save(os.path.join(D, out + ".npy"), s.x)
    s = meil; montre(s.x, ims); G.bil(res(s.x, ims)); G.NC = NC; G.dessine3(s.x, ims, out + "_")

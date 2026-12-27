"""ajustement commun, avec les hauteurs du bas de porte mesurees sur les trois photos calibrees ; k1 et centre optique libres par image."""
import faisceau as B
from faisceau import *
from faisceau2 import dessine as _des
from PIL import Image, ImageDraw
NC = 10                                                               # rvec, centre, log f, k1, dcx, dcy
def proj3(q, X, im):
    Xc = Rot.from_rotvec(q[:3]).as_matrix() @ (np.asarray(X, float) - q[3:6]).T; f = np.exp(q[6]); x, y = Xc[0] / Xc[2], Xc[1] / Xc[2]; r = 1 + q[7] * (x * x + y * y); return np.stack([CX[im] + q[8] + f * x * r, CY + q[9] + f * y * r], 1)
CH = LI.courbes(1)["charniere"]
def residus3(p, ims):
    st = p[:4]; R = {}; X = p[4 + NC * len(ims):].reshape(-1, 3); ar = anneau_ar(st[0]); av = anneau_av(st[1]); ba = arete_bas(st[2], st[3], st[0])
    for i, im in enumerate(ims):
        q = p[4 + NC * i:4 + NC * (i + 1)]
        if im in AR: R[im, "ar"] = ecart(AR[im], proj3(q, ar, im))
        if im in SOU: R[im, "soute"] = ecart(SOU[im], proj3(q, SOUTE, im))
        if im in AVT: R[im, "av"] = ecart(AVT[im], proj3(q, av, im))
        R[im, "bas"] = ecart(BAS[im], proj3(q, ba, im))
        for j, n in enumerate(NOM):
            if im in COM[n]: R[im, "p:" + n] = proj3(q, X[j:j + 1], im) - COM[n][im]
    return R
X0 = {"event_bout": (23, 0, -56), "event_pied": (22, 0, -56), "boite_av_haut": (21, 3, -52), "bourrelet_haut": (22, 1, -57), "pli_bas": (22, -6, -57), "fleche": (25.5, 2, -75), "charn_av": (4, 16, -36), "bielle_haut": (18, 5, -45), "tige_pressostat": (17, 7, -52), "vanne_bas": (18, 1, -47), "coude_u": (19, 0, -37), "boite_oils_coin": (16, 9, -46)}
XP = np.array([X0[n] for n in NOM], float)
STP = np.array([69.8, 32.1, -5.65, -6.83]); SST = np.array([.25, .5, .15, .15])
def tout3(ims, depart, w=dict(soute=1.0), n=300, sk=.06, sc=25, lie=.03, w_pts=1.0):
    def fun(p):
        R = residus3(p, ims); a = [v.ravel() * (w.get(k[1], 1.0) if not k[1].startswith("p:") else w_pts) for k, v in R.items()]; Q = p[4:4 + NC * len(ims)].reshape(-1, NC); m = Q[:, 6].mean()
        pr = np.r_[(p[:4] - STP) / SST * 2, (Q[:, 6] - m) / lie, (m - np.log(1400)) / .2, Q[:, 7] / sk, Q[:, 8:].ravel() / sc, ((p[4 + NC * len(ims):].reshape(-1, 3) - XP) / 8).ravel()]; return np.r_[np.concatenate(a), pr]
    xs = np.r_[.2, .2, .1, .1, np.tile([.02, .02, .02, 2, 2, 2, .05, .03, 10, 10], len(ims)), np.full(XP.size, 1.0)]
    return least_squares(fun, depart, loss="soft_l1", f_scale=1.5, max_nfev=n, x_scale=xs)
def depart(ims, cams, f0):
    P = [STP.copy()]
    for im in ims: P.append(np.r_[regarde(np.array(cams[im][0], float), np.array(cams[im][1], float), f0), 0, 0, 0])
    return np.r_[np.concatenate(P), XP.ravel()]
def montre3(p, ims):
    print("structure sar %.2f sav %.2f y0 %.2f y1 %.2f" % tuple(p[:4]))
    for i, im in enumerate(ims): q = p[4 + NC * i:4 + NC * (i + 1)]; print("  camera", im, q[3:6], "f %.0f k1 %.3f dc %.0f %.0f" % (np.exp(q[6]), *q[7:]))
    X = p[4 + NC * len(ims):].reshape(-1, 3)
    for n, x in zip(NOM, X): print("   %-18s x %.2f y %.2f a %.2f (s %.2f)" % (n, x[0], x[1], x[2], -3.85 - x[2]))
def bil(R):
    par = {}
    for (im, n), v in R.items(): e = np.linalg.norm(v.reshape(-1, 2), axis=1); par.setdefault(n, []).append("%s %.1f/%.1f" % (im, np.sqrt((e ** 2).mean()), e.max()))
    for n, l in par.items(): print("   %-18s" % n, "  ".join(l))
def dessine3(p, ims, pre="v"):
    st = p[:4]; L = LI.courbes(1)
    for i, im in enumerate(ims):
        q = p[4 + NC * i:4 + NC * (i + 1)]; I = Image.open(os.path.join(D, "w%s.jpg" % im)).convert("RGB"); g = 2; I = I.resize((I.width * g, I.height * g), Image.LANCZOS); d = ImageDraw.Draw(I)
        for Q, c in ((anneau_ar(st[0]), "#40ff40"), (anneau_av(st[1]), "#40ff40"), (SOUTE, "#00e0ff"), (arete_bas(st[2], st[3], st[0]), "#ffe000"), (L["charniere"], "#ff40ff")):
            uv = proj3(q, Q, im) * g; ok = (Rot.from_rotvec(q[:3]).as_matrix() @ (Q - q[3:6]).T)[2] > 5
            for a, b, o in zip(uv[:-1], uv[1:], ok):
                if o: d.line([tuple(a), tuple(b)], fill=c, width=2)
        X = p[4 + NC * len(ims):].reshape(-1, 3)
        for n, x in zip(NOM, X):
            if im in COM[n]: u = proj3(q, x[None], im)[0] * g; v = COM[n][im] * g; d.ellipse([u[0] - 5, u[1] - 5, u[0] + 5, u[1] + 5], outline="#ff0000", width=2); d.line([tuple(v - 6), tuple(v + 6)], fill="#ffff00", width=2)
        I.crop((0, 0, min(I.width, int(1150 * g)), I.height)).save(os.path.join(D, "%s%s.jpg" % (pre, im)), quality=88)
if __name__ == "__main__":
    ims = ["934", "846", "854", "906"]; meil = None
    for f0 in (1200, 1450, 1700):
        k = f0 / 1450; cams = {"934": ((22 + 80 * k, 3, -62 - 50 * k), (22, 0, -66)), "846": ((22 + 62 * k, 2, -62 - 46 * k), (22, 2, -58)), "854": ((22 + 40 * k, 2, -62 - 36 * k), (22, 1, -58)), "906": ((18 + 42 * k, 9, -46 + 8 * k), (18, 3, -48))}
        s = tout3(ims, depart(ims, cams, f0), dict(soute=.5), 150); print("f0", f0, "cout %.1f" % s.cost, "nfev", s.nfev, flush=True)
        if meil is None or s.cost < meil.cost: meil = s
    s = meil; montre3(s.x, ims); bil(residus3(s.x, ims)); np.save(os.path.join(D, "faisceau3.npy"), s.x); dessine3(s.x, ims)

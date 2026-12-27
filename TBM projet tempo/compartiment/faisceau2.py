from faisceau import *
from PIL import Image, ImageDraw
def tout(ims, f0=1390, sf=.10, depart=None, lie=True, w_soute=1.0, n=400):
    """ajustement commun ; lie = meme focale pour 846, 854, 934."""
    d = np.load(os.path.join(D, "cams1.npz")); P = [ST0.copy()]
    for im in ims:
        if im in d: q = d[im][4:].copy(); C = q[3:6]; g = np.exp(q[6]); T = np.array([22., 0, -62]); q = regarde(T + (C - T) * f0 / g, T, f0)
        else: q = regarde(np.array([62., 8, -38.]), np.array([16., 2, -48.]), f0)
        P.append(q)
    X0 = {"event_bout": (23, 0, -56), "event_pied": (22, 0, -56), "boite_av_haut": (21, 3, -52), "bourrelet_haut": (22, 1, -57), "pli_bas": (22, -6, -57), "fleche": (25.5, 2, -75), "charn_av": (4, 16, -36), "bielle_haut": (18, 5, -45), "tige_pressostat": (17, 7, -52), "vanne_bas": (18, 1, -47), "coude_u": (19, 0, -37), "boite_oils_coin": (16, 9, -46)}
    X = np.array([X0[n] for n in NOM], float); p0 = np.r_[np.concatenate(P), X.ravel()]
    def fun(p):
        R = residus(p, ims, True, True); a = []
        for (im, n), v in R.items(): a.append(v.ravel() * (w_soute if n == "soute" else 1))
        F_ = np.array([p[4 + NC * i + 6] for i in range(len(ims))]); lies = [i for i, im in enumerate(ims) if im != "906"]; m = F_[lies].mean()
        pr = [(p[0] - 69.6) / .4, (p[1] - 31.8) / 1.0, (F_[lies].mean() - np.log(f0)) / sf] + ([(F_[i] - m) / .01 for i in lies] if lie else [(F_[i] - np.log(f0)) / sf for i in lies])
        if "906" in ims: pr.append((F_[ims.index("906")] - np.log(f0)) / .3)
        XX = p[4 + NC * len(ims):].reshape(-1, 3); pr += list(((XX - X) / 12).ravel())
        return np.r_[np.concatenate(a), pr]
    xs = np.r_[.3, .3, .3, .3, np.tile([.03, .03, .03, 3, 3, 3, .05], len(ims)), np.full(X.size, 1.0)]
    s = least_squares(fun, p0 if depart is None else depart, loss="soft_l1", f_scale=1.5, max_nfev=n, x_scale=xs); return s
def montre(p, ims):
    print("structure sar %.2f sav %.2f y0 %.2f y1 %.2f" % tuple(p[:4]))
    for i, im in enumerate(ims): q = p[4 + NC * i:4 + NC * (i + 1)]; print("  camera", im, q[3:6], "f %.0f" % np.exp(q[6]))
    X = p[4 + NC * len(ims):].reshape(-1, 3)
    for n, x in zip(NOM, X): print("   %-18s x %.2f y %.2f a %.2f (s %.2f)" % (n, x[0], x[1], x[2], -3.85 - x[2]))
def dessine(p, ims):
    st = p[:4]; L = LI.courbes(1)
    for i, im in enumerate(ims):
        q = p[4 + NC * i:4 + NC * (i + 1)]; I = Image.open(os.path.join(D, "w%s.jpg" % im)).convert("RGB"); g = 2; I = I.resize((I.width * g, I.height * g), Image.LANCZOS); d = ImageDraw.Draw(I)
        for Q, c in ((anneau_ar(st[0]), "#40ff40"), (anneau_av(st[1]), "#40ff40"), (SOUTE, "#00e0ff"), (arete_bas(st[2], st[3], st[0]), "#ffe000"), (L["charniere"], "#ff40ff"), (L["porte_bas"], "#ff8000")):
            uv = proj(q, Q, im) * g; ok = (Rot.from_rotvec(q[:3]).as_matrix() @ (Q - q[3:6]).T)[2] > 5
            for a, b, o in zip(uv[:-1], uv[1:], ok): 
                if o: d.line([tuple(a), tuple(b)], fill=c, width=2)
        X = p[4 + NC * len(ims):].reshape(-1, 3)
        for n, x in zip(NOM, X):
            if im in COM[n]: u = proj(q, x[None], im)[0] * g; v = COM[n][im] * g; d.ellipse([u[0] - 5, u[1] - 5, u[0] + 5, u[1] + 5], outline="#ff0000", width=2); d.line([tuple(v - 6), tuple(v + 6)], fill="#ffff00", width=2)
        I.save(os.path.join(D, "v%s.jpg" % im), quality=88)
if __name__ == "__main__":
    ims = ["934", "846", "854", "906"]
    for f0 in (1390,):
        s = tout(ims, f0, .12); print("f0", f0, "cout %.1f" % s.cost, "nfev", s.nfev); montre(s.x, ims); bilan(residus(s.x, ims, True, True)); np.save(os.path.join(D, "faisceau.npy"), s.x); dessine(s.x, ims)

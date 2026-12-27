"""Traits et vis du module vitrage, sans Blender : export en points H, puis calque sur les photos calees.
usage : python traits.py <src> <sortie.npz>            -> lignes
        python traits.py calque <a.npz> <photo> <x0,y0,w,h> <sortie.jpg> [taille] [gamma] [sans=1]"""
import sys, os, importlib, numpy as np
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
if sys.argv[1] != "calque":
    from unittest.mock import MagicMock
    for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
    src, sortie = sys.argv[1:3]; sys.path[:0] = [src]; sys.dont_write_bytecode = True
    import surface_fuselage as S, cotes_fuselage as F, tolerie as T
    import pieces_fus_vitrage as V
    K0 = V.K0; D = {}
    for n in ("pare_brise_g", "pare_brise_d", "vitre_droite", "vitre_pilote", "pilote"):
        k, C = F.contour(n); C = T.serre(C, .3, .3); D["c_" + n] = k.point(np.r_[C, C[:1]])
    for i, (c, l, f) in enumerate(V.joints_cadre()): D["j_%d" % i] = K0.point(T.serre(np.asarray(c, float), .25, .25, False))
    CC, _ = V.couture(); D["couture"] = K0.point(CC)
    # vis : memes calculs que pare_brise() et laterales()
    P = V.places_vis() if hasattr(V, "places_vis") else None
    if P is None:
        s = np.array(V.VIS_COUTURE); s = np.r_[-s[::-1], s]; R1 = T.decale(CC, 1.0, False); e = .5 if (R1[len(R1) // 2] - CC[len(CC) // 2])[1] < 0 else -.5; l = V.pouces(K0, CC); D["v_couture"] = K0.point(V.sur(T.decale(CC, e, False), l - l[-1] / 2, s))
        CA, _ = V.arc_haut(); l = V.pouces(K0, CA); s = 1.0 + 2.0 * np.arange(9); s = np.r_[-s[::-1], s]; D["v_haut"] = K0.point(V.sur(CA + [0, .62], l - l[-1] / 2, s))
        K, C, U, P_, Cb, Ch, xm = V._pb(); k, c = F.contour("pare_brise_g", .5); c = T.serre(c, .1, .1); q = k.point(c); g = np.nonzero((q[:, 0] > 18.6) & (q[:, 2] < -109.5))[0]; g = g[np.argsort(q[g, 1])]; H = np.stack([np.interp(V.VIS_ARRIERE, q[g, 1], q[g, i]) for i in range(3)], 1)
        g = np.nonzero((q[:, 1] > 27.5) & (q[:, 0] > Ch[0] + .3) & (q[:, 0] < 17.75))[0]; g = g[np.argsort(-q[g, 0])]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[g], axis=0), axis=1))]; s = V.reg(0, l[-1] - .45, 1.98); H = np.r_[H, np.stack([np.interp(s, l, q[g, i]) for i in range(3)], 1)]
        for c, n in ((1, "g"), (-1, "d")): D["v_cadre_" + n] = K0.point(K0.de_points(np.r_[np.array(V.VIS_COIN), H, np.array(V.VIS_PORTE if c > 0 else V.VIS_POINTE_D)] * [c, 1, 1]))
        k, c = F.contour("vitre_droite"); base = T.serre(c, .2, .2); LD = T.longueur(base); W_ = T._dehors(base); s = np.r_[2.72 + 1.90 * np.arange(11), 23.3, 25.2, 27.12, 28.1, 30.14, 32.2, 34.2]; s0 = V._origine_droite(k, base, LD); r1 = T.au_long(base, s0 + s) + .5 * np.stack([np.interp((s0 + s) % LD[-1], LD, np.r_[W_[:, i], W_[:1, i]]) for i in (0, 1)], 1)
        haut = np.stack([[-18.3, -18.15, -17.98, -17.88, -17.71, -17.58, -17.42, -17.26, -17.08], [-132.3, -134.3, -135.89, -136.98, -138.97, -140.98, -143.06, -144.89, -146.7]], 1); ar1 = np.stack([[-15.5, -13.47, -11.48, -9.6, -7.75, -5.95, -4.2, -2.5, -.82], [-144.93, -145.54, -145.47, -145.41, -145.37, -145.32, -145.27, -145.24, -145.22]], 1); ar2 = np.stack([-15.65 + 1.82 * np.arange(8), np.full(8, -146.7)], 1)
        D["v_droite"] = k.point(np.r_[r1, haut, ar1, ar2])
        k, c = F.contour("vitre_pilote"); D["v_pilote"] = k.point(T.le_long(T.serre(c, .3, .3), V.PAS, .45))
    else:
        for k, v in P.items(): D["v_" + k] = v
    np.savez(sortie, **D); print(sortie, {k: len(v) for k, v in D.items()})
else:
    os.chdir(W + "fuselage/pointage"); sys.path[:0] = [W + "fuselage/pointage"]
    from calque import proj
    from PIL import Image, ImageDraw
    npz, ph, cadre, sortie = sys.argv[2:6]; o = dict(a.split("=") for a in sys.argv[6:]); taille = int(o.get("taille", 1500)); gamma = float(o.get("gamma", 1.3)); x0, y0, w, h = map(int, cadre.split(","))
    im = Image.open("photos/%s.jpg" % ph).convert("RGB").crop((x0, y0, x0 + w, y0 + h)); k = taille / max(w, h); im = im.resize((int(w * k), int(h * k)), Image.LANCZOS)
    if gamma != 1: im = im.point([int(255 * (i / 255) ** (1 / gamma)) for i in range(256)] * 3)
    nu = im.copy(); d = ImageDraw.Draw(im); D = np.load(npz)
    COUL = dict(c=(255, 255, 0), j=(0, 255, 255), v=(255, 0, 255), couture=(80, 255, 80))
    for n in D.files:
        P = (proj(ph, D[n]) - [x0, y0]) * k; q = n.split("_")[0]; co = COUL.get(q, (255, 128, 0))
        dr = n.endswith("_d") or n.endswith("droite"); X = D[n]
        if q == "v":
            for p, x in zip(P, X):
                if (x[0] < -1) == (ph == "n961pg") or abs(x[0]) < 12: d.ellipse([p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5], outline=co)
        else:
            m = np.isfinite(P).all(1) & ((X[:, 0] < 0) == (ph == "n961pg") if "couture" not in n and "j_" not in n else (X[:, 0] < 12 if ph == "n961pg" else X[:, 0] > -12)); i = 0
            for a, b, ma, mb in zip(P[:-1], P[1:], m[:-1], m[1:]):
                if ma and mb: d.line([tuple(a), tuple(b)], fill=co, width=1)
    if o.get("deux", "1") == "1":
        z = Image.new("RGB", (im.width, im.height * 2 + 6)) if im.width > 1.4 * im.height else Image.new("RGB", (im.width * 2 + 6, im.height)); z.paste(nu, (0, 0)); z.paste(im, (0, im.height + 6) if im.width > 1.4 * im.height else (im.width + 6, 0)); im = z
    im.save(sortie, quality=92); print(sortie, im.size)

# -*- coding: utf-8 -*-
"""plafond_forme.py ($PY) : le plafond du poste en UN panneau tire de la peau commune (peau.py) : du joint de cabine (a -171) au pare-brise, coffret du panneau d'interrupteurs et montant central du pare-brise compris.
Bords : exactement les courbes plafond_g, plafond_d, joint_plafond, pare_brise_g et _d (jeu 1,5 mm, comme pieces6_porte.haut et pieces6_cabine). Au bord la piece est sur S (e = 0), donc affleurante aux voisins.
Au milieu, relief : la hauteur de l'ancienne face (K.y_coffret) pour que le panneau d'interrupteurs et les accessoires gardent leur place. Ecrit travail/plafond.npz (V, N, F, UV mm, T, points H) ; n'ecrit rien ailleurs."""
import sys, json, numpy as np
T = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/"; sys.path.insert(0, T + "src"); sys.dont_write_bytecode = True
import peau as K
PAS, MAILLE = float(sys.argv[1]) if len(sys.argv) > 1 else 30.0, (32.0, 34.0)
W = T + "src/poste/coque/travail/"; IN = 25.4; JEU = 1.5; A_BAS = -101.0
S5 = lambda t: (lambda t: t * t * t * (t * (6 * t - 15) + 10))(np.clip(t, 0, 1))
_xp = np.array([(a, K.point(q)[0, 0]) for q in K.C("plafond_g").q[::8] for a in [q[1]] if a > -176]); _xp = _xp[np.argsort(_xp[:, 0])]
_pb = K.C("pare_brise_g").q; _pb = _pb[(_pb[:, 1] < -121.9) & (_pb[:, 0] > 2.4) & (_pb[:, 0] < 19)]; _pb = _pb[np.argsort(_pb[:, 0])]
def a_vitre(s): return np.interp(np.abs(s), np.r_[0, _pb[:, 0]], np.r_[-122.15, _pb[:, 1]])      # bord arriere du pare-brise, prolonge derriere le montant central
def relief_vrai(q):
    q = np.atleast_2d(q); P = K.point(q); x, a = P[:, 0], q[:, 1]; w = S5((np.interp(a, _xp[:, 0], _xp[:, 1]) - .05 - np.abs(x)) / 2.45) * S5((a + 170.9) / 1.6)
    t = (a_vitre(q[:, 0]) - a) / 6.6; w = w * S5(t); e = np.zeros(len(q)); n = K.normale(q); k = w > 0
    if k.any():
        for _ in range(4): X = P[k] + n[k] * (e[k, None] / IN); e[k] += (K.y_coffret(X[:, 0], X[:, 2]) - X[:, 1]) / n[k, 1] * IN
    return w * np.clip(e, -4, 45)
_tab = None
def relief(q):
    """relief_vrai mis en table (pas 0,1 po, spline cubique) : mille fois plus vite, meme valeur a 0,02 mm pres (verifie au lancement)"""
    global _tab
    if _tab is None:
        from scipy.interpolate import RectBivariateSpline as R; s, a = np.arange(-17, 17.01, .1), np.arange(-172, -99.9, .1); S, A = np.meshgrid(s, a, indexing="ij"); Z = relief_vrai(np.stack([S.ravel(), A.ravel()], 1)).reshape(S.shape); b = (a > -134) & (a < -125); m = np.abs(s) < 10.5; c = np.polyfit(s[m] ** 2, a[b][Z[m][:, b].argmax(1)], 2); ac = np.polyval(c, np.minimum(s ** 2, 13.0 ** 2))      # crete de la levre, sous le panneau d'interrupteurs
        ec = np.array([np.interp(x, a, z) for x, z in zip(ac, Z)]); av = a_vitre(s) - .3; t = (A - ac[:, None]) / np.maximum(av - ac, 2.0)[:, None]; Z = np.where(t > 0, ec[:, None] * (1 - S5(t)), Z)      # devant la crete : une seule courbe douce jusqu'au bord du pare-brise (l'ancienne face y avait des cassures)
        from scipy.ndimage import gaussian_filter as gf; Z2 = gf(Z, 2.0); k = S5((A + 137) / 2) * (np.abs(S) < 15.3); Z = Z + (Z2 - Z) * k * (t > -.45) * S5((t + .45) / .3).clip(0, 1); print("crete a", ac[[170, 230, 270]].round(2), "hauteur mm", ec[[170, 230, 270]].round(1)); _tab = R(s, a, Z, kx=3, ky=3)
    q = np.atleast_2d(q); return _tab.ev(q[:, 0], q[:, 1])
def ouverture():
    """bord vu de l'ouverture du panneau d'interrupteurs dans l'ancienne piece : boucle libre de COQ_PLAFOND"""
    d = np.load(T + "src/poste/coque/neuf.npz"); k = next(k for k, o in enumerate(json.loads(str(d["info"]))) if o["nom"] == "COQ_PLAFOND"); c = d["%d_co" % k] / .0254; H = np.c_[c[:, 0], c[:, 2], -c[:, 1]]; vi, ls, lt = (d["%d_%s" % (k, s)] for s in ("vi", "ls", "lt")); key = np.unique(np.round(H * 200).astype(int), axis=0, return_inverse=True)[1].ravel(); E = {}
    P = np.zeros((key.max() + 1, 3)); P[key] = H
    for a, b in zip(ls, lt):
        v = key[vi[a:a + b]]
        for i in range(b): j = tuple(sorted((v[i], v[(i + 1) % b]))); E[j] = E.get(j, 0) + 1
    G = {}
    for (x, y), n in E.items():
        if n == 1 and max(abs(P[x, 0]), abs(P[y, 0])) < 11 and -135.2 < P[x, 2] < -130.5: G.setdefault(x, []).append(y); G.setdefault(y, []).append(x)
    s = min(G); L = [s]; p = None
    while True:
        n = [y for y in G[L[-1]] if y != p]; p = L[-1]
        if not n or n[0] == s: break
        L.append(n[0])
    return P[L]
O = ouverture()
def boucle(H, sig=0.0): q = K.vers_carte(H)[0]; c = K.boucle(q, sig); return c
def trous():
    R = [(k, K.trou_plafond(k)) for k in ("SUP_030_G", "SUP_030_D", "SUP_033", "SUP_035", "NOIR_1", "NOIR_2", "SUP_027", "SUP_026", "SUP_024", "SUP_025", "SUP_028", "SUP_029")]; return R
if __name__ == "__main__":
    print("ouverture", len(O), O.min(0).round(2), O.max(0).round(2), "e", K.vers_carte(O)[1].round(1)[::9])
    def colle(n): c = K.C(n); return c.decale(-np.sign(float(c.proche(np.array([[0., -145.]]))[1][0])) * (JEU / 2 - .05))      # l'ebrasement de la porte part de la courbe meme : bord a bord (0,05 mm), pas de filet au milieu du montant
    ext = K.contour(["plafond_g", "joint_plafond", "plafond_d", (colle("pare_brise_d"), (-10, -121)), K.ligne([(-6, A_BAS), (0, A_BAS), (6, A_BAS)]), (colle("pare_brise_g"), (10, -121))], (0, -145), JEU, 4.0); print("contour", round(ext.longueur_mm), "mm", ext.q.min(0).round(2), ext.q.max(0).round(2))
    q = np.stack(np.meshgrid(np.linspace(-15.5, 15.5, 9), np.arange(-170, -121, 3.)), -1).reshape(-1, 2); r = relief(q).reshape(-1, 9)
    for a, l in zip(np.arange(-170, -121, 3.), r): print(int(a), l.round(1))
    d = np.load(T + "src/poste/coque/neuf.npz"); I = json.loads(str(d["info"]))
    for n in ("SUP_032_01", "SUP_032_02", "COQ_CAPOT_MONTANT"):
        k = next(k for k, o in enumerate(I) if o["nom"] == n); c = d["%d_co" % k] / .0254; H = np.c_[c[:, 0], c[:, 2], -c[:, 1]]; q, e = K.vers_carte(H); m = (abs(q[:, 0]) < 15.5) & (q[:, 1] < a_vitre(q[:, 0])); print(n, "passage au-dessus de la face, mm :", (e - relief(q))[m].min().round(1) if m.any() else "hors panneau")
    qo, eo = K.vers_carte(O); print("ouverture : ancienne levre moins relief, mm", np.percentile(eo - relief(qo), [0, 25, 50, 75, 100]).round(2))
    b = boucle(O, .06); b = b.decale(0.0); L = [("OUVERTURE", b)] + trous()
    import time; r_ = np.random.default_rng(0).uniform([-14, -170], [14, -122], (4000, 2)); print('table du relief, ecart max mm', np.abs((relief(r_) - relief_vrai(r_))[r_[:, 1] < -134]).max().round(3)); t0 = time.time()
    import types, panneau_fin as PF
    def leger(c, ang, cor): f = c.stations; c.stations = types.MethodType(lambda self, pas_mm=12.0, *a, **k: f(pas_mm, ang, cor), c); return c      # bords caches sous les collerettes : pas besoin de 0,08 mm
    for n, c in L: leger(c, *((6.0, .12) if n == "OUVERTURE" else (13.0, .3)))
    PF.stations_ = lambda c, pas: c.stations(pas)
    m = PF.panneau_(ext, [c for _, c in L], bord_mm=1.5, garde_mm=.8, retombee_mm=10.0, pas_mm=30.0, pas_trous=[24] + [16] * (len(L) - 1), maille_mm=(38., 45.), relief=relief, tol_mm=.15, tol_deg=3.2, tours=6); print("duree %.0f s" % (time.time() - t0), "triangles", m.nb, "sommets", len(m.V), "densite UV mm/mm", np.round(K.densite(m), 3))
    f = m.F; X = m.V; g = np.cross(X[f[:, 1]] - X[f[:, 0]], X[f[:, 2]] - X[f[:, 0]]); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-20; c = (g * m.N[f[:, 0]]).sum(1); print("faces contre leur normale", (c < 0).sum(), "ecart face/normale centile 99", np.degrees(np.arccos(np.clip(np.percentile(c, 1), -1, 1))).round(1), "deg")
    np.savez(W + "plafond.npz", V=m.V, N=m.N, F=m.F, UV=m.UV, T=m.T.astype(str), O=O, ext=ext.q)
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1300, 1300), "white"); D = ImageDraw.Draw(im); U = m.UV - m.UV.min(0); z = 1280 / U.max(); print("etendue UV mm", U.max(0).round(0))
    for t in f: p = U[t[t >= 0]] * z + 8; v = int(np.clip(128 + 120 * m.N[t[0], 2], 0, 255)); D.polygon([tuple(x) for x in p], fill=(v, v, 200), outline=(90, 90, 90))
    im.save(T + "img/poste/travail/plaf_uv.png")

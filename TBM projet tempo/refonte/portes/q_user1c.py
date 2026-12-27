# -*- coding: utf-8 -*-
"""Tache blanche au coin avant de la pointe (capture user_1) : faces visibles a moins de 4 pixels de capture, niveaux 0 et 1, avec teinte, normale et part tournee vers le soleil."""
from cale_portes import *
from rendu import _couche
p = np.load(T + "pause_2412/retour_2512/cam1.npy")
def base(p): cy, cp, cr = p[3:6]; a = np.array([np.sin(cy) * np.cos(cp), np.sin(cp), np.cos(cy) * np.cos(cp)]); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); h = np.cross(r, a); return a, r * np.cos(cr) + h * np.sin(cr), h * np.cos(cr) - r * np.sin(cr)
r = (905, 240, 1125, 390); f = 5.; a, d, h = base(p); W2 = max(p[7] - r[0], r[2] - p[7]); H2 = max(p[8] - r[1], r[3] - p[8]); LL, HH = int(round(2 * W2 * f)), int(round(2 * H2 * f)); K = np.r_[p[:3], a, d, H2 / p[6]].astype(np.float32); ox, oy = (r[0] - p[7] + W2) * f, (r[1] - p[8] + H2) * f
U = np.asarray(Image.open(T + "pause_2412/retour_2512/user_1.png").convert("RGB")).astype(int); z = U[252:300, 938:972]; cl = np.argwhere(z.min(2) > 190); print("pixels clairs du jeu :", len(cl), "x", cl[:, 1].min() + 938, "a", cl[:, 1].max() + 938, " y", cl[:, 0].min() + 252, "a", cl[:, 0].max() + 252, " teinte moyenne", z[cl[:, 0], cl[:, 1]].mean(0).round())
I = []
for niv in (0, 1):
    S = [s for s in charge(["FUSELAGE", "COCKPIT"], niveau=niv) if not s["dec"] and not s["verre"]]; tri, pc, ou, X, ok, T0 = _couche(S, K, LL, HH, "u"); G = {}
    M = np.zeros(X.shape[:2], bool)
    for y, x in cl:
        x0, y0 = int((x + 938 - r[0]) * f + ox), int((y + 252 - r[1]) * f + oy); M[max(0, y0 - 20):y0 + 25, max(0, x0 - 20):x0 + 25] = True
    yy, xx = np.nonzero(M & (X[..., 0] >= 0)); t = X[yy, xx, 0].astype(int); print("== niveau", niv, "pixels regardes", M.sum())
    for q in np.unique(t):
        k = pc[q]; s = S[k]; i = ou[q]; V = s["V"][i].astype(float); n = np.cross(V[1] - V[0], V[2] - V[0]); n /= np.linalg.norm(n) + 1e-20; uv = s["UV"][i].mean(0)[None]; al = tex(s["albd"], s["livree"]); c = lis(al, uv)[0][:3] * 255 if al is not None else s["fac"][:3] * 255; co = tex(s["comp"], s["livree"]); o = lis(co, uv)[0] if co is not None else (1, 1, 0)
        G.setdefault((s["noeud"], s["mat"].replace("TBM960_", ""), int(round(c.mean() / 12) * 12)), []).append(((t == q).sum(), n, c, V.mean(0), o))
    for g, L_ in sorted(G.items(), key=lambda e: -sum(x[0] for x in e[1])):
        w = np.array([x[0] for x in L_], float); n = (np.array([x[1] for x in L_]) * w[:, None]).sum(0); n /= np.linalg.norm(n); print("  %-22s %-12s teinte %s  %5d px  n %s  centre %s  rug %.2f met %.2f" % (g[0][:22], g[1], (np.array([x[2] for x in L_]) * w[:, None]).sum(0).round(0) // w.sum(), w.sum(), n.round(2), ((np.array([x[3] for x in L_]) * w[:, None]).sum(0) / w.sum()).round(3), L_[0][4][1], L_[0][4][2]))
    im, Q = rend(S, K, LL, HH, None, soleil=(-.35, .62, .70), force=2.2); I.append(im.convert("RGB").crop((int(ox), int(oy), int(ox) + 1100, int(oy) + 750)))
W = Image.new("RGB", (3 * 600 + 16, 432), (20, 20, 20)); Dr = ImageDraw.Draw(W); I.append(Image.open(T + "pause_2412/retour_2512/user_1.png").convert("RGB").crop(r))
for k, (i, t) in enumerate(zip(I, ("nous, niveau 0, soleil du jeu", "nous, niveau 1, soleil du jeu", "capture du jeu"))): W.paste(i.resize((600, 409), Image.LANCZOS), (k * 608, 23)); Dr.text((k * 608 + 6, 5), t, fill=(255, 255, 255))
W.save(ICI + "z_user1_pointe2.png")

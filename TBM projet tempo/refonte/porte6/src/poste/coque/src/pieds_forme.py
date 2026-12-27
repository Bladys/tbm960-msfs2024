# -*- coding: utf-8 -*-
"""pieds_forme.py ($PY) : COQ_PIEDS_G et _D refaits. Un panneau sur la peau commune, de la courbe avant_g / avant_d des parois basses (joint de 4 mm) a la cloison (a -95,4), du dessous du plancher a la ceinture ; joint a fond noir ; collerette ronde autour de la poignee PAL_005 / PAL_010, qui couvre l'encoche des parois basses, fermee derriere. Ecrit travail/pieds.npz."""
import sys, os, types, numpy as np
sys.argv = sys.argv[:1]; sys.dont_write_bytecode = True; T = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/"; sys.path[:0] = [T + "src", T + "src/poste/coque/src"]
import peau as K, panneau_fin as PF
W = T + "src/poste/coque/travail/"; IN = 25.4; YC, AC, R = -.4, -111.92, 1.72; NS = 96; FOND = -36.2
def _st(c, pas):      # sous la collerette (cache) : grossier
    l = c.stations(pas, 6.0, .1); q = K.point(c.a(l)); cache = np.hypot(q[:, 1] - YC, q[:, 2] - AC) < 2.45; k = np.ones(len(l), bool); i = np.flatnonzero(cache); k[i] = False; k[i[::8]] = True; k[i[-1:]] = True; return l[k]
PF.stations_ = _st
def carte(y, a, c): return np.array([K.flanc(float(v), float(b), c)[0] for v, b in zip(np.broadcast_to(y, np.shape(a)) if np.ndim(a) else y, a if np.ndim(a) else np.full(len(y), a))])
def nappe(G, boucle=False, sens=None):
    """grille (n rangs, m points, 3) -> V, N, F ; sens(P, n) rend le signe voulu"""
    n, m = G.shape[:2]; V = G.reshape(-1, 3); i = np.arange(n * m).reshape(n, m); j = np.roll(i, -1, 1) if boucle else i[:, 1:]; a, b = (i, j) if boucle else (i[:, :-1], j); F = np.stack([a[:-1], b[:-1], b[1:], a[1:]], -1).reshape(-1, 4); X = V[F]; fn = np.cross(X[:, 2] - X[:, 0], X[:, 3] - X[:, 1]); d = sens(X.mean(1)); f = (fn * d).sum(1) < 0; F[f] = F[f][:, ::-1]; fn[f] *= -1; N = np.zeros_like(V); [np.add.at(N, F[:, k], fn) for k in range(4)]; return V, N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-15), F
def casquette():
    import json; d = np.load(T + "src/poste/coque/final_neuf.npz"); k = [o["nom"] for o in json.loads(str(d["info"]))].index("COQ_CASQUETTE"); p = d["%d_co" % k] / .0254; p = np.c_[p[:, 0], p[:, 2], -p[:, 1]]; v = d["%d_vi" % k]; return np.array([[p[v[a]], p[v[a + i]], p[v[a + i + 1]]] for a, b in zip(d["%d_ls" % k], d["%d_lt" % k]) for i in range(1, b - 1)])
CAS = casquette()
def dessus_casquette(P):
    """vrai si la casquette passe sous le point (rayon vers le bas)"""
    A, B, C = CAS[:, 0], CAS[:, 1], CAS[:, 2]; r = np.zeros(len(P), bool); den = (B[:, 2] - C[:, 2]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (A[:, 2] - C[:, 2]); den = np.where(np.abs(den) < 1e-9, np.nan, den)
    for i, p in enumerate(P): u = ((B[:, 2] - C[:, 2]) * (p[0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (p[2] - C[:, 2])) / den; w = ((C[:, 2] - A[:, 2]) * (p[0] - C[:, 0]) + (A[:, 0] - C[:, 0]) * (p[2] - C[:, 2])) / den; y = u * A[:, 1] + w * B[:, 1] + (1 - u - w) * C[:, 1]; r[i] = bool(((u >= 0) & (w >= 0) & (u + w <= 1) & (y < p[1])).any())
    return r
def fond_haut(c, nn):
    """fond noir cache sous la casquette : de la ceinture (+ 13 mm) a la casquette, sur la peau a 3 mm derriere, et retour jusqu'au haut de la cloison (y 14)"""
    aa = np.linspace(-111.9, -94.6, 27); G = []; ce_ = K.C("ceinture_g").q; ce_ = ce_[np.argsort(ce_[:, 1])]; p_ = np.polyfit(ce_[-60:, 1], ce_[-60:, 0], 1); bas_ = np.where(aa <= ce_[-1, 1], np.interp(aa, ce_[:, 1], ce_[:, 0]), np.polyval(p_, aa)) + .5
    for a, sb in zip(aa, bas_):
        s = np.arange(0, 33.41, .1); P = K.point(np.c_[s * c, np.full(len(s), a)], np.full(len(s), -3.0)); b = np.flatnonzero(dessus_casquette(P)); s0 = min(s[b[-1]] + .1, 33) if len(b) else 0.; t = np.linspace(s0, sb, 17); G.append(K.point(np.c_[t * c, np.full(17, a)], np.full(17, -3.0)))
    G = np.array(G); inn = lambda P: np.c_[-P[:, 0], np.full(len(P), 4.) - P[:, 1], 0 * P[:, 0]]; V, N, F = nappe(G, False, inn); h = G[-1]; k = h[:, 1] > 13.9; i = np.flatnonzero(k); h = h[: i[-1] + 2]; b = h.copy(); b[:, 1] = np.minimum(13.8, h[:, 1]); b[:, 2] = -95.42; v, n, f = nappe(np.stack([h, b]), False, lambda P: np.repeat([[0, 0, -1.]], len(P), 0)); print("haut : s de depart", [round(float(x), 1) for x in np.abs(G[::5, 0, 0])], "y", h[:, 1].round(1)); return np.r_[V, v], np.r_[N, n], np.r_[F, f + len(V)]
def piece(c):
    x = "_g" if c > 0 else "_d"; av = K.C("avant" + x); d0 = np.sign(float(av.proche(carte([-8.], -105., c))[1][0])); bord = av.decale(d0 * 2.5)      # contour recule de 0,75 : bord a 3,25 mm de la courbe, la paroi a 0,75 : joint de 4
    t = np.radians(np.linspace(-100, 100, 81)); arc = K.ligne(carte(YC + 2.16 * np.sin(t), AC + 2.16 * np.cos(t), c), .05)
    yb = np.linspace(-1, 1, 25); bas = K.ligne(carte(np.full(25, -16.1), np.linspace(-113.5, -93.5, 25), c), .2); fr = K.ligne(carte(np.linspace(-17.5, 9, 25), np.full(25, -95.25), c), .2)
    ce_ = K.C("ceinture" + x).q; ce_ = ce_[np.argsort(ce_[:, 1])]; ce_ = ce_[ce_[:, 1] > -118]; p = np.polyfit(ce_[-60:, 1], ce_[-60:, 0], 1); av_ = np.arange(ce_[-1, 1] + .5, -91, .5); haut = K.ligne(np.r_[ce_, np.c_[np.polyval(p, av_), av_]], .1)      # la ceinture, prolongee tout droit au-dela de sa fin
    g = lambda y, a: tuple(carte([y], a, c)[0])
    ext = K.contour([(bord, g(5, -111.6)), (arc, g(YC, AC + 2.1)), (bord, g(-9, -111.6)), (bas, g(-16.1, -103)), (fr, g(-6, -95.25)), (haut, g(5, -103))], tuple(carte([-8.], -103., c)[0]), 1.5, 3.0); m = PF.panneau_(ext, [], bord_mm=1.5, garde_mm=.8, retombee_mm=8.0, pas_mm=30.0, maille_mm=(38., 45.))
    out = {"panneau": (m.V, m.N, m.F, m.UV)}
    # collerette : profil (rayon po, hauteur mm) du pied exterieur au fond
    PR = [(2.66, -3.0), (2.66, .3), (2.645, .9), (2.60, 1.4), (2.52, 1.8), (2.42, 2.0), (1.96, 2.0), (1.86, 1.85), (1.78, 1.4), (1.735, .75), (R, 0.0), (R, -9.0), (R, -36.0)]; th = np.linspace(0, 2 * np.pi, NS, endpoint=False); q = [carte(YC + r * np.sin(th), AC + r * np.cos(th), c) for r, _ in PR]; GR = np.stack([K.point(a, np.full(NS, float(e))) for a, (_, e) in zip(q, PR)]); ce = K.point(carte([YC], AC, c))[0]; nn = K.normale(carte([YC], AC, c))[0]      # nn vers l'interieur ou l'exterieur : signe verifie dessous
    nn = nn * np.sign((K.point(carte([YC], AC, c), np.array([5.]))[0] - ce) @ nn); 
    def sens(P): r = P - ce; h = r @ nn; ra = r - h[:, None] * nn; l = np.linalg.norm(ra, axis=1); u = ra / l[:, None]; k = np.clip((l - 2.19) / .47, -1, 1)[:, None]; return u * k + nn * (1.02 - np.abs(k))
    V, Nn, F = nappe(GR, True, sens); L = np.r_[0, np.cumsum([np.hypot((PR[i + 1][0] - PR[i][0]) * IN, PR[i + 1][1] - PR[i][1]) for i in range(len(PR) - 1)])]
    out["collerette"] = (V, Nn, F, (th, L))
    fd = K.point(carte(YC + (R + .02) * np.sin(th), AC + (R + .02) * np.cos(th), c), np.full(NS, -35.6)); Vf = np.r_[fd, fd.mean(0)[None]]; Ff = np.c_[np.arange(NS), (np.arange(NS) + 1) % NS, np.full(NS, NS), np.full(NS, -1)]; X = Vf[Ff[:, :3]]; f = (np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]) @ nn) < 0; Ff[f, :3] = Ff[f, :3][:, ::-1]; out["fond"] = (Vf, np.repeat(nn[None], len(Vf), 0), Ff, None)
    ys = np.r_[np.linspace(-16.3, YC - 2.0, 22), np.nan, np.linspace(YC + 2.0, 7.6, 12)]; B = []
    for yy in (ys[:22], ys[23:]): B.append(nappe(np.stack([K.point(carte(yy, np.full(len(yy), a), c), np.full(len(yy), -3.0)) for a in (-111.90, -111.60)]), False, lambda P: np.repeat(nn[None], len(P), 0)))
    out["joint0"], out["joint1"] = [b + (None,) for b in B]
    out["haut"] = fond_haut(c, nn) + (None,); return out, ext
if __name__ == "__main__":
    S = {}
    for c, n in ((1, "G"), (-1, "D")):
        o, ext = piece(c); print(n, "contour mm", round(ext.longueur_mm), "q", ext.q.min(0).round(1), ext.q.max(0).round(1))
        for k, (V, N, F, UV) in o.items():
            X = V[F[:, :3]]; g = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); s = (g * N[F[:, 0]]).sum(1); print("  ", k, "sommets", len(V), "triangles", int((1 + (F[:, 3] >= 0)).sum()), "contre normale", int((s < 0).sum()), "H", V.min(0).round(2), V.max(0).round(2))
            S["%s_%s_V" % (n, k)], S["%s_%s_N" % (n, k)], S["%s_%s_F" % (n, k)] = V, N, F
            if k == "panneau": S[n + "_panneau_UV"] = UV
            if k == "collerette": S[n + "_th"], S[n + "_L"] = UV
    np.savez(W + "pieds.npz", **S)

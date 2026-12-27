# -*- coding: utf-8 -*-
"""Palonniers : pedales (bloc bas a stries, plaque haute de frein), axes, verin de frein, caisson central, poignees de reglage. mm, y haut, a vers le nez."""
import math
from atelier import *
import pieces as P, matieres as MA, repere as R, geo
from cotes import *
def PchipInterpolator(x, y):
    """cubique monotone (Fritsch et Carlson), numpy seul : Blender n'a pas scipy"""
    x, y = np.asarray(x, float), np.asarray(y, float); h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x)); w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]; ok = d[1:] * d[:-1] > 0; m[1:-1][ok] = ((w1 + w2)[ok] / (w1[ok] / d[:-1][ok] + w2[ok] / d[1:][ok])); m[0], m[-1] = d[0], d[-1]
    def f(q): q = np.asarray(q, float); i = np.clip(np.searchsorted(x, q) - 1, 0, len(h) - 1); t = (q - x[i]) / h[i]; return (1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * m[i] + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * m[i + 1]
    return f
OY = (PY - PIVOT[0]) * 25.4                                # du pivot du pendule a l'axe de bascule
# profils (y, a) autour de l'axe de bascule, mm. Le bloc bas finit par une levre ; la plaque haute descend derriere elle, comme sur la photo 09a : pas de jour, frein serre ou non
HAUT_P = [(12.5, .5), (17, -.7), (22.4, -.1), (27.5, 2.4), (34, 6.4), (48, 13), (66, 17), (86, 18.5), (102, 17), (110, 13), (113, 8), (118, 6.5), (138, 9.5), (142, 13)]; LARG_P = [97, 97, 98, 98, 98, 96, 95, 94, 92, 89, 87, 86, 86, 85]
DOS_HAUT = [(12.6, 4.2), (17, 4.9), (22.0, 6.2), (26.2, 8.4), (32.0, 12.2), (46.2, 18.7), (65, 22.9), (86, 24.5), (103, 22.8), (112.2, 18.6), (116.5, 14.8), (120, 13.4), (134.5, 15.2), (138.6, 17.6)]      # faces cote nez, point par point en face du profil : elles ne se replient pas sur elles-memes
BAS_P = [(-34, -9), (-30, -13), (-15, -11.5), (0, -9.4), (6, -8.6), (13, -7.4), (19.6, -6.0), (23, -4.4)]
DOS_BAS = [(-34.5, 3), (-28, 4.8), (-12, 8.6), (2, 11), (7.2, 6.3), (10.2, .4), (15.5, -1.75), (22.9, -1.5)]
CREUX = (-.4, -112.4); FOND = 21.7 + 24 / 25.4             # centre des creux ovales de la coque (y, a), x du fond, pouces (message de la coque, 21 h 50) ; relus dans sa maille a chaque construction
def creux():
    """fond des deux creux de la coque : {1: (point H pouces, normale vers les pieds), -1: ...}, lu dans coque_bas.blend ; repli sur les cotes annoncees"""
    rep = {k: (np.array([k * FOND, *CREUX]), np.array([-k, 0., 0.])) for k in (1, -1)}
    try:
        from mathutils.bvhtree import BVHTree
        f = os.path.join(D, "zones", "coque", "sortie", "coque_bas.blend"); av = set(bpy.data.objects); ac = set(bpy.data.collections)
        with bpy.data.libraries.load(f, link=False) as (src, dst): dst.collections = [c for c in src.collections if c == "BAS"]
        for c in dst.collections: bpy.context.scene.collection.children.link(c)
        bpy.context.view_layer.update(); neuf = [o for o in bpy.data.objects if o not in av]; T = []
        for o in neuf:
            if o.type != "MESH": continue
            v = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", v); W = np.array(o.matrix_world); v = R.blender_vers_h(v.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]); mn, mx = v.min(0), v.max(0)
            if mn[1] < CREUX[0] < mx[1] and mn[2] < CREUX[1] < mx[2]: o.data.calc_loop_triangles(); t = np.zeros(len(o.data.loop_triangles) * 3, np.int32); o.data.loop_triangles.foreach_get("vertices", t); T.append((o.name, BVHTree.FromPolygons(v.tolist(), t.reshape(-1, 3).tolist(), epsilon=0.)))
        for k in (1, -1):
            H = []
            for dy, da in ((0, 0), (.6, 0), (-.6, 0), (0, .5), (0, -.5)):
                q = [(h[3], n, h[0]) for n, b in T for h in [b.ray_cast((k * 14., CREUX[0] + dy, CREUX[1] + da), (k, 0, 0), 14.)] if h[0] is not None]
                if q: H.append(min(q, key=lambda x: x[0]))
            if len(H) == 5:
                X = np.array([h[2] for h in H]); c = X.mean(0); n = np.linalg.svd(X - c)[2][2]; n = n if n[0] * k < 0 else -n; rep[k] = (np.array([X[0][0], *CREUX]), n); print("creux %+d : fond x %.2f, ecarts %s mm, normale %s, piece %s" % (k, X[0][0], ((X - c) @ n * 25.4).round(2).tolist(), n.round(3).tolist(), H[0][1]))
            else: print("creux %+d : pas trouve dans la coque, cotes annoncees" % k)
        for o in neuf: bpy.data.objects.remove(o)
        for c in [c for c in bpy.data.collections if c not in ac]: bpy.data.collections.remove(c)
        bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True) if hasattr(bpy.data, "orphans_purge") else None
    except Exception as e: print("creux : cotes annoncees (%s)" % type(e).__name__)
    return rep
def cadre_poignee(p, n): n = unit(n); v = unit(np.array([0, 1., 0]) - n[1] * n); return R.cadre(np.asarray(p) + n * .5 / 25.4, np.cross(v, n), v, n)
def courbe(pr, lg, ech):
    """profil lisse parametre par la longueur ; rend f(s) -> (y, a), largeur, normale vers le nez, et la longueur"""
    q = np.array(pr, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; fy, fa = PchipInterpolator(s, q[:, 0]), PchipInterpolator(s, q[:, 1]); fl = PchipInterpolator(s, np.broadcast_to(np.asarray(lg, float), len(q)))
    def f(x):
        x = np.asarray(x, float); d = .6; p = np.c_[fy(np.clip(x, 0, s[-1])), fa(np.clip(x, 0, s[-1]))]; a, b = np.clip(x - d, 0, s[-1]), np.clip(x + d, 0, s[-1]); t = np.c_[fy(b) - fy(a), fa(b) - fa(a)]; t /= np.linalg.norm(t, axis=1)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; return p, n, fl(np.clip(x, 0, s[-1]))
    return f, s[-1]
def dos_de(pr, dos):
    """face cote nez : meme abscisse que le profil, points donnes"""
    q = np.array(pr, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; d = np.array(dos, float); y, a = PchipInterpolator(s, d[:, 0]), PchipInterpolator(s, d[:, 1]); return lambda x: np.c_[y(np.clip(x, 0, s[-1])), a(np.clip(x, 0, s[-1]))]
def panneau(C, nom, pr, lg, dos, M, creux, fin, r=1.4, nx=420, ns=440, zones=None):
    """panneau plie : forme basse (coque fermee, aretes chanfreinees) et haute (grille fine, aretes rondes, stries en creux)"""
    f, L = courbe(pr, lg, 1); g = dos_de(pr, dos); c = .9; sk = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(pr, float), axis=0), axis=1))][1:-1]; ss = np.r_[0, c, sk[(sk > 2) & (sk < L - 2)], L - c, L]; ss = np.sort(np.r_[ss, ((ss[1:] + ss[:-1]) / 2)[np.diff(ss) > 16]]); dep = np.r_[c, np.zeros(len(ss) - 2), c]; p, n, w = f(ss); gb = g(ss); G_ = []
    for i in range(len(ss)): W = w[i] / 2; sd = c if 0 < i < len(ss) - 1 else 1.6 * c; X = [(-W, sd), (-W + c, dep[i]), (W - c, dep[i]), (W, sd)]; G_.append([(-W, *gb[i])] + [(x, p[i, 0] + n[i, 0] * d, p[i, 1] + n[i, 1] * d) for x, d in X] + [(W, *gb[i])])
    G_ = np.array(G_); bas = C.oriente(P.nappe(G_, fin, True, 0, (True, True)), G_.mean((0, 1)))
    k = r * (1 - np.cos(np.linspace(0, np.pi / 2, 7))); ux = np.unique(np.r_[k, np.linspace(r, 100 - r, nx), 100 - k]) / 100; us = np.unique(np.r_[k, np.linspace(r, L - r, ns), L - k]); p, n, w = f(us); x = (ux[None] - .5) * w[:, None]; dx = w[:, None] / 2 - np.abs(x); ds = np.minimum(us, L - us)[:, None]; bord = lambda d: r - np.sqrt(np.maximum(0, r * r - np.maximum(0, r - d) ** 2)); D = np.maximum(bord(dx), bord(ds)) + creux(x, us[:, None], L, dx, ds); X = np.stack([np.broadcast_to(x, D.shape), p[:, None, 0] + n[:, None, 0] * D, p[:, None, 1] + n[:, None, 1] * D], -1)
    B = X.copy(); m = np.s_[[0, -1], :]; gb = g(us); q = X[:, [0, -1]].copy(); q[..., 1] = gb[:, None, 0]; q[..., 2] = gb[:, None, 1]; X = np.concatenate([q[:, :1], X, q[:, 1:]], 1); xx = np.concatenate([-w[:, None] / 2, x, w[:, None] / 2], 1); q = lambda i: np.stack([xx[i], np.full(xx.shape[1], gb[i, 0]), np.full(xx.shape[1], gb[i, 1])], -1)[None]; X = np.concatenate([q(0), X, q(-1)], 0); ctr = np.stack([0 * p[:, 0], gb[:, 0], gb[:, 1]], -1).mean(0) + np.array([0, n[:, 0].mean(), n[:, 1].mean()]) * 60; V, F = C.grille(X, False, ctr); f_ = fin
    if zones:                                              # finition de chaque face de la face avant : plaque, cotes, bords uses, traces de semelles
        m2 = lambda a: (a[:-1] + a[1:]) / 2; se = m2(np.r_[us[0], us, us[-1]])[:, None]; xe = (xx[:, :-1] + xx[:, 1:]) / 2; we = np.r_[w[:1], w, w[-1:]]; xe = np.concatenate([xe[:1], (xe[:-1] + xe[1:]) / 2, xe[-1:]]); we = m2(we)[:, None]; f_ = zones(xe, np.broadcast_to(se, xe.shape), L, we / 2 - np.abs(xe), np.broadcast_to(np.minimum(se, L - se), xe.shape)); f_ = (f_[0], f_[1].reshape(-1)); assert len(f_[1]) == len(F), (len(f_[1]), len(F))
    u2 = np.linspace(0, L, 90); p, n, w = f(u2); gb = g(u2); x = np.linspace(-.5, .5, 13)[None] * w[:, None]; G2 = np.stack([x, np.broadcast_to(gb[:, :1], x.shape), np.broadcast_to(gb[:, 1:], x.shape)], -1); V2, F2 = C.grille(G2, False, G2.mean((0, 1)) - np.array([0, n[:, 0].mean(), n[:, 1].mean()]) * 60); return bas, C.dense(nom, [(V, F, f_), (V2, F2, fin)], M)
sst = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def stries_h(x, s, L, dx, ds):
    """dix cannelures horizontales du bloc bas, pas de 5,4 mm, larges de 1,2 mm (traits fins sur la photo) ; bandeau lisse sous la levre, comme sur la photo"""
    u = (s - 5.0) / 5.4; f = np.abs((u + .5) % 1 - .5) * 5.4; z = sst((.80 - f) / .35) * 1.15; return z * ((u > -.4) & (u < 9.6)) * np.ones_like(x)
def stries_v(x, s, L, dx, ds):
    """bande haute a stries verticales, pas de 4,6 mm (dix-neuf cotes comptees sur la photo) ; le reste est en retrait de 0,5 mm"""
    h = L - 29.5; f = np.abs((x / 4.6) % 1 - .5) * 4.6; z = sst((.75 - f) / .35) * 1.1 * sst((s - h - 1.6) / .6) * sst((L - 1.6 - s) / .6); return z + .5 * (1 - sst((s - h + .5) / 1.0))
ZN = ["palonnier", "palonnier_strie", "palonnier_arete", "palonnier_frotte", "palonnier_frotte2"]
def tache(x, y, g):
    """bruit doux de 0 a 1, un motif par unite (numpy seul)"""
    T = np.random.default_rng(g).random((64, 64)); x, y = x + 500.5, y + 500.5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = sst(x - i), sst(y - j); t = lambda a, b: T[(i + a) % 64, (j + b) % 64]; return (t(0, 0) * (1 - u) + t(1, 0) * u) * (1 - v) + (t(0, 1) * (1 - u) + t(1, 1) * u) * v
def traces(z, x, s, x0, s0, lx, ls, g):
    """trace sombre de semelle, bords irreguliers, comme sur la photo 09a"""
    m = 1.25 * np.exp(-((x - x0) / lx) ** 2 - ((s - s0) / ls) ** 2) + .55 * (tache(x / 7, s / 4, g) - .5) + .35 * (tache(x / 2.2, s / 1.2, g + 1) - .5) + .16 * (np.random.default_rng(g + 2).random(x.shape) - .5); z[(m > .62) & (z == 0)] = 3; z[(m > .88) & (z == 3)] = 4
def zones_bas(x, s, L, dx, ds):
    """bloc bas : cotes, leur bord use par endroits, levre et bas polis"""
    u = (s - 5.0) / 5.4; f = np.abs((u + .5) % 1 - .5) * 5.4; z = np.zeros(x.shape, np.int32); st = (u > -.4) & (u < 9.6); z[st | (s > 5 + 9.6 * 5.4)] = 1; mil = np.exp(-(x / 40.) ** 2); k = .62 * tache(x / 9, np.floor(u + .5) * 3.7 + (u % 1 > .5), 11) + .38 * tache(x / 1.6, s / .9, 12); z[st & (f > .62) & (f < 1.08) & (k > .60 - .10 * mil)] = 2; z[(L - s < 1.5) & (.6 * tache(x / 11, s / 9, 13) + .4 * tache(x / 1.7, s / .8, 14) > .34)] = 2; z[(s < 1.3) & (.6 * tache(x / 8, s / 9, 15) + .4 * tache(x / 1.5, s / .8, 16) > .50)] = 2; return ZN, z
def zones_haut(x, s, L, dx, ds):
    """plaque haute : bande striee et ses bords uses, traces de semelles sous la bande et au-dessus de la levre du bloc bas"""
    h = L - 29.5; q = x / 4.6; f = np.abs(q % 1 - .5) * 4.6; z = np.zeros(x.shape, np.int32); st = s > h + .2; z[st] = 1; k = .62 * tache(np.floor(q) * 3.1 + (q % 1 > .5), s / 8, 21) + .38 * tache(x / .9, s / 1.6, 22); z[st & (s > h + 1.8) & (f > .58) & (f < 1.02) & (k > .57)] = 2; z[(s > h + .1) & (s < h + 1.3) & (.6 * tache(x / 9, s / 9, 23) + .4 * tache(x / 1.6, s / .8, 24) > .45)] = 2; z[(L - s < 1.3) & (.6 * tache(x / 9, s / 9, 25) + .4 * tache(x / 1.6, s / .8, 26) > .42)] = 2
    traces(z, x, s, 3., h - 6.5, 27., 7.5, 31); traces(z, x, s, 6., 21., 26., 5.0, 41); return ZN, z
def boutonniere(n, prof, a0, a1, r0, fin):
    """levre de caoutchouc autour de la fente en arc ou coulisse l'axe (demi-largeur 5,4 + d). angles du pendule en degres, rayon r0 ; repere (y, a) autour du pivot"""
    m = max(2, n // 8); k = n // 2 - m; G_ = []; a0, a1 = math.radians(a0), math.radians(a1); X = lambda r, a: np.array([-r * math.cos(a), r * math.sin(a)]); T = lambda a: np.array([math.sin(a), math.cos(a)])          # position, sens de l'arc
    for d, z in prof:
        e = 5.4 + d; q = []; c = X(r0, a0); e1, e2 = X(1, a0), -T(a0)
        q += [c + e * (math.sin(u) * e1 + math.cos(u) * e2) for u in (np.arange(m) + .5) / m * math.pi / 2]; q += [X(r0 + e, a) for a in np.linspace(a0, a1, k)]; c = X(r0, a1); e1, e2 = X(1, a1), T(a1)
        q += [c + e * (math.cos(u) * e1 + math.sin(u) * e2) for u in (np.arange(m) + .5) / m * math.pi / 2]; q += [c + e * (-math.sin(u) * e1 + math.cos(u) * e2) for u in (np.arange(m) + .5) / m * math.pi / 2]; q += [X(r0 - e, a) for a in np.linspace(a1, a0, k)]; c = X(r0, a0); e1, e2 = X(1, a0), -T(a0); q += [c + e * (-math.cos(u) * e1 + math.sin(u) * e2) for u in (np.arange(m) + .5) / m * math.pi / 2]; G_.append([(*v, z) for v in q])
    return P.nappe(np.array(G_), fin, True, 0, (False, True))
def verin():
    y0, a0 = 6., 37.; L = np.eye(4); L[:3, 0], L[:3, 1], L[:3, 2], L[:3, 3] = (1, 0, 0), (0, 0, -1), (0, 1, 0), (0, y0, a0)
    b = P.tour([(9.5, 0), (9.5, 44), (6, 46), (8.5, 50), (6, 55), (3.5, 56), (3.5, 84)], 10, "noir_verin", fins=["noir_verin"] * 2 + ["caoutchouc"] * 3 + ["metal_palonnier"], dessous=True).T(L); so = [(7.6 + 1.6 * math.cos(2 * math.pi * k / 8), 46 + 11 * k / 40) for k in range(41)]
    h = P.tour([(8.6, 0), (9.5, .9), (9.5, 43), (8.8, 44), (8.8, 45.5)] + so + [(4.2, 57.2), (3.5, 57.4), (3.5, 84)], 64, "noir_verin", fins=["noir_verin"] * 4 + ["caoutchouc"] * 43 + ["metal_palonnier"] * 1, dessous=True).T(L); t = geo.boite((-4.5, 4.5), (-6.5, 6.5), (-8.5, 8.5), "metal_palonnier").T(tr_(0, 92, 31.5)) + geo.boite((-4.5, 4.5), (-6, 6), (-8, 8), "metal_palonnier").T(tr_(0, 34, 22)); return b + t, h + t
def tr_(x=0., y=0., z=0.): M = np.eye(4); M[:3, 3] = x, y, z; return M
def caisson(C):
    """caisson de tole pliee : bas en retrait de 1,5 mm, capot arrondi, deux vis, fentes a levres"""
    hy = (COL_Y - PLANCHER) * 25.4; W = COL_L / 2; ra = 25.; ym = 62.0
    def profil(na, fin_):
        z = [(0., 1.5), (ym - .3, 1.5)] + ([(ym - .3, .5), (ym + .2, .05)] if fin_ else [(ym - .3, 0.)]) + [(hy - ra, 0.)] + [(hy - ra + ra * math.sin(t), ra - ra * math.cos(t)) for t in np.linspace(0, math.radians(70), na)[1:]]; y1, a1 = z[-1]; return z + [(y1 + (x - a1) * math.tan(math.radians(20)), x) for x in np.linspace(a1, 173.5, 4)[1:]]
    def coque(q, ch, nr, fin):
        """tole pliee fermee : dessus et avant (rangs du profil, coins arrondis), flancs en eventail vers l'arriere, dos ; le dernier rang est dans le plan du dos"""
        q = np.array(q); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; n[0] = (0, 1); an = np.linspace(0, np.pi / 2, nr + 1); G_ = []
        for (y, a), (ny, na) in zip(q, n): r = [(-W + ch * (1 - math.sin(u)), ch * (1 - math.cos(u))) for u in an[::-1]]; r = r + [(-x, d) for x, d in reversed(r)]; G_.append([(x, max(y + ny * d, 0), a + na * d) for x, d in r])
        y1, a1 = q[-1]; G_.append([(x, y1 + (175 - a1) * math.tan(math.radians(20)) - d / math.cos(math.radians(20)), 175.) for x, d in r]); G_ = np.array(G_); m = len(G_); p = P.nappe(G_, fin, False); p = C.oriente(p, (0, 60, 120)); yb = q[:, 0]; k = int((yb < hy - ra - 1).sum()); Y = [0.]
        for v in yb[1:k]: Y.append(max(float(v), Y[-1] + .5))
        Y = np.r_[Y, np.linspace(120, G_[-1, 0, 1], m - k)[:-1]]
        for j, sg in ((0, -1), (-1, 1)):
            c = G_[:-1, j]; s = P.nappe(np.array([[(x, y, a), (x, z, 175.)] for (x, y, a), z in zip(c, Y)]), fin, False); f = Piece().ajoute([tuple(c[-1]), (c[-1][0], Y[-1], 175.), tuple(G_[-1, j])], [(0, 1, 2)], [[(c[-1][2], c[-1][1]), (175., Y[-1]), (175., G_[-1, j, 1])]], fin); p = p + C.oriente(s, (0, 60, 120)) + C.oriente(f, (0, 60, 120))
        f = P.nappe(np.array([[(x, 0., 175.) for x, y, a in G_[-1]], G_[-1]]), fin, False); return p + C.oriente(f, (0, 60, 120))
    b = coque(profil(6, False), 1.6, 1, "capot_palonnier"); h = coque([(y, a) for y, a in profil(26, True)], 1.6, 6, "capot_palonnier"); fam = P.vis_fraisee(d=7.2, depasse=.35, fin="laiton_mat"); Lv = lambda x: C.loc((x, 71., 0.), (0, 0, -1)); vis = somme([fam.haut["FIXE"].T(Lv(x)) for x in (-38., 38.)])
    zp = (PIVOT[0] - PLANCHER) * 25.4; ap = (PIVOT[1] - COL_A) * 25.4; fb, fh = [], []
    for sg in (1, -1):
        L = np.eye(4); L[:3, 0], L[:3, 1], L[:3, 2], L[:3, 3] = (0, 1, 0), (0, 0, 1), (sg, 0, 0), (sg * W, zp, ap)
        for n, pr, out in ((24, [(2.4, -.2), (2.0, 1.2), (.4, 1.2), (0, .15)], fb), (120, [(2.4, -.2), (2.4, .5), (2.25, .95), (1.9, 1.2), (.7, 1.2), (.25, 1.0), (0, .6), (0, .15)], fh)): out.append(C.oriente(boutonniere(n, pr, -15.3, 17.9, math.hypot(OY, 4), "caoutchouc"), (OY, 0, -40)).T(L))
    return b, h + vis, somme(fb), somme(fh)
def rond_rect(l, h, r, n):
    """contour exact, premier point en haut : les barreaux du bouchon sont en travers"""
    t = np.pi / 2 + 2 * np.pi * (np.arange(n) + .5) / n; c, s = np.cos(t), np.sin(t); a, b = l / 2 - r, h / 2 - r; lo, hi = np.zeros(n), np.full(n, l + h)
    for _ in range(50): m = (lo + hi) / 2; q0, q1 = np.abs(m * c) - a, np.abs(m * s) - b; d = np.hypot(np.maximum(q0, 0), np.maximum(q1, 0)) + np.minimum(np.maximum(q0, q1), 0) - r; lo, hi = np.where(d > 0, lo, m), np.where(d > 0, m, hi)
    return np.c_[lo * c, lo * s]
PIV = 29.0                                                 # hauteur du boulon au-dessus du centre de la platine, mm
def poignee(C):
    """au fond du creux de la coque : platine noire, entretoise ; levier clair courbe et son boulon (repere du boulon)"""
    pl = lambda n, pr: C.oriente(P.nappe(np.array([np.c_[rond_rect(l, h, r, n), np.full(n, z)] for l, h, r, z in pr]), "palonnier", True, 0, (False, True)), (0, 0, -60)); T = tr_(0, PIV)
    b = pl(32, [(50, 92, 22, 0), (50, 92, 22, 1.9), (48.8, 90.8, 21.4, 2.5)]) + P.tour([(7.6, 2.3), (7.6, 3.9), (7.3, 4.2)], 18, "metal_palonnier").T(T); h = pl(200, [(50, 92, 22, 0), (50, 92, 22, 1.7), (49.85, 91.85, 21.9, 2.1), (49.45, 91.45, 21.7, 2.4), (48.8, 90.8, 21.4, 2.5)]) + P.tour([(7.6, 2.3), (7.6, 3.9), (7.5, 4.1), (7.3, 4.2)], 96, "metal_palonnier").T(T)
    def ct(k, m):
        t = np.linspace(0, 1, k); ce = np.c_[7.5 * np.sin(np.pi * t) ** 1.0, -62 * t]; w = 8.6 - 3.3 * np.sin(np.pi * t ** .8) ** 2 - 1.8 * t * t * (3 - 2 * t); d = np.gradient(ce, t, axis=0, edge_order=2); d /= np.linalg.norm(d, axis=1)[:, None]; n_ = np.c_[d[:, 1], -d[:, 0]]; g_, dr = ce + n_ * w[:, None], ce - n_ * w[:, None]; bt = lambda c, r, a0, a1: [(c[0] + r * math.cos(x), c[1] + r * math.sin(x)) for x in np.radians(np.linspace(a0, a1, m))]; a0, a1 = (math.degrees(math.atan2(q[1], q[0])) for q in (n_[0], n_[-1])); return C.ccw(bt(ce[0], w[0], a0, a0 - 180) + dr[1:-1].tolist() + bt(ce[-1], w[-1], a1 - 180, a1 - 360) + g_[1:-1][::-1].tolist())
    hx = P.six(9.); lame = lambda fine: geo.extrusion(ct(81, 49) if fine else ct(13, 11), 4.4, 7.4, fin="alu_poignee"); tb = P.tour([(7.4, 7.3), (7.4, 8.2), (5.2, 8.2), (5.2, 11.2), (4.5, 11.8)], 18, "metal_palonnier"); th = P.tour([(7.4, 7.3), (7.4, 8.05), (7.25, 8.2), (5.5, 8.2)], 96, "metal_palonnier", dessus=False) + P.tour([(5.5, 8.2), (5.5, 11.2), (4.9, 11.75), (4.3, 11.8)], 72, "metal_palonnier", a0=0, rayon=lambda t, i, r: hx(t) if i in (0, 1) else r)
    return b, h, lame, tb, th
def palonniers(C):
    M1, M2 = (R.cadre((PX + PDX, y, a), (1, 0, 0), (0, 1, 0), (0, 0, 1)) for y, a in (PIVOT, (PY, PA))); T = tr_(0, OY)
    # bloc bas et son axe (vers le caisson : x negatif pour la pedale gauche du pilote)
    bb, hb = panneau(C, "PAL_001__BLOC", BAS_P, 102., DOS_BAS, M1 @ T, stries_h, "palonnier", zones=zones_bas); xi = -51.; La = C.loc((xi, 0, 4), (-1, 0, 0), (0, 1, 0)); lg = PDX * 25.4 - 51 - COL_L / 2 - .6; ax = P.tour([(5, -6), (5, 2.0), (8.2, 2.0), (8.2, 4.6), (5, 4.6), (5, lg)], 14, "metal_palonnier", dessus=True).T(La); hx = P.six(13.); axh = P.tour([(5, -6), (5, 1.0), (9.0, 1.0), (9.0, 2.2), (6.5, 2.2)], 72, "metal_palonnier", dessus=False).T(La) + P.tour([(6.5, 2.2), (6.5, 5.6), (5.9, 6.2), (5.0, 6.2)], 72, "metal_palonnier", a0=0, rayon=lambda t, i, r: hx(t) if i in (0, 1) else r, dessus=False).T(La) + P.tour([(5, 6.2), (5, lg - .4), (4.6, lg)], 72, "metal_palonnier").T(La)
    o1 = objet((bb + ax).T(T), "PAL_001", M1, "BAS"); ponderees(o1); h1 = [hb, objet(axh.T(T), "PAL_001__AXE", M1, "HAUT")]
    bh, hh = panneau(C, "PAL_002__PLAQUE", HAUT_P, LARG_P, DOS_HAUT, M2, stries_v, "palonnier", zones=zones_haut); vb, vh = verin(); o2 = objet(bh + vb, "PAL_002", M2, "BAS"); ponderees(o2); P.attache(o2, "PAL_001"); h2 = [hh, objet(vh, "PAL_002__VERIN", M2, "HAUT")]
    for o in (o1, o2): o["densite"] = .62
    b, h, fb, fh = caisson(C); Mc = R.cadre((COL_X, PLANCHER, COL_A), (1, 0, 0), (0, 1, 0), (0, 0, 1)); oc = objet(b + fb, "PAL_001_FIXE", Mc, "BAS"); ponderees(oc); oc["densite"] = .5; hc = [objet(h, "PAL_001_FIXE__CAISSON", Mc, "HAUT"), objet(fh, "PAL_001_FIXE__FENTES", Mc, "HAUT")]
    # jumelles : pedale droite en miroir du caisson ; copilote : memes mailles, deplacees
    def place(o, nom, x, y, a, porte, mir): n = C.miroite(o, nom, porte) if mir else bpy.data.objects.new(nom, o.data); n.users_collection or coll("BAS").objects.link(n); n.matrix_world = Matrix(R.matrice_blender(R.cadre((x, y, a), (1, 0, 0), (0, 1, 0), (0, 0, 1))).tolist()); n["densite"] = o["densite"]; porte and P.attache(n, porte); return n
    def place_h(h, nom, x, y, a, mir): n = bpy.data.objects.new(nom, h.data); coll("HAUT").objects.link(n); W = np.array(R.matrice_blender(R.cadre((x, y, a), (1, 0, 0), (0, 1, 0), (0, 0, 1)))); D_ = np.diag([-1. if mir else 1., 1, 1, 1]); W0 = np.array(R.matrice_blender(R.cadre((PX + PDX, y, a), (1, 0, 0), (0, 1, 0), (0, 0, 1)))); L_ = np.linalg.inv(W0) @ np.array(h.matrix_world); n.matrix_world = Matrix((W @ D_ @ L_).tolist())
    C.JUMELLES = lambda: [(place(o1, a, x, *PIVOT, None, m), place(o2, b_, x, PY, PA, a, m), [place_h(h_, h_.name.replace("PAL_001", a), x, *PIVOT, m) for h_ in h1], [place_h(h_, h_.name.replace("PAL_002", b_), x, PY, PA, m) for h_ in h2]) for a, b_, x, m in (("PAL_003", "PAL_004", PX - PDX, True), ("PAL_006", "PAL_007", -PX + PDX, False), ("PAL_008", "PAL_009", -PX - PDX, True))]
    n = instance(oc, "PAL_006_FIXE", R.cadre((-COL_X, PLANCHER, COL_A), (1, 0, 0), (0, 1, 0), (0, 0, 1))); n["densite"] = .5
    for q in hc: instance(q, q.name.replace("PAL_001", "PAL_006"), R.cadre((-COL_X, PLANCHER, COL_A), (1, 0, 0), (0, 1, 0), (0, 0, 1)))
    # poignees de reglage, au fond des creux de la coque
    b, h, lame, tb, th = poignee(C); FD = creux(); ecrit_json(C.Vd + "travail/creux.json", {str(k): dict(point=(cadre_poignee(*FD[k]) @ np.array([0, PIV, 0, 1.]))[:3].round(5).tolist(), axe=unit(FD[k][1]).round(6).tolist()) for k in FD})
    for k, nom in ((1, "PAL_005"), (-1, "PAL_010")):
        Mp = cadre_poignee(*FD[k]); Mv = Mp @ tr_(0, PIV, 0)
        if k > 0:
            f1 = objet(b, nom + "_FIXE", Mp, "BAS"); ponderees(f1); f1["densite"] = .4; f1h = objet(h, nom + "_FIXE__PLATINE", Mp, "HAUT"); lb = objet(lame(0), nom, Mv, "BAS"); biseaute(lb, .45); lh = objet(lame(1), nom + "__LAME", Mv, "HAUT"); biseaute(lh, .8, 4); f2h = [lh, objet(th, nom + "__BOULON", Mv, "HAUT")]; x = objet(tb, "ajout", Mv, "BAS"); bpy.ops.object.select_all(action="DESELECT"); x.select_set(True); lb.select_set(True); bpy.context.view_layer.objects.active = lb; bpy.ops.object.join(); f2 = lb; ponderees(f2); f2["densite"] = .6
        else:
            a_, b_ = instance(f1, nom + "_FIXE", Mp), instance(f2, nom, Mv); a_["densite"], b_["densite"] = .4, .6; instance(f1h, nom + "_FIXE__PLATINE", Mp); [instance(q, q.name.replace("PAL_005", nom), Mv) for q in f2h]

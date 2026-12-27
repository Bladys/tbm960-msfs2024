# -*- coding: utf-8 -*-
"""apercu.py : monte la zone sans Blender (modules remplaces par des bouchons) et la dessine en quelques secondes, pour verifier les formes avant de prendre le tour de role.
python apercu.py [bas|haut] vue1 vue2 ..."""
import sys, types, math, time, os
import numpy as np
from scipy.spatial import Delaunay
sys.dont_write_bytecode = True
SOC = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"; SRC = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src"
for q in (SRC, SOC): sys.path.insert(0, q)


class Rien:                                              # accepte tout, ne fait rien
    def __getattr__(self, k): return Rien()
    def __call__(self, *a, **k): return Rien()
    def __iter__(self): return iter(())
    def __getitem__(self, k): return Rien()
    def __setitem__(self, k, v): pass


class Vector(tuple):
    def __new__(cls, x): return tuple.__new__(cls, [float(v) for v in x])


class Matrix:
    @staticmethod
    def Rotation(t, n, axe): c, s = math.cos(t), math.sin(t); M = np.eye(4); i, j = {"X": (1, 2), "Y": (2, 0), "Z": (0, 1)}[axe]; M[i, i] = M[j, j] = c; M[i, j] = -s; M[j, i] = s; return M
    @staticmethod
    def Translation(v): M = np.eye(4); M[:3, 3] = v; return M


def cdt(P, E, F, t, eps):
    """Delaunay contraint : Delaunay ordinaire, puis bascules d'aretes jusqu'a retrouver chaque bord."""
    P = [tuple(p)[:2] for p in P]; Q = np.array(P, float); vus, ren = {}, []
    for i, p in enumerate(P): ren.append(vus.setdefault((round(p[0], 6), round(p[1], 6)), i))
    u = sorted(set(ren)); inv = {k: i for i, k in enumerate(u)}; T = [tuple(u[i] for i in s) for s in Delaunay(Q[u]).simplices]; T = {i: t for i, t in enumerate(T)}; A_ = {}
    cr = lambda a, b, c: (Q[b][0] - Q[a][0]) * (Q[c][1] - Q[a][1]) - (Q[b][1] - Q[a][1]) * (Q[c][0] - Q[a][0]); k = lambda a, b: (a, b) if a < b else (b, a)
    for i, t in T.items():
        for j in range(3): A_.setdefault(k(t[j], t[(j + 1) % 3]), set()).add(i)
    def coupe(a, b, c, d): return len({a, b, c, d}) == 4 and cr(a, b, c) * cr(a, b, d) < 0 and cr(c, d, a) * cr(c, d, b) < 0
    for a, b in E:
        a, b = ren[a], ren[b]
        if a == b or k(a, b) in A_: continue
        K = np.array(list(A_)); X, Y = Q[K[:, 0]], Q[K[:, 1]]; f = lambda p, q, r: (q[..., 0] - p[..., 0]) * (r[..., 1] - p[..., 1]) - (q[..., 1] - p[..., 1]) * (r[..., 0] - p[..., 0]); g = (f(Q[a], Q[b], X) * f(Q[a], Q[b], Y) < 0) & (f(X, Y, Q[a]) * f(X, Y, Q[b]) < 0); file = [tuple(int(v) for v in q) for q in K[g]]; tour = 0
        while file and tour < 4000:
            tour += 1; e = file.pop(0)
            if e not in A_ or len(A_[e]) != 2: continue
            i, j = tuple(A_[e]); p = next(v for v in T[i] if v not in e); q = next(v for v in T[j] if v not in e); c, d = e
            if cr(p, q, c) * cr(p, q, d) >= -1e-12: file.append(e); continue
            for w in (i, j):
                for m in range(3): A_[k(T[w][m], T[w][(m + 1) % 3])].discard(w)
            del A_[e]; T[i], T[j] = (p, q, c), (p, q, d)
            for w in (i, j):
                for m in range(3): A_.setdefault(k(T[w][m], T[w][(m + 1) % 3]), set()).add(w)
            if coupe(a, b, p, q): file.append(k(p, q))
    return [Vector(p) for p in P], [], [tuple(int(i) for i in t) for t in T.values()], [], [], []


for n in ("bpy", "bmesh"): m = types.ModuleType(n); m.__getattr__ = lambda k: Rien(); m.data = m.ops = m.context = m.types = Rien(); sys.modules[n] = m
mu = types.ModuleType("mathutils"); mu.Matrix, mu.Vector = Matrix, Vector; mg = types.ModuleType("mathutils.geometry"); mg.delaunay_2d_cdt = cdt; mg.tessellate_polygon = lambda *a: []; mu.geometry = mg; mb = types.ModuleType("mathutils.bvhtree"); mb.BVHTree = Rien; sys.modules.update({"mathutils": mu, "mathutils.geometry": mg, "mathutils.bvhtree": mb})
import atelier as A, geo, repere as R
ATLAS = {}; UVG = {}; SCENE = []                                               # (nom, haut ou bas, sommets H en pouces, triangles, finition par triangle)


class Objet(dict):
    def __init__(self, nom): super().__init__(); self.name = nom; self.data = Rien(); self.hide_render = False


def objet(piece, nom, M=None, ou="BAS", **k):
    V = piece.v if M is None else (np.c_[piece.v, np.ones(len(piece.v))] @ np.asarray(M, float).T)[:, :3]; T, F, U = [], [], []
    for f, m, u in zip(piece.f, piece.m, piece.uv):
        for i in range(1, len(f) - 1): T.append((f[0], f[i], f[i + 1])); F.append(m); U.append((u[0], u[i], u[i + 1]))
    if any("GRAVURES" in m for m in F): UVG[nom] = np.array(U, float)
    SCENE.append((nom, ou, V, np.array(T, int).reshape(-1, 3), F)); return Objet(nom)


for n in ("ponderees", "quadrangles", "deplie", "soude", "biseaute", "applique"): setattr(A, n, lambda o, *a, **k: o)
A.objet = objet; A.decoupe = lambda b, o, *a: b; A.vide = lambda: None; A.coll = lambda n: types.SimpleNamespace(objects=[]); A.tris = lambda o: 0
import pieces as P


def pose(self, code, M, positions=None, noms=None, densite=1.0, cellule=None, haute=True):
    out = {}
    for part, p in list(self.bas.items()) + [("LUM_" + c, q) for c, q in self.lum.items()]:
        seul = len(self.bas) == 1 and part == "FIXE"; nom = (noms or {}).get(part) or (code if part == "MOBILE" or seul else code + "_" + part); mv = self.mouv.get(part); objet(p, nom, M, "BAS")
        if self.haut.get(part) is not None: objet(self.haut[part], nom + "__H", M, "HAUT")
        if part.startswith("LUM_"): P.VOYANTS.append(dict(noeud=nom, couleur=part[4:], cellule=(cellule or {}).get(part[4:], part[4:])))
        out[part] = Objet(nom)
        if mv: a = np.asarray(M, float)[:3, :3] @ np.array(mv[1], float); a /= np.linalg.norm(a); P.MOUVEMENTS.append(dict(noeud=nom, genre=mv[0], axe=a.tolist(), pivot=(np.asarray(M, float) @ np.r_[np.array(mv[2], float), 1])[:3].tolist(), positions=dict(positions or mv[3]), rappel=bool(mv[4])))
    return out


P.Famille.pose = pose; P.objet = objet; P.attache = lambda e, p: e


def tourne(n, m, x):
    """Le meme mouvement que dans Blender, sur les sommets de l'apercu (repere H, pouces)."""
    a = np.array(m["axe"], float); a /= np.linalg.norm(a); p = np.array(m["pivot"], float); t = np.radians(x); K_ = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); Q_ = np.eye(3) + np.sin(t) * K_ + (1 - np.cos(t)) * K_ @ K_
    for i, (nom, ou, V, T, F) in enumerate(SCENE):
        if nom in (n, n + "__H"): SCENE[i] = (nom, ou, (V - p) @ Q_.T + p, T, F)


def dessine(S, oeil, vise, champ=None, ortho=None, haut=(0, 1, 0), W=1500, H=850, f="a.png"):
    import matieres as MA
    from PIL import Image
    o, b = np.asarray(oeil, float), np.asarray(vise, float); z = o - b; z /= np.linalg.norm(z); x = np.cross(haut, z); x /= np.linalg.norm(x); y = np.cross(z, x); B = np.stack([x, y, z]); foc = W / 2 / math.tan(math.radians(champ or 40) / 2); Z = np.full(W * H, np.inf); ID = np.zeros(W * H, int); C = np.zeros((W * H, 3)); L = [np.array(l) / np.linalg.norm(l) for l in ((-.5, .75, .55), (.8, .25, .5), (0, .2, 1))]; pw = (.75, .28, .30)
    for no_, (nom, ou, V, T, F) in enumerate(S):
        if not len(T) or nom in UVG: continue
        Q = (V - o) @ B.T; d = -Q[:, 2]
        if ortho: k = W / (ortho / 25.4); P2 = np.stack([W / 2 + Q[:, 0] * k, H / 2 - Q[:, 1] * k], 1)
        else: ok = d > .05; P2 = np.stack([W / 2 + foc * Q[:, 0] / np.where(ok, d, 1), H / 2 - foc * Q[:, 1] / np.where(ok, d, 1)], 1); T_ = ok[T].all(1); T = T[T_]; F = [f_ for f_, q in zip(F, T_) if q]
        if not len(T): continue
        a, b_, c = P2[T[:, 0]], P2[T[:, 1]], P2[T[:, 2]]; mn, mx = np.minimum(np.minimum(a, b_), c), np.maximum(np.maximum(a, b_), c); vis = (mx[:, 0] > 0) & (mx[:, 1] > 0) & (mn[:, 0] < W) & (mn[:, 1] < H); N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; Nc = N @ B.T; u = {m: (np.array(MA.F[m][0]) if m in MA.F else np.array((60, 66, 78)) if m == "CKP_VERRE" else np.array((250, 0, 250))) / 255 for m in set(F)}; col = np.array([u[m] for m in F]); vue = (V[T[:, 0]] - o); face = (N * vue).sum(1) < 0 if not ortho else Nc[:, 2] > 0; sh = .30 + sum(w * np.clip(Nc @ l, 0, 1) for w, l in zip(pw, L)); col = np.where(face[:, None], col * 1.9 * sh[:, None], np.array((.9, .1, .9))); e = np.maximum(np.maximum(np.linalg.norm(b_ - a, axis=1), np.linalg.norm(c - b_, axis=1)), np.linalg.norm(a - c, axis=1)); n = np.clip(np.ceil(e * 1.35).astype(int) + 1, 2, 2200)
        for i in np.nonzero(vis)[0]:
            m = n[i]
            if m <= 3: s = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [.34, .33, .33]])
            else:
                x0, y0 = np.maximum(np.floor(mn[i]).astype(int), 0); x1, y1 = np.minimum(np.ceil(mx[i]).astype(int) + 1, (W, H))
                if x1 <= x0 or y1 <= y0: continue
                X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); D = (b_[i, 0] - a[i, 0]) * (c[i, 1] - a[i, 1]) - (b_[i, 1] - a[i, 1]) * (c[i, 0] - a[i, 0])
                if abs(D) < 1e-9: continue
                w1 = ((X - a[i, 0]) * (c[i, 1] - a[i, 1]) - (Y - a[i, 1]) * (c[i, 0] - a[i, 0])) / D; w2 = ((b_[i, 0] - a[i, 0]) * (Y - a[i, 1]) - (b_[i, 1] - a[i, 1]) * (X - a[i, 0])) / D; g = (w1 >= -1e-6) & (w2 >= -1e-6) & (w1 + w2 <= 1 + 1e-6)
                if not g.any(): continue
                w1, w2 = w1[g], w2[g]; ix = (Y[g] - .5).astype(int) * W + (X[g] - .5).astype(int); da, db, dc = d[T[i]]; dz = da * (1 - w1 - w2) + db * w1 + dc * w2 if ortho else 1 / ((1 - w1 - w2) / da + w1 / db + w2 / dc); r = dz < Z[ix]; Z[ix[r]] = dz[r]; C[ix[r]] = col[i]; ID[ix[r]] = no_ + 1 if face[i] else -no_ - 1; continue
            p = s @ np.stack([a[i], b_[i], c[i]]); q = p.astype(int); g = (q[:, 0] >= 0) & (q[:, 0] < W) & (q[:, 1] >= 0) & (q[:, 1] < H)
            if g.any(): ix = q[g, 1] * W + q[g, 0]; dz = (s @ d[T[i]])[g]; r = dz < Z[ix]; Z[ix[r]] = dz[r]; C[ix[r]] = col[i]; ID[ix[r]] = no_ + 1 if face[i] else -no_ - 1
    mal = ID < 0
    if mal.any():
        for k_ in np.unique(ID[mal]): w_ = np.nonzero(ID == k_)[0]; print('   dos visible : %s, %d pixels, vers x %d..%d y %d..%d' % (S[-k_ - 1][0], len(w_), (w_ % W).min(), (w_ % W).max(), (w_ // W).min(), (w_ // W).max()))
    if ATLAS.get("im") is not None:                      # gravures : pose par-dessus, avec leur transparence
        r_ = (W / (ortho / 25.4) / 25.4) if ortho else foc / np.linalg.norm(o - b) / 25.4; red = max(1, min(8, int(round(ATLAS["dens"] / max(r_, .5))))); A_ = ATLAS["im"].reduce(red) if red > 1 else ATLAS["im"]; A_ = np.asarray(A_).astype(float) / 255; hA, wA = A_.shape[:2]
        for nom, ou, V, T, F in S:
            if nom not in UVG: continue
            Q = (V - o) @ B.T; d = -Q[:, 2]; k = W / (ortho / 25.4) if ortho else foc / d; P2 = np.stack([W / 2 + Q[:, 0] * k, H / 2 - Q[:, 1] * k], 1)
            for i, t in enumerate(T):
                a, b_, c = P2[t]; x0, y0 = np.maximum(np.floor(np.minimum(np.minimum(a, b_), c)).astype(int), 0); x1, y1 = np.minimum(np.ceil(np.maximum(np.maximum(a, b_), c)).astype(int) + 1, (W, H)); D = (b_[0] - a[0]) * (c[1] - a[1]) - (b_[1] - a[1]) * (c[0] - a[0])
                if x1 <= x0 or y1 <= y0 or abs(D) < 1e-9: continue
                X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); w1 = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / D; w2 = ((b_[0] - a[0]) * (Y - a[1]) - (b_[1] - a[1]) * (X - a[0])) / D; g = (w1 >= 0) & (w2 >= 0) & (w1 + w2 <= 1)
                if not g.any(): continue
                w1, w2 = w1[g], w2[g]; ix = (Y[g] - .5).astype(int) * W + (X[g] - .5).astype(int); dz = d[t[0]] * (1 - w1 - w2) + d[t[1]] * w1 + d[t[2]] * w2; u = UVG[nom][i]; q = u[0] * (1 - w1 - w2)[:, None] + u[1] * w1[:, None] + u[2] * w2[:, None]; px = np.clip((q[:, 0] * wA - .5), 0, wA - 1.001); py = np.clip(((1 - q[:, 1]) * hA - .5), 0, hA - 1.001); i0, j0 = px.astype(int), py.astype(int); fx, fy = (px - i0)[:, None], (py - j0)[:, None]; e = A_[j0, i0] * (1 - fx) * (1 - fy) + A_[j0, i0 + 1] * fx * (1 - fy) + A_[j0 + 1, i0] * (1 - fx) * fy + A_[j0 + 1, i0 + 1] * fx * fy; al = e[:, 3:4] * (dz < Z[ix] + .004)[:, None]; C[ix] = C[ix] * (1 - al) + e[:, :3] * al
    im = (np.clip(C, 0, 1) * 255).astype(np.uint8).reshape(H, W, 3); im[~np.isfinite(Z).reshape(H, W)] = (205, 214, 224); Image.fromarray(im).save(f); return f


if __name__ == "__main__":
    t0 = time.time(); sys.argv = sys.argv + ["--"] if "--" not in sys.argv else sys.argv; import construit as K; K.objet = objet; K.tourne = tourne; import structure, familles, gtc; gtc.mot = lambda *a, **k: geo.Piece(); a = [x for x in sys.argv[1:] if x != "--"]; q = a[0] if a else "bas"; K.monte(); S = {}
    for n, ou, V, T, F in SCENE:
        if ou == "BAS": S[n] = len(T)
    print("montage %.1f s ; %d noeuds bas, %d triangles bas, %d hauts" % (time.time() - t0, len(S), sum(S.values()), sum(len(x[3]) for x in SCENE if x[1] == "HAUT"))); print(sorted(S.items(), key=lambda e: -e[1])[:30])
    if "textes" in a:
        import gravures as G, textes, json; from PIL import Image; a.remove("textes"); g = textes.lot(K.PLAN); d = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/travail/atlas"; os.makedirs(d, exist_ok=True); f = d + "/entree.json"; open(f, "w", encoding="utf-8").write(json.dumps(dict(zone="planche_cotes", gravures=g.L, cellules=g.C), ensure_ascii=False)); G.dessine(d, [f]); G.matiere = G.pose_voyants = lambda *a, **k: None; G.pose("planche_cotes", dict(gravures=g.L), d); ATLAS.update(im=Image.open(d + "/CKP_GRAVURES_ALBD.png").convert("RGBA"), dens=16.0); print("textes", round(time.time() - t0, 1))
    hauts = {x[0].split("__")[0] for x in SCENE if x[1] == "HAUT"}; C = [x for x in SCENE if "LUM" not in x[0] and ((x[1] == "BAS") if q == "bas" else (x[1] == "HAUT" or x[0] not in hauts))]; B, CO = K.BAS, K.COL; D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/travail/rendus/"
    def vise(pt, d, cap, site, champ, pl): p = np.asarray(pt, float); n, h = pl.n, pl.v; u = np.cross(h, n); c, s = math.radians(cap), math.radians(site); return dict(oeil=p + (n * math.cos(c) * math.cos(s) + u * math.sin(c) * math.cos(s) + h * math.sin(s)) * d / 25.4, vise=p, champ=champ, haut=h)
    V = dict(oeil=dict(oeil=R.OEIL, vise=R.OEIL + np.array([0, -.5, .866]) * 24, champ=74), tout=vise(B.p(0, 10), 1050, 0, 12, 66, B), face_g=dict(oeil=B.p(-330, 0, 600), vise=B.p(-330, 0), ortho=480, haut=B.v), face_c=dict(oeil=B.p(40, 0, 600), vise=B.p(40, 0), ortho=480, haut=B.v), face_d=dict(oeil=B.p(400, 0, 600), vise=B.p(400, 0), ortho=380, haut=B.v), col_g=dict(oeil=CO.p(-525, -10, 600), vise=CO.p(-525, -10), ortho=420, haut=CO.v), col_d=dict(oeil=CO.p(525, -10, 600), vise=CO.p(525, -10), ortho=420, haut=CO.v), degivrage=vise(B.p(-465, 0), 300, -18, 22, 44, B), train=vise(B.p(-240, 0), 300, 22, 20, 42, B), gtc=vise(B.p(0, 0), 330, 16, 20, 42, B), droite=vise(B.p(390, -5), 330, -20, 22, 44, B), dessous_g=dict(oeil=(13, 2.6, -125), vise=(13.2, 4.0, -114.2), champ=62), dessous_d=dict(oeil=(-13.5, 2.6, -125), vise=(-13.2, 4.0, -114.2), champ=62), coin_g=dict(oeil=(15, 14, -124), vise=(21, 8.5, -114), champ=50), flanc=dict(oeil=(34, 8, -124), vise=(21, 6, -114.5), champ=45), dos=dict(oeil=(8, 9, -95), vise=(4, 7, -114), champ=60))
    def cadre_(pl, u0, u1, v0, v1): w = u1 - u0; return dict(oeil=pl.p((u0 + u1) / 2, (v0 + v1) / 2, 600), vise=pl.p((u0 + u1) / 2, (v0 + v1) / 2), ortho=w, haut=pl.v, W=1500, H=int(1500 * (v1 - v0) / w))
    V.update(n_deg=cadre_(B, -560, -372, -70, 70), n_train=cadre_(B, -268, -150, -70, 65), n_ecs=cadre_(B, -194, -110, -70, 65), n_gtc=cadre_(B, -113, 77, -60, 60), n_droite=cadre_(B, 265, 565, -70, 65), n_colg=cadre_(CO, -567, -485, -115, 82), n_cold=cadre_(CO, 485, 567, -115, 82), n_frein=cadre_(B, -375, -262, -70, 65))
    V.update(ph_E=dict(oeil=(32.3, 8.1, -136.7), vise=(12.4, 2.75, -114.3), champ=9.5), ph_D=dict(oeil=(-.4, 20.7, -151.9), vise=(12.4, 2.9, -114.3), champ=8.5), ph_5d=dict(oeil=(-7.8, 16.5, -138.6), vise=(-13.2, 3.6, -114.6), champ=12), ph_A=dict(oeil=(-.9, 25.6, -153.0), vise=(-12.8, 2.7, -114.4), champ=5), ph_B=dict(oeil=(-3.3, 25.2, -153.2), vise=(5.6, 2.9, -114.3), champ=7), ph_Eg=dict(oeil=(32.3, 8.1, -136.7), vise=(5.6, 2.9, -114.3), champ=8), sous=dict(oeil=(20.0, -6.0, -132.0), vise=(9.5, 3.0, -114.4), champ=34), sous_d=dict(oeil=(-4.0, -4.0, -130.0), vise=(-11.5, 3.0, -114.4), champ=30))
    for v in a[1:]: t = time.time(); print(dessine(C, f=D + "ap_%s_%s.png" % (v, q), **V[v]), "%.1f s" % (time.time() - t), flush=True)

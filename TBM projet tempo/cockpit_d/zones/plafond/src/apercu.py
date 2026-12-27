# -*- coding: utf-8 -*-
"""apercu.py (repris de la zone planche_cotes) : monte la zone sans Blender (modules remplaces par des bouchons) et la dessine en quelques secondes, pour verifier les formes avant de prendre le tour de role.
python apercu.py [bas|haut] vue1 vue2 ..."""
import sys, types, math, time, os
import numpy as np
from scipy.spatial import Delaunay
sys.dont_write_bytecode = True
SOC = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"; SRC = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/src"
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
    def select_set(self, *a): pass
    def __init__(self, nom): super().__init__(); self.name = nom; self.data = Rien(); self.hide_render = False


REG = {}


def objet(piece, nom, M=None, ou="BAS", *a, **k):
    piece = piece if hasattr(piece, "v") else geo.Piece(); REG[nom] = (piece, ou, M)
    V = piece.v if M is None else (np.c_[piece.v, np.ones(len(piece.v))] @ np.asarray(M, float).T)[:, :3]; T, F, U = [], [], []
    for f, m, u in zip(piece.f, piece.m, piece.uv):
        for i in range(1, len(f) - 1): T.append((f[0], f[i], f[i + 1])); F.append(m); U.append((u[0], u[i], u[i + 1]))
    if any("GRAVURES" in m for m in F): UVG[nom] = np.array(U, float)
    SCENE.append((nom, ou, V, np.array(T, int).reshape(-1, 3), F)); return Objet(nom)


def instance(o, nom, M, ou=None):
    p, ou0, _ = REG[o.name]; return objet(p, nom, M, ou or ou0)


class Objs:
    def __getitem__(self, k): return Objet(k)
    def get(self, k, d=None): return Objet(k) if k in REG else d
    def __iter__(self): return iter(())
    def __contains__(self, k): return k in REG


for n in ("ponderees", "quadrangles", "deplie", "soude", "biseaute", "applique"): setattr(A, n, lambda o, *a, **k: o)
A.objet = objet; A.instance = instance; sys.modules['bpy'].data = types.SimpleNamespace(objects=Objs(), materials=Rien(), meshes=Rien()); A.decoupe = lambda b, o, *a: b; A.vide = lambda: None; A.coll = lambda n: types.SimpleNamespace(objects=[]); A.tris = lambda o: 0; A.soude = lambda o, *a, **k: o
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
                
                if not ortho and d[t].min() < .05: continue
                a, b_, c = P2[t]; x0, y0 = np.maximum(np.floor(np.minimum(np.minimum(a, b_), c)).astype(int), 0); x1, y1 = np.minimum(np.ceil(np.maximum(np.maximum(a, b_), c)).astype(int) + 1, (W, H)); D = (b_[0] - a[0]) * (c[1] - a[1]) - (b_[1] - a[1]) * (c[0] - a[0])
                if x1 <= x0 or y1 <= y0 or abs(D) < 1e-9: continue
                X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); w1 = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / D; w2 = ((b_[0] - a[0]) * (Y - a[1]) - (b_[1] - a[1]) * (X - a[0])) / D; g = (w1 >= 0) & (w2 >= 0) & (w1 + w2 <= 1)
                if not g.any(): continue
                w1, w2 = w1[g], w2[g]; ix = (Y[g] - .5).astype(int) * W + (X[g] - .5).astype(int); c0, c1, c2 = ((1 - w1 - w2), w1, w2) if ortho else ((1 - w1 - w2) / d[t[0]], w1 / d[t[1]], w2 / d[t[2]]); sc = c0 + c1 + c2; dz = d[t[0]] * c0 + d[t[1]] * c1 + d[t[2]] * c2 if ortho else 1 / sc; u = UVG[nom][i]; q = (u[0] * c0[:, None] + u[1] * c1[:, None] + u[2] * c2[:, None]) / sc[:, None]; px = np.clip((q[:, 0] * wA - .5), 0, wA - 1.001); py = np.clip(((1 - q[:, 1]) * hA - .5), 0, hA - 1.001); i0, j0 = px.astype(int), py.astype(int); fx, fy = (px - i0)[:, None], (py - j0)[:, None]; e = A_[j0, i0] * (1 - fx) * (1 - fy) + A_[j0, i0 + 1] * fx * (1 - fy) + A_[j0 + 1, i0] * (1 - fx) * fy + A_[j0 + 1, i0 + 1] * fx * fy; al = e[:, 3:4] * (dz < Z[ix] + .004)[:, None]; C[ix] = C[ix] * (1 - al) + e[:, :3] * al
    im = (np.clip(C, 0, 1) * 255).astype(np.uint8).reshape(H, W, 3); im[~np.isfinite(Z).reshape(H, W)] = (205, 214, 224); Image.fromarray(im).save(f); return f


if __name__ == "__main__":
    t0 = time.time(); a = sys.argv[1:]; q = a[0] if a else "haut"; import forme, superieur, plafonnier, disj, voute as V
    for m in (forme, superieur, plafonnier, disj): m.objet = objet; m.instance = instance
    plafonnier.finitions(); superieur.tout(); plafonnier.tout(); disj.tout(); S = {}
    for n, ou, V_, T, F in SCENE:
        if ou == "BAS": S[n] = len(T)
    print("montage %.1f s ; %d noeuds bas, %d triangles bas, %d hauts" % (time.time() - t0, len(S), sum(S.values()), sum(len(x[3]) for x in SCENE if x[1] == "HAUT"))); print(sorted(S.items(), key=lambda e: -e[1])[:22])
    if "textes" in a:
        import gravures as G, json; from PIL import Image; a.remove("textes"); g = G.Lot("plafond"); superieur.gravures(g); plafonnier.gravures(g); disj.gravures(g); d = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/atlas"; os.makedirs(d, exist_ok=True); f = d + "/entree.json"; open(f, "w", encoding="utf-8").write(json.dumps(dict(zone="plafond", gravures=g.L, cellules=g.C), ensure_ascii=False)); G.dessine(d, [f]); G.matiere = G.pose_voyants = lambda *a_, **k_: None; G.pose("plafond", dict(gravures=g.L), d); ATLAS.update(im=Image.open(d + "/CKP_GRAVURES_ALBD.png").convert("RGBA"), dens=16.0); print(len(g.L), "gravures ; triangles", sum(len(x[3]) for x in SCENE if x[0] in UVG), "%.1f s" % (time.time() - t0))
    H = {x[0].split("__")[0] for x in SCENE if x[1] == "HAUT"}; L = [x for x in SCENE if "_LUM" not in x[0] and ((x[1] == "HAUT") if x[0].split("__")[0] in H and q == "haut" else x[1] == "BAS")]
    B = R.PLANS["superieur"]; PLQ, BDE = R.PLANS["disj_plaque"], disj.BN; ce = V.cadre_plafond; OUT = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/ap_"

    def vise(pl, u, v, d, cap, site, champ): p = pl.p(u, v); n = pl.axes(u, v)[2]; h = pl.v; w = np.cross(h, n); c, s_ = math.radians(cap), math.radians(site); return p + (n * math.cos(c) * math.cos(s_) + w * math.sin(c) * math.cos(s_) + h * math.sin(s_)) * d / 25.4, p, champ, None, h

    def dessous(x, y, d, cap, site, champ): o, X, Y, Z_ = ce(x, y); c, s_ = math.radians(cap), math.radians(site); return o + (Z_ * math.cos(c) * math.cos(s_) + X * math.sin(c) * math.cos(s_) + Y * math.sin(s_)) * d / 25.4, o, champ, None, Y
    VU = dict(panneau=vise(B, 0, 28, 640, -8, 14, 52), elec=vise(B, -5, 30, 260, -18, 24, 40), barre=vise(B, 0, 30, 200, -50, 10, 45), moteur=vise(B, 105, 30, 240, -20, 22, 40), garde=vise(B, 71, 30, 120, -40, 15, 40), elt=vise(B, 235, 30, 170, -22, 20, 42), oxygene=dessous(-2.5, -137, 260, -30, 24, 36), bouche=dessous(-6.9, -138.7, 260, -20, 26, 30), molette=dessous(-.3, -148.3, 200, -28, 10, 34), projecteur=dessous(7.85, -153, 300, -20, -26, 32), plafond=dessous(0, -146, 620, 0, 4, 62), ouvertures=dessous(0, -138.5, 330, 6, 16, 44),
              disj=vise(PLQ, 0, 12, 560, -8, 8, 30), disj_haut=vise(BDE, -20, -10, 260, -24, 14, 34), tie=vise(BDE, -82, 8, 130, -28, 22, 40), disj_pres=vise(PLQ, 30, 40, 200, -24, 16, 36), reglette=vise(R.PLANS["bas"], 509, -72, 200, 10, -25, 34))
    for n in a[1:]:
        o_, p_, ch, ort, h_ = VU[n] if n in VU else vise({"S": B, "P": PLQ, "B": BDE, "I": R.PLANS["bas"]}[n[0]], *[float(x) for x in n[1:].split(",")]); n = n if n in VU else "z%d" % a.index(n); t = time.time(); dessine(L, o_, p_, ch, ort, h_, f=OUT + n + "_" + q + ".png", W=1200, H=680); print("vue", n, "%.0f s" % (time.time() - t))

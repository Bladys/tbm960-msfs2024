# -*- coding: utf-8 -*-
"""Rangement des ilots UV du moteur, de son entourage et du capot dans les atlas 4096 / 2048.
Les pieces arrivent avec des UV en pouces ; les ilots identiques d'une meme piece (vis, colliers) sont empiles."""
import math, time
import bpy, bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from geo import IN, deplie, matiere
from formes import repere, norme, A_S

CELLULE = 400.0                                      # pouces par case de travail, avant rangement
DENSITE = {"echappement_int": .55, "interieur_noir": .6}      # finitions peu visibles : moins de pixels


def coins(me):
    """Tableaux du maillage : sommet et UV de chaque coin, premier coin et nombre de coins par face, face de chaque coin."""
    nl, nf = len(me.loops), len(me.polygons); vi = np.zeros(nl, np.int32); me.loops.foreach_get("vertex_index", vi)
    uv = np.zeros(nl * 2, np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2).astype(np.float64)
    st = np.zeros(nf, np.int32); tt = np.zeros(nf, np.int32); mi = np.zeros(nf, np.int32); me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("loop_total", tt); me.polygons.foreach_get("material_index", mi)
    a3 = np.zeros(nf); me.polygons.foreach_get("area", a3); fl = np.repeat(np.arange(nf), tt)
    suiv = np.arange(nl) + 1; suiv[st + tt - 1] = st; cr = uv[:, 0] * uv[suiv, 1] - uv[suiv, 0] * uv[:, 1]
    # aire UV par la formule des lacets, recentree pour rester precise loin de l'origine
    c0 = uv[st][fl]; u = uv - c0; cr = u[:, 0] * u[suiv, 1] - u[suiv, 0] * u[:, 1]; au = np.abs(np.bincount(fl, cr, nf)) / 2
    return dict(vi=vi, uv=uv, st=st, tt=tt, mi=mi, a3=a3 / IN**2, au=au, fl=fl, nl=nl, nf=nf)


def ilots(C):
    """Numero d'ilot UV de chaque face."""
    q = np.round(C["uv"] * 250).astype(np.int64); vi, st, fl = C["vi"], C["st"], C["fl"]; o = np.lexsort((q[:, 1], q[:, 0], vi)); K = np.c_[vi, q][o]
    node = np.empty(C["nl"], np.int64); node[o] = np.r_[0, np.cumsum(np.any(np.diff(K, axis=0) != 0, axis=1))]; lab = np.arange(node.max() + 1)
    while True:
        m = np.minimum.reduceat(lab[node], st); n = lab.copy(); np.minimum.at(n, node, m[fl]); n = n[n]
        if (n == lab).all():
            break
        lab = n
    return np.unique(lab[node[st]], return_inverse=True)[1]


def ecrit_uv(me, uv):
    me.uv_layers["UVMap"].data.foreach_set("uv", np.asarray(uv, np.float32).ravel()); me.update()


def epaissit(uv, lc, nc, NB, ech, mini):
    """Etire en travers les ilots plus minces que mini pouces une fois a l'echelle ech (chants de tole, biseaux, triangles effiles) : plus etroits que deux ou trois pixels, ils prendraient la couleur de leurs voisins."""
    c = np.stack([np.bincount(lc, uv[:, i], nc) / NB for i in (0, 1)], 1); q = uv - c[lc]; xx, yy, xy = (np.bincount(lc, v, nc) for v in (q[:, 0] ** 2, q[:, 1] ** 2, q[:, 0] * q[:, 1])); t = .5 * np.arctan2(2 * xy, xx - yy); n = np.stack([-np.sin(t), np.cos(t)], 1)[lc]; w = (q * n).sum(1)
    lo, hi = np.full(nc, 1e18), np.full(nc, -1e18); np.minimum.at(lo, lc, w); np.maximum.at(hi, lc, w); l = (hi - lo) * ech; f = np.where((l < mini) & (l > 3e-4), mini / np.maximum(l, 3e-4), 1.0); return uv + ((f[lc] - 1) * w)[:, None] * n, int((f > 1).sum())


def _masques(T, G, m):
    """ilot (triangles en cases de la grille) -> par rotation : largeur, hauteur, rangs nus et rangs elargis de m cases, en entiers de Python dont chaque bit est une case."""
    R = []
    for r in range(4):
        U = T if r == 0 else np.stack([-T[..., 1], T[..., 0]], -1) if r == 1 else -T if r == 2 else np.stack([T[..., 1], -T[..., 0]], -1); U = U - U.reshape(-1, 2).min(0) + .02; w, h = (int(math.ceil(v)) for v in U.reshape(-1, 2).max(0))
        if w + 2 * m > G or h + 2 * m > G: continue
        L = [0] * h; y0 = np.floor(U[..., 1].min(1)).astype(int); y1 = np.ceil(U[..., 1].max(1)).astype(int); A, B = U, np.roll(U, -1, 1)
        for y in range(h):                                                      # part de chaque triangle dans la bande [y, y + 1]
            i = np.nonzero((y0 <= y) & (y1 > y))[0]
            if not len(i): continue
            a, b = A[i], B[i]; d = b[..., 1] - a[..., 1]; q = np.where(np.abs(d) < 1e-9, 1e-9, d); lo, hi = np.full(len(i), 1e9), np.full(len(i), -1e9)
            for z in (y, y + 1):
                t = (z - a[..., 1]) / q; x = a[..., 0] + t * (b[..., 0] - a[..., 0]); ok = (t >= 0) & (t <= 1); lo = np.minimum(lo, np.where(ok, x, 1e9).min(1)); hi = np.maximum(hi, np.where(ok, x, -1e9).max(1))
            ok = (a[..., 1] >= y) & (a[..., 1] <= y + 1); lo = np.minimum(lo, np.where(ok, a[..., 0], 1e9).min(1)); hi = np.maximum(hi, np.where(ok, a[..., 0], -1e9).max(1)); k = hi >= lo; o = np.argsort(lo[k]); g = -1; dr = -1
            for p, q_ in zip(np.floor(lo[k][o]).astype(int).tolist(), np.ceil(hi[k][o]).astype(int).tolist()):
                q_ = max(q_, p + 1)
                if p > dr:
                    if g >= 0: L[y] |= ((1 << (dr - g)) - 1) << g
                    g, dr = p, q_
                else: dr = max(dr, q_)
            if g >= 0: L[y] |= ((1 << (dr - g)) - 1) << g
        H = []                                                                   # elargi : m cases de chaque cote, rang par rang
        for v in L:
            x = v; n = 1; f = 2 * m + 1
            while n < f: s = min(n, f - n); x |= x << s; n += s
            H.append(x)
        E = [0] * (h + 2 * m)
        for y in range(h + 2 * m):
            for z in range(max(0, y - 2 * m), min(h, y + 1)): E[y] |= H[z]
        S = []                                                                   # suites de cases pleines de chaque rang : (rang, depart, longueur)
        for y, v in enumerate(L):
            p = 0
            while v: z = (v & -v).bit_length() - 1; v >>= z; p += z; n = (~v & (v + 1)).bit_length() - 1; S.append((y, p, n)); v >>= n; p += n
        S.sort(key=lambda s: -s[2]); R.append((r, w, h, S, E))
    return R


def _essai(M, G, m, cl=None, loin=3):
    """pose les ilots un a un, au plus bas puis au plus a gauche ; None si l'un ne rentre pas. cl : matiere de chaque ilot ; m cases entre deux ilots de meme matiere, loin * m entre deux matieres (sinon les images reduites melent le noir d'un joint au bord d'une peinture)."""
    plein = (1 << G) - 1; O = [0] * G; b = m // 2; bord = ((1 << b) - 1) | (((1 << b) - 1) << (G - b)) if b else 0; CL = sorted(set(cl.values())) if cl else [0]; OO = {k: [plein if y < b or y >= G - b else bord for y in range(G)] for k in CL}; P = []; bas = {}; MM = {k: [{} for _ in range(G)] for k in CL}; e = (loin - 1) * m if len(CL) > 1 else 0

    def barre(O, memo, y, n):
        """abscisses ou une suite de n cases, posee sur le rang y, toucherait un ilot deja place."""
        e = memo[y].get(n)
        if e is None:
            x = O[y]; k = 1
            while k < n: s = min(k, n - k); x |= x >> s; k += s
            e = memo[y][n] = x
        return e
    for i, R in M:
        best = None; ki = cl[i] if cl else 0; O, memo = OO[ki], MM[ki]
        for r, w, h, S, E in R:
            c = (ki, w, h, len(S)); libre0 = (1 << max(0, G - w + 1)) - 1
            for y in range(bas.get(c, 0), G - h + 1):
                if best and (y + h, y) >= best[0]: break
                f = 0
                for d, p, n in S:
                    f |= barre(O, memo, y + d, n) >> p
                    if f & libre0 == libre0: break
                else:
                    z = ~f & libre0
                    if z: x = (z & -z).bit_length() - 1; best = ((y + h, y), r, x, y, E, h, c); break
        if best is None: return None
        _, r, x, y, E, h, c = best; P.append((i, r, x, y)); bas[c] = y
        for d, v in enumerate(E):
            t = y + d - m
            if 0 <= t < G: O[t] |= ((v << x) >> m) & plein; memo[t] = {}
        if e:
            F = []
            for v in E:                                                          # couronne plus large pour les autres matieres
                z = v; n = 1; f = 2 * e + 1
                while n < f: q = min(n, f - n); z |= z << q; n += q
                F.append(z)
            for d in range(len(E) + 2 * e):
                t = y + d - m - e
                if not 0 <= t < G: continue
                z = 0
                for j in range(max(0, d - 2 * e), min(len(E), d + 1)): z |= F[j]
                z = ((z << x) >> (m + e)) & plein
                for k in CL:
                    if k != ki and z & ~OO[k][t]: OO[k][t] |= z; MM[k][t] = {}
    return P


def range_image(I, marge, G=2048, tours=7, dit=True, cl=None):
    """rangement serre des ilots I (triangles n x 3 x 2, en pouces) dans un carre de cote 1, d'apres leur vraie forme : chacun est pose au plus bas ou il tient, dans l'un de ses quatre sens, les plus grands d'abord ; l'echelle est cherchee par moities. marge : distance entre deux ilots de meme matiere (cl), en part du cote ; le triple entre deux matieres. Rend l'echelle et, par ilot, (quart de tour, x, y du coin bas gauche)."""
    t0 = time.time(); A = [float(np.abs((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0])).sum() / 2) for t in (t[np.unique(np.round(t.mean(1) * 50), axis=0, return_index=True)[1]] for t in I)]; m = max(1, int(math.ceil(marge * G - 1e-6))); D = [np.ptp(t.reshape(-1, 2), axis=0) for t in I]; o = sorted(range(len(I)), key=lambda i: -(max(D[i]) * (min(D[i]) + .3) + A[i])); per = sum(2 * float(d.sum()) for d in D); a = sum(A); lo, hi = 0.0, G / math.sqrt(a); s = .84 * hi; best = None
    for k in range(tours):
        P = _essai([(i, _masques(I[i] * s, G, m)) for i in o], G, m, cl)
        if P is None: hi = s
        else: lo, best = s, P
        if dit: print("     essai %d : %.2f %s, aires %.1f %%  %.0f s" % (k, s, "rentre" if P else "non", 100 * a * s * s / G ** 2, time.time() - t0), flush=True)
        s = .5 * (lo + hi) if lo else .94 * s
        if lo and hi / lo < 1.006: break
    return lo / G, {i: (r, x / G, y / G) for i, r, x, y in best}

def range_formes(lots, marge):
    """rangement « image » des lots deja mis en cases par range_atlas : chaque case tient un ilot, ou plusieurs ilots identiques empiles ; tous suivent le premier."""
    T, K, D, Q, V = [], [], [], [], {}
    for o, mq in lots:
        C = coins(o.data); mt = np.array([V.setdefault(x.name, len(V)) if x else 0 for x in o.data.materials] or [0]); g = np.ones(C["nf"], bool) if mq is None else mq; u = C["uv"]; case = np.floor(u + 1e-7); n = np.nonzero(g & (C["tt"] >= 3))[0]; D.append((o, C, g[C["fl"]], case)); st, tt = C["st"][n], C["tt"][n]
        for j in range(1, int(tt.max()) - 1): k = tt > j + 1; i = np.stack([st[k], st[k] + j, st[k] + j + 1], 1); T.append((u[i] - case[st[k]][:, None]) * CELLULE); K.append(case[st[k]]); Q.append(mt[np.minimum(C["mi"][n[k]], len(mt) - 1)])
    T, K = np.concatenate(T), np.concatenate(K); N, k = np.unique(K[:, 0] + 65536 * K[:, 1], return_inverse=True); k = k.reshape(-1); o = np.argsort(k, kind="stable"); T, k, Q = T[o], k[o], np.concatenate(Q)[o]; b = np.searchsorted(k, np.arange(len(N) + 1)); I = [T[b[i]:b[i + 1]] for i in range(len(N))]; cl = {i: int(np.bincount(Q[b[i]:b[i + 1]]).argmax()) for i in range(len(N))}; s, P = range_image(I, marge, cl=cl)
    R = [np.array(r, float) for r in ([[1, 0], [0, 1]], [[0, -1], [1, 0]], [[-1, 0], [0, -1]], [[0, 1], [-1, 0]])]; coin = np.array([(t.reshape(-1, 2) @ R[P[i][0]].T).min(0) for i, t in enumerate(I)]); G = 2048
    for o, C, lg, case in D:
        j = np.searchsorted(N, case[lg][:, 0] + 65536 * case[lg][:, 1]); u = (C["uv"][lg] - case[lg]) * CELLULE; r = np.array([P[i][0] for i in range(len(N))])[j]; v = np.empty_like(u)
        for q in range(4): m = r == q; v[m] = u[m] @ R[q].T
        w = C["uv"]; w[lg] = (v - coin[j]) * s + .02 / G + np.array([P[i][1:] for i in range(len(N))])[j]; ecrit_uv(o.data, w)


def range_atlas(nom, lots, x0, y0, cote, taille, marge_px=5, decors=2.3, forme="CONCAVE", bavard=6, mini=0.0):
    """Range dans le carre (x0, y0, cote) d'une texture de taille donnee les faces des lots [(objet, masque de faces ou None)]."""
    t0 = time.time(); k = 0; total = 0.0; larg = 64; etir = []; part = {}; minces = 0; paires = {}      # paires : places deja prises par la premiere piece d'une paire symetrique (propriete « miroir », meme nom pour les deux cotes)
    for o, mq in lots:
        me = o.data; C = coins(me); uv = C["uv"]; comp = ilots(C); nc = comp.max() + 1; lc = comp[C["fl"]]
        garde = np.ones(C["nf"], bool) if mq is None else mq
        A3, AU, NB = np.bincount(comp, C["a3"], nc), np.bincount(comp, C["au"], nc), np.bincount(lc, minlength=nc); prem = np.zeros(nc, np.int64); prem[comp[::-1]] = np.arange(C["nf"])[::-1]
        mn, mx = np.full((nc, 2), 1e18), np.full((nc, 2), -1e18)
        for i in (0, 1):
            np.minimum.at(mn[:, i], lc, uv[:, i]); np.maximum.at(mx[:, i], lc, uv[:, i])
        moy = np.stack([np.bincount(lc, uv[:, i], nc) / NB for i in (0, 1)], 1) - mn
        od = np.argsort(lc, kind="stable"); bo = np.searchsorted(lc[od], np.arange(nc + 1)); noms = [m.name for m in me.materials]; r = np.sqrt(np.maximum(A3, 1e-9) / np.maximum(AU, 1e-9)); cle = paires.setdefault(o["miroir"], {}) if o.get("miroir") else {}
        co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[C["vi"]] / IN; m3, M3 = np.full((nc, 3), 1e18), np.full((nc, 3), -1e18)
        for i in (0, 1, 2):
            np.minimum.at(m3[:, i], lc, co[:, i]); np.maximum.at(M3[:, i], lc, co[:, i])
        rl = np.linalg.norm(M3 - m3, axis=1) / np.maximum(np.linalg.norm(mx - mn, axis=1), 1e-6)      # rapport des longueurs : borne l'echelle des ilots degeneres
        s = np.where((r > .87) & (r < 1.15), 1.0, np.clip(r, .5 * rl, 1.3 * rl)); place = me.attributes.get("place"); pi_ = np.ones(nc)       # attribut facultatif des faces : part de densite voulue (1 : normale) ; un ilot prend 1 des que 3 % de sa surface la demande
        if place is not None:
            w_ = np.zeros(C["nf"], np.float32); place.data.foreach_get("value", w_); pi_ = np.where(np.bincount(comp, C["a3"] * (w_ > .99), nc) > .03 * np.maximum(A3, 1e-9), 1.0, np.bincount(comp, C["a3"] * w_, nc) / np.maximum(A3, 1e-9))
        if mini:
            dens_ = np.array([o["densite"] * (decors if noms[C["mi"][p]].startswith("decor_") else DENSITE.get(noms[C["mi"][p]], 1.0)) for p in prem]) * pi_; uv, j = epaissit(uv, lc, nc, np.maximum(NB, 1), s * dens_, mini); minces += j; mn[:], mx[:] = 1e18, -1e18
            for i in (0, 1):
                np.minimum.at(mn[:, i], lc, uv[:, i]); np.maximum.at(mx[:, i], lc, uv[:, i])
            moy = np.stack([np.bincount(lc, uv[:, i], nc) / NB for i in (0, 1)], 1) - mn
        for i in range(nc):
            if not garde[prem[i]]:
                continue
            fin = noms[C["mi"][prem[i]]]; d = o["densite"] * (decors if fin.startswith("decor_") else DENSITE.get(fin, 1.0)) * max(.05, float(pi_[i])); e = (mx[i] - mn[i]) * s[i]
            if max(e) * d > CELLULE * .97:
                raise SystemExit("ilot trop grand : %s %s %s" % (o.name, fin, np.round(e, 1)))
            c = (fin, NB[i], *np.round(e, 2), *np.round(moy[i] * s[i], 1), round(float(A3[i]), 1), *np.round(mn[i], 0)) + (() if place is None else (round(d, 3),)); j = cle.get(c)
            if j is None:
                j = cle[c] = k; k += 1; total += float(np.prod(np.maximum(e * d, .15))); part[o.name] = part.get(o.name, 0) + float(np.prod(e * d))
            q = od[bo[i]:bo[i + 1]]; uv[q] = (uv[q] - mn[i]) * s[i] * d / CELLULE + (j % larg, j // larg)
        ecrit_uv(me, uv); me.polygons.foreach_set("select", garde); me.update()
        f = (C["a3"] > .02) & garde; g = np.sqrt(np.maximum(C["au"], 1e-12) / np.maximum(C["a3"], 1e-12)) * s[comp]; mauvais = f & ((g < .6) | (g > 1.6))
        if C["a3"][mauvais].sum() > .04 * C["a3"][garde].sum():
            etir.append((round(100 * C["a3"][mauvais].sum() / C["a3"][garde].sum()), o.name))
    image = any(o.get("rangement") == "image" for o, _ in lots); bpy.ops.object.select_all(action="DESELECT")
    for o, _ in lots:
        o.select_set(True)
    bpy.context.view_layer.objects.active = lots[0][0]; ts = bpy.context.scene.tool_settings; ts.use_uv_select_sync = True; ts.mesh_select_mode = (False, False, True); t1 = time.time()
    if image: range_formes(lots, marge_px / cote)
    else:
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.uv.pack_islands(rotate=True, scale=True, merge_overlap=True, margin_method="FRACTION", margin=marge_px / cote, shape_method=forme, rotate_method="CARDINAL")
        bpy.ops.object.mode_set(mode="OBJECT")
    dens = []; plein = 0.0
    for o, mq in lots:
        me = o.data; C = coins(me); garde = np.ones(C["nf"], bool) if mq is None else mq; lg = garde[C["fl"]]; uv = C["uv"]
        assert uv[lg].min() > -.001 and uv[lg].max() < 1.001, (o.name, uv[lg].min(), uv[lg].max())
        uv[lg] = (np.array([x0, y0]) + uv[lg] * cote) / taille; ecrit_uv(me, uv); f = garde & (C["a3"] > 1e-4); place = me.attributes.get("place")
        if place is not None:
            w_ = np.zeros(C["nf"], np.float32); place.data.foreach_get("value", w_); f = f & (w_ > .99) if (f & (w_ > .99)).any() else f
        dens.append(math.sqrt(C["au"][f].sum() / C["a3"][f].sum()) * cote / o["densite"])
    print("atlas %-10s %5d ilots  %6.0f in2  %.1f px/in  (rangement %.0f s, total %.0f s)%s" % (nom, k, total, float(np.median(dens)), time.time() - t1, time.time() - t0, "  %d ilots minces elargis a %.2f in" % (minces, mini) if mini else ""), flush=True)
    print("     encombrement :", {n: round(a) for n, a in sorted(part.items(), key=lambda x: -x[1])[:bavard]}, " UV etires (% d'aire) :", sorted(etir, reverse=True)[:12], flush=True)
    return float(np.median(dens))


# ================================================================== peau du capot
class Peau:
    """Reference exacte de la peau : donne station s, longueur l depuis le sommet et normale de tout point voisin."""

    @staticmethod
    def vers(q, c, k=.02):
        """Point decale de k pouce au plus vers le centre de la face."""
        v = c - q; return q + v * min(.04, k / max(np.linalg.norm(v), 1e-9))

    def __init__(self, PC):
        r = PC.RANGS_AV + PC.RANGS_AR; ri = [s for s in r if s >= 3.6]; self.V, self.F, self.Q, self.N = [], [], [], []
        Lh = {s: float(self._long(PC.haut(s))[-1]) for s in r}; self.lmax = 0.0
        for rangs, courbe, dec in ((r, PC.haut, None), (ri, PC.bas, Lh)):
            C = [courbe(s) for s in rangs]; n = len(C[0]); L = [self._long(q) + (dec[s] if dec else 0.0) for s, q in zip(rangs, C)]; self.lmax = max(self.lmax, max(q[-1] for q in L))
            for c in (1, -1):
                b = len(self.V); P = np.array([[(c * x, y, A_S - s) for x, y in q] for s, q in zip(rangs, C)])
                # normales lissees sur la grille, symetriques par rapport au plan x = 0
                du = np.gradient(P, axis=1); dv = np.gradient(P, np.array(rangs), axis=0); nn = np.cross(dv, du) * c
                for j in (0, n - 1):
                    nn[:, j, 0] = 0
                l_ = np.linalg.norm(nn, axis=2, keepdims=True); nn = nn / np.maximum(l_, 1e-9); m = P - np.array([0, -6.0, 0]); m[..., 2] = 0
                nn = np.where((nn * m).sum(2, keepdims=True).mean() < 0, -nn, nn); self.V += P.reshape(-1, 3).tolist(); self.N += nn.reshape(-1, 3).tolist()
                for i in range(len(rangs) - 1):
                    for j in range(n - 1):
                        self.F.append((b + i * n + j, b + i * n + j + 1, b + (i + 1) * n + j + 1, b + (i + 1) * n + j)); self.Q.append((rangs[i], rangs[i + 1], L[i][j], L[i][j + 1], L[i + 1][j], L[i + 1][j + 1], c))
        self.V = np.array(self.V); self.N = np.array(self.N); self.arbre = BVHTree.FromPolygons(self.V.tolist(), self.F)

    @staticmethod
    def _long(q):
        return np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]

    def lit(self, P, Pc):
        """P : point ; Pc : point voisin, vers l'interieur de la face, qui choisit la maille. Rend s, l, cote, distance, normale lissee, normale de maille."""
        co, no, i, d = self.arbre.find_nearest(Vector(Pc)); s0, s1, a, b, e, f, c = self.Q[i]; A, B, D, E = (self.V[k] for k in self.F[i]); s = A_S - P[2]; t = (s - s0) / (s1 - s0)
        g, h = A + (E - A) * t, B + (D - B) * t; w = h - g; u = float((P - g) @ w / max(w @ w, 1e-12)); l = (a + (e - a) * t) * (1 - u) + (b + (f - b) * t) * u
        nA, nB, nD, nE = (self.N[k] for k in self.F[i]); T, U = min(max(t, 0), 1), min(max(u, 0), 1); n = (nA * (1 - T) + nE * T) * (1 - U) + (nB * (1 - T) + nD * T) * U
        return s, l, c, d, norme(n), np.array(no)


def _prepare(me, ngones=0):
    """Coupe le maillage dans le plan x = 0 ; triangule les grandes faces de chant."""
    bm = bmesh.new(); bm.from_mesh(me); g = list(bm.verts) + list(bm.edges) + list(bm.faces); bmesh.ops.bisect_plane(bm, geom=g, dist=1e-6, plane_co=(0, 0, 0), plane_no=(1, 0, 0))
    if ngones:
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > ngones], quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(me); bm.free()


def peau_capot(objs, PC, R, taille, marge=10):
    """Deplie la peau peinte a plat dans la moitie haute de l'atlas : nez en haut, cote gauche de l'avion a gauche.
    Rend {objet: masque des faces rangees ailleurs}, les pixels par pouce et le tableau de la peau."""
    ppi = min((taille / 2 - marge) / R.lmax, (taille / 2 - 2 * marge) / 73.6); out = {}; pose = {}
    for o in objs:
        me = o.data; _prepare(me, 5)
        co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1] / IN; uv = coins(me)["uv"]; reste = np.ones(len(me.polygons), bool); norm = [None] * len(me.loops)
        ext = {i for i, m in enumerate(me.materials) if m.name == "capot_ext"}
        for p in me.polygons:
            if p.material_index not in ext:
                continue
            I = list(p.vertices); P = co[I]; c = P.mean(0); n = np.array([p.normal[0], p.normal[2], -p.normal[1]]); lu = [R.lit(q, R.vers(q, c)) for q in P]
            if max(x[3] for x in lu) > 3.3 or min(abs(float(n @ x[5])) for x in lu) < .72 or (c[0] and any(x[2] != (1 if c[0] > 0 else -1) for x in lu)):
                continue
            reste[p.index] = False
            for li, (s, l, sg, d, nl, nm) in zip(p.loop_indices, lu):
                uv[li] = (.5 - sg * l * ppi / taille, 1 - (marge + s * ppi) / taille)
                if d < .02:
                    norm[li] = (nl[0], -nl[2], nl[1])
        lg = coins(me)["fl"]; pose[o] = (uv[~reste[lg]].copy(), norm); out[o] = reste; autre = coins(me)["uv"]
        for p in me.polygons:                         # chants : bandes droites (longueur le long du bord, profondeur)
            if reste[p.index] and p.material_index in ext:
                n = np.array([p.normal[0], p.normal[2], -p.normal[1]]); P = co[list(p.vertices)]; c = P.mean(0); lu = [R.lit(q, R.vers(q, c)) for q in P]
                if max(x[3] for x in lu) < .22 and max(abs(float(n @ x[5])) for x in lu) < .5:
                    k = 1 if abs(n[2]) > .7 else 0; b = 30 * math.floor(np.mean([x[k] for x in lu]) / 30); sg = lu[0][2]
                    for li, x in zip(p.loop_indices, lu):
                        autre[li] = (x[k] + 4000 + 500 * k + (1000 if sg > 0 else 0) + 100 * (b / 30), x[3] + 3 * round(c[1] if k == 0 else c[2]))
        ecrit_uv(me, autre)
    return out, pose, ppi


def interieur_capot(objs, R):
    """Faces interieures des panneaux : UV reprises de la peau, en pouces (longueur depuis le sommet, station)."""
    for o in objs:
        me = o.data; ok = {i for i, m in enumerate(me.materials) if m.name == "composite_int"}; _prepare(me, 8); uv = coins(me)["uv"]
        co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1] / IN
        for p in me.polygons:
            if p.material_index in ok:
                n = np.array([p.normal[0], p.normal[2], -p.normal[1]]); P = co[list(p.vertices)]; c = P.mean(0); lu = [R.lit(q, R.vers(q, c)) for q in P]
                if max(x[3] for x in lu) < 1.6 and min(abs(float(n @ x[5])) for x in lu) > .6 and not any(x[2] != (1 if c[0] > 0 else -1) for x in lu if abs(c[0]) > .01):
                    for li, x in zip(p.loop_indices, lu):
                        uv[li] = (-x[2] * x[1] + 6000, x[0])
        ecrit_uv(me, uv)


def finit_peau(o, reste, pose):
    """Remet les UV de la peau apres le rangement du reste, et lisse ses normales sur la surface de reference."""
    me = o.data; C = coins(me); uv = C["uv"]; uv[~reste[C["fl"]]] = pose[0]; ecrit_uv(me, uv); n = np.zeros(C["nl"] * 3); me.corner_normals.foreach_get("vector", n); n = n.reshape(-1, 3)
    for i, x in enumerate(pose[1]):
        if x is not None:
            n[i] = x
    me.normals_split_custom_set(n.tolist()); me.update()


def normales_ponderees(o, ecart=70.0):
    """Normales lissees, ponderees par l'aire et l'angle. Securite : un coin dont la normale s'ecarte de plus de `ecart` degres de sa face (face vrillee ou eclat) reprend celle de la face, sinon il fait une tache claire ou sombre."""
    m = o.modifiers.new("n", "WEIGHTED_NORMAL"); m.keep_sharp = True; m.weight = 60; m.mode = "FACE_AREA_WITH_ANGLE"
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.clear(); v = o.data; n = v.name; o.data = me
    if v.users == 0:
        bpy.data.meshes.remove(v)
    me.name = n
    C, N, t = np.zeros(3 * len(me.loops)), np.zeros(3 * len(me.polygons)), np.zeros(len(me.polygons), np.int32); me.corner_normals.foreach_get("vector", C); me.polygons.foreach_get("normal", N); me.polygons.foreach_get("loop_total", t); C, N = C.reshape(-1, 3), np.repeat(N.reshape(-1, 3), t, 0); b = (C * N).sum(1) < math.cos(math.radians(ecart))
    if b.any(): C[b] = N[b]; me.normals_split_custom_set(C.tolist()); me.update()
    return int(b.sum())


# ================================================================== decors plaques sur les pieces
def pose_decor(o, d, M):
    """Plaque un decor sur la piece o : grille projetee sur la surface suivant l'axe Z du repere M. Rend l'objet cree."""
    me = o.data; co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1] / IN; t = BVHTree.FromPolygons(co.tolist(), [tuple(p.vertices) for p in me.polygons])
    l, h, z = d["l"], d["h"], M[:3, 2]; forme = d.get("forme", "rect"); V, F, U = [], [], []

    def sommet(x, y):
        V.append((x, y)); U.append((x / l + .5, y / h + .5))
    if forme == "disque":
        sommet(0, 0); n = 48; r = l / 2 * .985
        for k in (.5, 1.0):
            for i in range(n):
                a = 2 * math.pi * i / n; sommet(r * k * math.cos(a), r * k * math.sin(a))
        F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]
    elif forme == "goutte":
        r = l / 2 - .012; yc = h / 2 - l / 2; b = yc + h / 2 - .02; a = math.acos(r / b); n = 40; sommet(0, yc)
        for i in range(n + 1):
            u = a + (2 * math.pi - 2 * a) * i / n; sommet(r * math.sin(u), yc - r * math.cos(u))
        sommet(0, yc - b); F = [(0, 1 + i, 2 + i) for i in range(n)] + [(0, n + 1, n + 2), (0, n + 2, 1)]
    else:
        nx, ny = max(2, round(l / .28)), max(2, round(h / .28)); e = .006
        for j in range(ny + 1):
            for i in range(nx + 1):
                sommet((i / nx - .5) * (l - e), (j / ny - .5) * (h - e))
        F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    H = []
    for x, y in V:
        p = M @ np.array([x, y, 2.5, 1]); q = t.ray_cast(Vector(p[:3]), Vector(-z), 6.0)
        if q[0] is None:
            raise SystemExit("decor hors de la piece : %s %s" % (d["nom"], (round(x, 2), round(y, 2))))
        H.append(2.5 - q[3])
    H = np.array(H); ec = float(np.ptp(H)); H = np.full(len(H), H.max() if d["plat"] == "haut" else np.median(H)) if d.get("plat") else H
    W = [(M @ np.array([x, y, k + .010, 1]))[:3] for (x, y), k in zip(V, H)]; nom = "decor_" + d["nom"]; m = bpy.data.meshes.new(nom); m.from_pydata([(p[0] * IN, -p[2] * IN, p[1] * IN) for p in W], [], F)
    u0, u1 = m.uv_layers.new(name="UVMap"), m.uv_layers.new(name="DECOR"); m.materials.append(matiere(nom))
    for p in m.polygons:
        p.use_smooth = True
        for li, v in zip(p.loop_indices, p.vertices):
            u0.data[li].uv = (V[v][0] + 5000, V[v][1]); u1.data[li].uv = U[v]
    r = bpy.data.objects.new(nom, m); bpy.context.scene.collection.objects.link(r); print("   decor %-24s relief %.3f in  hauteur %.2f" % (d["nom"], ec, H.mean())); return r

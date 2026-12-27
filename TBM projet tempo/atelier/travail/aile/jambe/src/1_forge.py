# -*- coding: utf-8 -*-
"""Module jambe du train principal gauche : fut forge a deux bras, tourillons, tube chrome, demi-fourche et essieu, compas, verin de train, contacteur, flexible de frein, valves, visserie.
Repere jambe : u = x - X_JAMBE (vers l'exterieur), h = hauteur au-dessus du bas du fut, d = a - A_JAMBE (vers l'avant). Repere fourche : meme orientation, origine au centre de l'essieu.
Formes relevees sur : photo Daher « trappe basse » b (vrai 960, camera calee), jambe deposee C-GOWX (jambe renforcee, camera calee), photo de face AOPA du 960 (projection droite), verin AVEX (vue de profil), jambes deposees N101NX."""
import math, os, hashlib, inspect
import numpy as np
import bpy, bmesh
from geo import *
from formes import *
import fonte as fd
from fonte import boule, capsule, cylindre, pave, prisme, tourne, plan, boudin, union, moins, inter, gonfle, place, coule
import cotes_aile as G
import mouv_aile_jambe as MV

UX, UY, UZ = (1.0, 0, 0), (0, 1.0, 0), (0, 0, 1.0); O = (0.0, 0, 0)
BASE = np.array([G.X_JAMBE, G.Y_BAS_FUT, G.A_JAMBE]); MJ = tra(*BASE); ME = tra(*G.ESSIEU); HE = float(G.ESSIEU[1] - G.Y_BAS_FUT)      # HE : hauteur de l'essieu dans le repere jambe (-20.6)
AXH = repere(O, UY, UX)                           # revolution autour de l'axe du fut : z local = h
PDH = repere(O, (-1, 0, 0), UZ)                   # contour (d, h) extrude suivant u (z local = -u)
PUH = repere(O, UZ, UX)                           # contour (u, h) extrude suivant d
D = G.D_AXES; RC = G.D_CHROME / 2; HF = float(G.Y_HAUT_FUT - G.Y_BAS_FUT)
loc = lambda P: np.asarray(P, float) - BASE
AV, AR, H0, B0, S0, VT, VF, BF = (loc(p) for p in (G.ROTULE_AV, G.ROTULE_AR, G.COMPAS_H0, G.COMPAS_B0, G.COMPAS_S0, G.VERIN_TIGE0, G.VERIN_FIXE, G.BIELLE_FUT0))
AXE = (AV - AR) / np.linalg.norm(AV - AR)         # axe de rotation de la jambe, vers l'avant
KU = AXE[0] / AXE[2]; U0 = AV[0] - KU * AV[2]     # plan milieu des bras : u = U0 + KU d ; il contient l'axe des tourillons et le milieu du bossage avant (mesure de face : .6 a d = 6,2)
P = lambda u, h, d: np.array([u, h, d], float)


def paxe(d): return AV + AXE * ((d - AV[2]) / AXE[2])                                  # point de l'axe des tourillons a la distance d devant le fut
def mil(d): return U0 + KU * d                                                         # plan milieu des bras


# ================================================================== fonderie : aretes nettes, coque fermee, reduction sans aiguilles
def _aretes(f, V, F, pas, tours=3):
    n = len(V)
    for _ in range(tours):
        C = fd._projette(f, V[F].mean(1), 2, pas); N = fd.gradient(f, C, .003); d = (N * C).sum(1); A = np.zeros((n, 3, 3)); b = np.zeros((n, 3)); k = np.bincount(F.ravel(), minlength=n).astype(float)
        for i in range(3):
            for p in range(3):
                b[:, p] += np.bincount(F[:, i], N[:, p] * d, n)
                for q in range(3): A[:, p, q] += np.bincount(F[:, i], N[:, p] * N[:, q], n)
        l = .02 * np.maximum(k, 1); A[:, [0, 1, 2], [0, 1, 2]] += l[:, None]; W = np.linalg.solve(A, (b + l[:, None] * V)[..., None])[..., 0]; Q = W - V; m = np.linalg.norm(Q, axis=1, keepdims=True); V = V + Q * np.minimum(1, .7 * pas / np.maximum(m, 1e-9))
    return V


def _ferme(V, F):
    """soude les levres des fentes laissees par les facettes nulles, rebouche le reste, garde les grandes coques"""
    def bord(F):
        E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); m = len(V); return E[~np.isin(E[:, 0] * m + E[:, 1], E[:, 1] * m + E[:, 0])]
    L_ = bord(F)
    if len(L_):
        B = np.unique(L_); d = np.linalg.norm(V[B][:, None] - V[B][None], axis=2); k = np.arange(len(V)); k[B] = B[(d < 1e-3).argmax(1)]; F = k[k][F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]
    suite = {int(q): int(p) for p, q in bord(F)}; R = []
    while suite:
        a, p = suite.popitem(); B = [a]
        while p is not None and p != a: B.append(p); p = suite.pop(p, None)
        R += [(B[0], B[n], B[n + 1]) for n in range(1, len(B) - 1)]
    F = np.vstack([F, np.array(R, F.dtype)]) if R else F; e = np.arange(len(V))
    while True:
        m = np.repeat(e[F].min(1), 3); q = e.copy(); np.minimum.at(q, F.ravel(), m); q = q[q]
        if (q == e).all(): break
        e = q
    c = e[F[:, 0]]; u, n = np.unique(c, return_counts=True); F = F[np.isin(c, u[n > .02 * n.max()])]; u, F = np.unique(F, return_inverse=True); return V[u], F.reshape(-1, 3)


def _reduit(f, V, F, n):
    if not n or n >= len(F): return V, F
    me = bpy.data.meshes.new("reduit"); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new("reduit", me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("d", "DECIMATE"); m.ratio = n / len(F); m.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    bm = bmesh.new(); bm.from_mesh(m2); bpy.data.meshes.remove(m2); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update()
    V, F = np.array([v.co for v in bm.verts], float), np.array([[v.index for v in q.verts] for q in bm.faces], np.int64); bm.free(); return fd._projette(f, V, 2, .02), F


def _repare(f, V, F, tours=14):
    """bascule une arete, fond un sommet dans son voisin ou le recentre tant que les faces suivent mieux le champ ensuite"""
    def cout(T):
        Q = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n = np.linalg.norm(Q, axis=1); L_ = np.linalg.norm(np.roll(T, -1, 1) - T, axis=2).max(1); C = T.mean(1); e = np.abs(fd._par_paquets(f, C))
        return L_ * (np.maximum(.93 - (Q * fd.gradient(f, C, .003)).sum(1) / np.maximum(n, 1e-12), 0) + 8 * np.maximum(e - .012, 0) + .6 * np.maximum(1 - n / np.maximum(L_, 1e-9) / .008, 0))
    F = [tuple(int(v) for v in t) for t in F]; c = list(cout(V[np.array(F)])); n0 = len(F)
    for _ in range(tours):
        bord = {(t[k], t[(k + 1) % 3]): i for i, t in enumerate(F) if t for k in range(3)}; tour = {}
        for i, t in enumerate(F):
            for v in t or (): tour.setdefault(v, []).append(i)
        voisins = lambda u: {v for i in tour[u] for v in F[i]} - {u}; L_ = {}; X = []; nv = len(V)
        for i in range(len(F)):
            if F[i] is None or c[i] < .012: continue
            for u in F[i]:
                if (u, -2) not in L_: L_[u, -2] = (tuple(tour[u]), tuple(tuple(nv + len(X) if q == u else q for q in F[m]) for m in tour[u]), (u, *voisins(u))); X.append(V[list(voisins(u))].mean(0))
            for k in range(3):
                a, b, o = F[i][k], F[i][(k + 1) % 3], F[i][(k + 2) % 3]; j = bord.get((b, a))
                if j is None: continue
                d = next(v for v in F[j] if v != a and v != b)
                if (o, d) not in bord and (d, o) not in bord: L_[min(a, b), max(a, b), -1] = ((i, j), ((o, a, d), (d, b, o)), (a, b, o, d))
                if np.linalg.norm(V[a] - V[b]) < .20 and voisins(a) & voisins(b) == {o, d}:
                    for u, v in ((a, b), (b, a)): L_[u, v, 0] = (tuple(tour[u]), tuple(tuple(v if q == u else q for q in F[m]) for m in tour[u] if v not in F[m]), (u, v, o, d))
                    if (min(a, b), max(a, b), 1) not in L_: t = tuple(dict.fromkeys(tour[a] + tour[b])); L_[min(a, b), max(a, b), 1] = (t, tuple(tuple(nv + len(X) if q in (a, b) else q for q in F[m]) for m in t if not (a in F[m] and b in F[m])), (a, b, o, d)); X.append((V[a] + V[b]) / 2)
        if not L_: break
        V = np.vstack([V, fd._projette(f, np.array(X), 3, .03)]); L_ = list(L_.values()); T = [t for q in L_ for t in q[1]]; e = cout(V[np.array(T)]); p = np.cumsum([0] + [len(q[1]) for q in L_]); gain = np.array([sum(c[i] for i in q[0]) - e[p[k]:p[k + 1]].sum() for k, q in enumerate(L_)]); pris = set(); fait = 0
        for k in np.argsort(-gain):
            if gain[k] < .002: break
            vieux, neuf, som = L_[k]; autour = {i for v in som for i in tour[v]} | set(vieux)
            if autour & pris: continue
            pris |= autour; fait += 1; vieux = list(vieux)
            for m, i in enumerate(vieux): F[i], c[i] = (neuf[m], e[p[k] + m]) if m < len(neuf) else (None, 0)
        if not fait: break
    F = np.array([t for t in F if t], np.int64); print("   fonte reparee : %d faces ramenees a %d, ecart restant %.2f" % (n0, len(F), sum(c)), flush=True); u, F = np.unique(F, return_inverse=True); return V[u], F.reshape(-1, 3)


_CACHE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "travail", "aile", "jambe"))      # maillages deja calcules, seulement pour gagner du temps ; tout se refait sans eux


def forge(fonction, lo, hi, nom, triangles, fin="train_blanc", M=None, pas=.05, vif=.03, dep=()):
    """piece forgee : fonction() rend (champ, zones) ; dep : fonctions dont depend la forme"""
    f, zones = fonction(); cle = hashlib.md5((inspect.getsource(fonction) + "".join(inspect.getsource(x) for x in dep) + repr((lo, hi, triangles, pas, KU, U0, HE, HF, H0.tolist(), B0.tolist(), S0.tolist(), VT.tolist(), AV.tolist(), AR.tolist())) + inspect.getsource(_aretes) + inspect.getsource(_repare)).encode()).hexdigest()[:16]
    d = os.path.join(_CACHE, "cache"); fic = os.path.join(d, "%s_%s.npz" % (nom, cle)); m0 = fd.maille

    def m1(f_, lo_, hi_, pas_=.05):
        if os.path.exists(fic): z = np.load(fic); return z["V"], z["F"]
        V, F = _ferme(*m0(f_, lo_, hi_, pas_)); V, F = _repare(f_, *_reduit(f_, _aretes(f_, V, F, pas_), F, triangles))
        if os.path.isdir(_CACHE):
            os.makedirs(d, exist_ok=True)
            for q in os.listdir(d):
                if q.startswith(nom + "_"): os.remove(os.path.join(d, q))
            np.savez(fic, V=V, F=F)
        return V, F
    fd.maille = m1
    try: return coule(f, lo, hi, nom, None, fin, MJ if M is None else M, pas, zones=zones, vif=vif)
    finally: fd.maille = m0


def biais(f): return lambda Q: f(Q - np.outer(U0 + KU * Q[:, 2], (1.0, 0, 0)))         # champ decrit autour du plan milieu des bras (u' = 0)


# ================================================================== 1. fut : manchon, deux bras, tete, corne arriere, bossages
FRONT = lambda d: 6.75 + .615 * (d - 5.9)         # chant avant du bras diagonal [M] fiche : 31 degres
FEN = adouci([(2.65, 7.26), (13.37, 13.60), (2.65, 13.60)], [1.30, .62, 1.40], 15)     # fenetre triangulaire [M] C-GOWX redressee
CONT = [(.2, FRONT(.2)), (14.55, FRONT(14.55)), (15.20, 12.72), (15.38, 13.35), (15.38, 15.27), (.2, 15.27)]      # silhouette des deux bras, de cote
D_TETE = (13.42, 15.40)                           # tete : faces planes, le long de l'axe des tourillons
OUV = 65.0                                        # l'ouverture du haut du fut regarde vers l'arriere et l'exterieur (degres depuis l'exterieur) [M] C-GOWX, N101NX


def champ_fut():
    manchon = tourne([(0, 0), (0, 2.10), (.12, 2.22), (4.18, 2.22), (4.52, 1.98), (8.2, 1.95), (8.2, 0)], AXH)
    haut = inter(cylindre(P(0, 5, 0), P(0, HF, 0), 2.30, .10), plan(P(0, 7.55, 0), (0, -1, .27)), r=.10)
    t = math.atan(.27); fut = union(union(manchon, haut, r=.16), fd.tore(repere((0, 7.70, 0), (0, math.cos(t), -math.sin(t)), UX) @ np.eye(4), 2.29, .155), r=.10); fut = union(fut, fd.tore(repere((0, 10.55, 0), UY, UX), 2.27, .13), r=.10)
    o = P(math.cos(math.radians(OUV)), 0, -math.sin(math.radians(OUV))); fut = moins(fut, inter(plan(o * 1.05, -o), plan(P(0, 10.95, 0), (0, -1, 0)), plan(P(0, 17.80, 0), UY), r=.20), r=.06)
    # les deux bras : silhouette pleine, moins la fenetre, moins les poches entre semelles
    cadre = prisme(rentre(CONT, .42), PDH, -3, 3, .02); tour = prisme(rentre(FEN[::-1], -.40), PDH, -3, 3, .02); poche = moins(cadre, tour)
    bras = moins(prisme(CONT, PDH, -.85, .85, .09), prisme(FEN, PDH, -3, 3, .02), r=.08)
    ext = inter(poche, plan(P(.24, 0, 0), (-1, 0, 0)), r=.16); inte = inter(poche, plan(P(-.22, 0, 0), UX), plan(P(0, 13.35, 0), UY), r=.16)
    creux = inter(prisme(adouci([(1.2, 14.02), (12.2, 14.02), (12.9, 12.95), (14.0, 12.60), (14.62, 13.25), (14.62, 14.86), (1.2, 14.86)], [.1, .3, .3, .5, .6, .5, .1], 15), PDH, -3, 3, .02), plan(P(-.36, 0, 0), (-1, 0, 0)), r=.16)
    bras = moins(moins(bras, ext, r=.05), inte, r=.05); bras = moins(bras, creux, r=.05)
    bras = union(bras, pave(repere((.24, 12.98, 13.02), UX, UZ), 1.36, .78, .16, .03), r=.02)                                    # plage de la plaque rivetee
    # ame sous le bras, chant avant arrondi, levre basse, bossage avant en trompette
    ame = prisme([(1.0, 2.85), (5.0, 2.95), (5.95, 3.9), (5.95, 7.3), (1.0, 4.3)], PDH, -.21, .21, .09); levre = boudin([P(0, 2.98, 1.0), P(0, 3.02, 3.2), P(0, 3.10, 5.35)], [.36, .34, .26], ((1, 0, 0), 1.35))
    ame = union(ame, levre, r=.16); ame = union(ame, cylindre(P(0, 3.72, 4.55), P(0, 3.72, 6.20), .30, .12, .54), r=.30)
    ame = moins(ame, cylindre(P(-.60, 3.48, 3.72), P(-.12, 3.48, 3.72), .27, .02), r=.03)
    bras = biais(union(bras, ame, r=.18))
    tete = cylindre(paxe(D_TETE[0]), paxe(D_TETE[1]), 1.22, .10); bras = union(bras, tete, r=.28)
    f = union(fut, bras, r=.24)
    f = union(f, pave(repere((mil(1.9) * .5, 17.72, 1.95), UY, UX), 1.70, 3.56, 1.40, .14), r=.28)                                # tete du fut : plage avant de la valve
    # corne arriere et son tourillon conique
    corne = union(cylindre(paxe(-.9), paxe(-3.46), 1.12, .08, .80), prisme([(-1.0, 12.1), (-1.85, 12.5), (-2.45, 13.6), (-3.2, 14.6), (-3.2, 15.9), (-2.5, 16.3), (-1.9, 17.2), (-1.0, 17.5)], PDH @ tra(0, 0, 0), .55, 1.10, .12), r=.35); f = union(f, corne, r=.22)
    # bossage de l'oeil de tige du verin
    f = union(f, cylindre(P(VT[0], VT[1], .46), P(VT[0], VT[1], VT[2] + .535), 1.42, .15), r=.32)
    # patte du compas, plage du contacteur
    f = union(f, union(cylindre(P(-1.2, H0[1], H0[2]), P(1.2, H0[1], H0[2]), .60, .05), pave(repere((0, H0[1], 2.45), UX, UZ), 2.0, 1.12, 2.16, .16), r=.12), r=.24)
    f = union(f, pave(repere((1.9, 3.05, -.12), UX, UY), 2.25, 1.9, .86, .08), r=.10)
    # alesages
    f = moins(f, cylindre(P(0, -1, 0), P(0, 9.6, 0), RC + .02, .01), cylindre(P(0, 8.9, 0), P(0, 18.14, 0), 1.95, .12), cylindre(P(0, -1, 0), P(0, .34, 0), 1.72, .01), r=.03)
    f = moins(f, cylindre(paxe(D_TETE[0] - 1), paxe(D_TETE[0] + .26), .80, .02), r=.03); f = moins(f, cylindre(P(-2, H0[1], H0[2]), P(2, H0[1], H0[2]), .40, .01), r=.03)
    f = moins(f, cylindre(P(VT[0], VT[1], 1), P(VT[0], VT[1], VT[2]), D["verin"] / 2 + .01, .01), r=.03)
    interieur = inter(cylindre(P(0, .30, 0), P(0, 18.3, 0), 1.985, .02), plan(P(0, 9.05, 0), (0, -1, 0)))
    return f, [(interieur, "acier_sombre")]


# ================================================================== 2. demi-fourche exterieure (repere essieu : u, e = hauteur, d)
EB = float(G.COMPAS_B0[1] - G.ESSIEU[1]); DB = float(G.COMPAS_B0[2] - G.ESSIEU[2])     # axe bas du compas
_fi, _fe = [(a - G.X_JAMBE, e) for e, a, b in G.FOURCHE], [(b - G.X_JAMBE, e) for e, a, b in G.FOURCHE]


def champ_fourche():
    col = tourne([(9.98, 0), (9.98, 1.98), (10.16, 2.17), (12.68, 2.17), (12.86, 2.0), (12.86, 0)], AXH)
    prof = adouci([(-.3, 12.70), (2.3, 12.66), (4.05, 12.42), _fe[0], _fe[1], _fe[2], _fe[3], (_fe[4][0], -1.9), (_fi[4][0], -1.9), _fi[3], _fi[2], (3.44, 8.75), (3.12, 9.62), (2.35, 10.02), (-.3, 10.02)], [0, .5, .6, .4, .5, .5, .2, 0, 0, .2, .8, .7, .7, .8, 0], 15)
    arete = lambda f: (lambda Q: f(np.column_stack([Q[:, 0] + .055 * np.sqrt(Q[:, 2] ** 2 + .02) * (Q[:, 0] > 4.0), Q[:, 1], Q[:, 2]])))      # face exterieure a legere arete mediane [P]
    poutre = inter(arete(prisme(prof, PUH, -3, 3, .02)), prisme(adouci([(-2.02, 13.2), (-2.10, 10.4), (-1.98, 8.2), (-1.68, 5.0), (-1.65, 3.2), (-1.65, 0)] + [(-1.65 * math.cos(t), -1.65 * math.sin(t)) for t in np.linspace(.2, math.pi - .2, 11)] + [(1.65, 0), (1.65, 3.2), (1.68, 5.0), (1.98, 8.2), (2.10, 10.4), (2.02, 13.2)], .3, 15), PDH, -6, 6, .02), r=.13)
    f = union(col, poutre, r=.30)
    f = union(f, union(cylindre(P(-1.2, EB, DB), P(1.2, EB, DB), .60, .05), pave(repere((0, EB, 2.35), UX, UZ), 1.9, 1.12, 2.16, .16), r=.12), r=.24)
    f = union(f, cylindre(P(.05, 11.0, 1.4), P(.05, 10.66, 2.72), .58, .12), r=.22)                                             # nez sous la patte, avec son bouchon ovale [P]
    n = P(math.cos(math.radians(222)), 0, math.sin(math.radians(222))); f = union(f, cylindre(P(0, 11.35, 0) + n * 1.6, P(0, 11.35, 0) + n * 2.36, .62, .08), r=.15)      # plage de la valve
    f = union(f, cylindre(P(4.2, 0, 0), P(4.80, 0, 0), 1.18, .06), cylindre(P(3.42, 0, 0), P(3.9, 0, 0), 1.22, .06), r=.10); f = moins(f, cylindre(P(4.73, 0, 0), P(5.2, 0, 0), .80, .01), r=.02)
    f = moins(f, cylindre(P(0, 12.55, 0), P(0, 13.5, 0), 1.60, .01), r=.03); f = moins(f, cylindre(P(-2, EB, DB), P(2, EB, DB), .40, .01), r=.03)
    return f, []


# ================================================================== 3. compas : la meme piece en haut et en bas (interchangeables, comme sur les photos des deux jambes)
# repere : X lateral, s le long du bras depuis l'axe du pied, w vers l'avant ; en haut X = -u, en bas X = +u
LC = G.L_COMPAS; OREILLE = (.17, .70); R_PIED, X_PIED = .62, (1.25, 2.19)               # oreille du sommet (cote X < 0), pieds [M] photo b


def _levier(r):
    """point du levier du contacteur a la distance r de l'axe haut, dans le repere (s, w) du compas superieur au repos"""
    t = math.radians(148.0); v = P(0, math.sin(t), math.cos(t)) * r; s = norme(S0 - H0); w = np.cross(np.array([-1.0, 0, 0]), s); return float(v @ s), float(v @ w)


def _compas(haut):
    PUS = np.eye(4); LV = lambda u, r: P(-u, *_levier(r))
    bi = prisme(adouci([(2.15, -.25), (2.15, .74), (.16, 4.70), (-.34, 4.75), (-.14, 3.85), (1.25, .97), (1.25, -.25)], [0, .5, .3, .2, .7, .5, 0], 20), PUS, -.30, .30, .12)
    be = prisme(adouci([(-2.15, -.25), (-2.15, .74), (-.75, 4.52), (-.71, 5.0), (-.16, 5.0), (-.02, 4.2), (-1.25, .97), (-1.25, -.25)], [0, .5, .5, .1, .1, .7, .5, 0], 20), PUS, -.30, .30, .12)
    toile = prisme([(-1.7, 1.0), (1.7, 1.0), (.2, 4.5), (-.55, 4.5)], PUS, -.14, .12, .03); levre = boudin([P(u, s, .02) for u, s in ((-1.75, 1.00), (-1.05, 1.33), (0, 1.50), (1.05, 1.33), (1.75, 1.00))], [.25, .235, .23, .235, .25])
    f = union(bi, be, r=.16); f = union(f, toile, r=.11); f = union(f, levre, r=.13)
    f = union(f, union(cylindre(P(-X_PIED[1], 0, 0), P(-X_PIED[0], 0, 0), R_PIED, .05), cylindre(P(X_PIED[0], 0, 0), P(X_PIED[1], 0, 0), R_PIED, .05)), r=.14)
    f = moins(f, cylindre(P(-X_PIED[0], 0, 0), P(X_PIED[0], 0, 0), .72, .02), r=.04)                                            # place de la patte du fut
    f = moins(f, cylindre(P(-.155, LC, 0), P(1.6, LC, 0), .70, .02), r=.05)                                                     # place de l'oreille de l'autre compas
    f = union(f, cylindre(P(-OREILLE[1], LC, 0), P(-OREILLE[0], LC, 0), .585, .05), r=.10); f = moins(f, cylindre(P(-3, LC, 0), P(3, LC, 0), .36, .01), cylindre(P(-3, 0, 0), P(3, 0, 0), .475, .01), r=.03)
    f = moins(f, cylindre(P(-.08, 3.72, -.02), P(-.08, 3.72, 1), .17, .01), r=.02)
    if haut:                                                                                                                    # anneau guide du flexible, venu de forge avec le bras exterieur ; levier du contacteur
        A, t = MV.ANNEAU * P(-1, 1, 1), norme(MV.T_ANNEAU * P(-1, 1, 1)); f = union(f, capsule(P(-1.50, 1.72, .10), P(-1.74, 1.95, .60), .20, .15), r=.10)
        f = union(moins(f, cylindre(A - t, A + t, .46, .01)), moins(cylindre(A - t * .24, A + t * .24, .60, .05), cylindre(A - t, A + t, .46, .01), r=.04), r=.08)
        f = union(f, boudin([LV(1.92, .40), LV(2.00, .95), LV(2.48, 1.30), LV(3.02, 1.56)], [.26, .21, .17, .16]), r=.10); f = union(f, cylindre(LV(2.86, 1.56), LV(3.34, 1.56), .235, .04), r=.05)
    return f, []


def champ_compas_h(): return _compas(True)
def champ_compas_b(): return _compas(False)


def repere_compas(A, B, x):
    s = norme(np.asarray(B) - np.asarray(A)); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, s, np.cross(np.asarray(x, float), s), A; return M


MCH = MJ @ repere_compas(H0, S0, (-1.0, 0, 0)); MCB = MJ @ repere_compas(B0, S0, UX)     # places au repos (amortisseur detendu)


# ================================================================== outils des petites pieces
def aj(p): return p.T(MJ)
def ae(p): return p.T(ME)
def rx(profil, y, z, n, fin, **k): return revolution(profil, n, fin, **k).T(repere((0, y, z), UX, UY))      # axe parallele a u ; profil [(u, rayon)]
def rh(profil, n, fin, **k): return revolution(profil, n, fin, **k).T(AXH)               # autour du fut ; profil [(h, rayon)]


def vis6(d, fin="visserie", h=None, rondelle=True):
    """vis a tete six pans avec rondelle, base en z = 0 (d : diametre nominal)"""
    e = .10 * d + .015; q = six_pans(1.55 * d, h or .62 * d, fin=fin, z0=e if rondelle else 0)
    return (q + revolution([(0, 0), (0, 1.05 * d), (e * .8, 1.05 * d), (e, .98 * d), (e, 0)], 14, fin)) if rondelle else q


def creneaux(plat, h, r, fin="cadmium_jaune", n=6, e=None):
    """ecrou crenele : six pans chanfreine surmonte de six merlons"""
    e = e or .30 * h; q = six_pans(plat, h - e, trou=r, fin=fin, n_trou=12)
    for k in range(n):
        a = 360 * k / n; C = [polaire(r, a - 19), polaire(plat * .47, a - 21), polaire(plat * .47, a), polaire(plat * .47, a + 21), polaire(r, a + 19), polaire(r, a)]; q = q + bloc(C, h - e - .02, h, .02, fin)
    return q


def goup(r, l, fin="inox", d=.04):
    """goupille fendue : anneau d'un cote, branches repliees de l'autre ; axe X"""
    return balaye(coude([(-r - .11, .05, 0), (-r - .16, 0, 0), (-r - .11, -.05, 0), (-r + .02, 0, 0), (r + .05, 0, 0), (r + .09, .02, l)], .05, 40), d / 2, 5, fin, bouts=True)


def bague(p, t, r, l, fin, n=14, ep=.03, ch=.012):
    """bague ou bande serree sur un tuyau, centree en p"""
    return revolution([(-l / 2, r * .96), (-l / 2, r + ep - ch), (-l / 2 + ch, r + ep), (l / 2 - ch, r + ep), (l / 2, r + ep - ch), (l / 2, r * .96)], n, fin).T(repere(p, t))


def valve(fin="anodise_noir"):
    """valve de gonflage : embase six pans noire, corps, bouchon jaune ; axe z, base en 0"""
    return revolution([(-.05, 0), (-.05, .36), (.06, .36), (.09, .33), (.09, 0)], 20, "noir_satin") + six_pans(.60, .26, fin=fin, z0=.08) + revolution([(.33, 0), (.33, .25), (.36, .27), (.50, .27), (.53, .24), (.53, 0)], 18, fin) \
        + six_pans(.40, .17, fin=fin, z0=.52) + revolution([(.68, 0), (.68, .115), (.80, .115), (.80, 0)], 12, "acier_usine") + revolution([(.78, 0), (.78, .15), (.81, .165), (1.06, .165), (1.12, .13), (1.14, 0)], 14, "jaune_vif", seuil=40)


def graisseur(fin="acier_usine"):
    return six_pans(.25, .10, fin=fin) + revolution([(.09, 0), (.09, .085), (.15, .07), (.19, .075), (.225, .05), (.235, 0)], 10, fin, seuil=50)

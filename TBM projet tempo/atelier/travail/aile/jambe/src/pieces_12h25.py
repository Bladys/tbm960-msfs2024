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


# ================================================================== 4. pieces du groupe JAMBE
def p_fut(): return forge(champ_fut, (-2.6, 0, -3.6), (3.7, 18.5, 15.6), "JAMBE_FUT", 9600)


def p_tourillons():
    M1 = repere(paxe(D_TETE[1]), AXE, UY); M2 = repere(paxe(-3.46), -AXE, UY); a = D["rotule_av"] / 2; b = D["rotule_ar"] / 2; e = float((paxe(16.12) - paxe(D_TETE[1])) @ AXE); g = float((paxe(-3.46) - paxe(-4.80)) @ AXE)
    q = revolution([(-1.9, 0), (-1.9, .80 * a), (-.10, .80 * a), (-.10, .98), (.05, .98), (.08, .95), (.08, a + .10), (.14, a + .04), (.18, a), (e - .10, a), (e, a - .10), (e, .22), (e - .30, .22), (e - .30, 0)], 28, "acier_usine").T(M1)
    q = q + revolution([(-.10, 0), (-.10, .74), (.03, .74), (.06, .71), (.46, b + .05), (.52, b), (g - .10, b), (g, b - .10), (g, .26), (g - .35, .26), (g - .35, 0)], 28, "acier_usine").T(M2)
    # derriere la tete : ecrou freine dans son lamage
    M3 = repere(paxe(D_TETE[0] + .24), -AXE, UY); q = q + revolution([(0, .30), (0, .72), (.05, .72), (.07, .70), (.07, .30)], 24, "inox", ferme=True).T(M3) + creneaux(1.02, .42, .32, "cadmium_jaune").T(M3 @ tra(0, 0, .05))
    return q + revolution([(-.05, 0), (-.05, .31), (.50, .31), (.54, .27), (.54, .14), (.36, .14), (.36, 0)], 16, "acier_usine").T(M3) + goup(.52, .16).T(M3 @ tra(0, 0, .41))


def p_racleur():
    return rh([(-.035, RC + .012), (-.035, 1.64), (-.015, 1.69), (.10, 1.69), (.10, RC + .012)], 44, "joint_noir", ferme=True) + rh([(.09, RC + .05), (.09, 1.70), (.36, 1.70), (.36, RC + .05)], 44, "acier_usine", ferme=True)


def p_vis_fut():
    """vis laiton de l'ame et graisseur de la patte du compas"""
    M = repere(P(mil(3.72) - .09, 3.48, 3.72), (-1, 0, 0), UY); q = revolution([(0, 0), (0, .215), (.10, .215), (.13, .19), (.13, .105), (.06, .105), (.06, 0)], 16, "bronze").T(M)
    M = repere(P(0, H0[1], H0[2] + .595), UZ, UY); return q + revolution([(-.06, 0), (-.06, .19), (.012, .19), (.025, .175), (.025, .13), (.005, .12), (.005, .07), (.045, .055), (.06, .03), (.06, 0)], 18, "inox").T(M)


def ovale(a, b, n=18): return [(a * math.cos(t), b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def p_bouchons():
    """bouchon de caoutchouc noir pose sur la patte du compas superieur"""
    M = repere(P(-.28, H0[1] + .56, H0[2] - .30), norme(P(0, .96, .28)), UX); return bloc(ovale(.45, .27), -.10, .11, .05, "caoutchouc_noir").T(M) + revolution([(.10, 0), (.10, .13), (.17, .12), (.20, .07), (.20, 0)], 12, "caoutchouc_noir").T(M)


def axe_compas(C):
    """axe creux d'un pied de compas, dans la patte, et ses deux rondelles noires"""
    y, z = C[1], C[2]; q = rx([(-2.30, .275), (-2.30, .37), (-2.28, .39), (2.31, .39), (2.31, .20), (-1.55, .20), (-1.55, .275)], y, z, 24, "acier_usine", ferme=True) + rx([(-1.62, 0), (-1.62, .30), (-1.58, .30), (-1.58, 0)], y, z, 12, "acier_sombre")
    for s in (-1, 1): q = q + rx([(s * 1.215, .42), (s * 1.215, .665), (s * 1.24, .665), (s * 1.24, .42)][::s], y, z, 32, "noir_satin", ferme=True)
    return q


def bloc_dore(C, u0, u1, h2, d2, trou=None):
    """bloc usine cadmie au bout exterieur d'un axe de compas ; trou = (u, h, rayon) perce le long de d"""
    y, z = C[1], C[2]; M = repere((0, y, z), UZ, UX); c = adouci([(u0, -h2), (u1, -h2), (u1, h2), (u0, h2)], .07, 45); t = [[(trou[0] + trou[2] * math.cos(a), trou[1] + trou[2] * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]] if trou else ()
    return bloc(c, -d2, d2, .035, "cadmium_jaune", bas=.035, trous=t).T(M) + rx([(2.268, 0), (2.268, .45), (2.285, .47), (u0 + .03, .47), (u0 + .03, 0)], y, z, 24, "inox")


def p_axe_haut(): return axe_compas(H0)
def p_bloc_haut(): return bloc_dore(P(0, BF[1], BF[2]), 2.32, BF[0] + .40, .34, .29, (BF[0], 0, D["bielle"] / 2 + .005))


ZC, YC = H0[2] + math.cos(math.radians(148)) * 1.56, H0[1] + math.sin(math.radians(148)) * 1.56 + .235                    # sommet du doigt du levier du compas, amortisseur detendu


def p_contacteur():
    """boitier trapezoidal, embase a quatre vis noires"""
    c = adouci([(2.40, 4.24), (3.42, 4.18), (3.46, 3.30), (2.98, 2.92), (2.40, 2.78)], [.08, .10, .16, .18, .08], 30); q = bloc(c, ZC - .50, ZC + .50, .06, "gris_boitier", bas=.06).T(PUH) + bloc(rentre(c, .13), ZC + .47, ZC + .545, .025, "gris_boitier").T(PUH)
    for u, h in ((2.60, 4.06), (3.26, 4.01), (3.28, 3.38), (2.60, 2.97)): q = q + chc(.085, "visserie", 10).T(repere((u, h, ZC + .525), UZ, UX))
    q = q + bloc(adouci([(-1.02, 1.98), (.62, 1.98), (.9, 2.75), (ZC + .45, 2.85), (ZC + .45, 4.10), (-1.02, 4.10)], [.16, .2, .3, .05, .05, .16], 30), -.10, .025, .025, "gris_boitier").T(repere((2.325, 0, 0), (-1, 0, 0), UZ))
    q = q + bloc(adouci([(-1.06, 1.94), (.65, 1.94), (.93, 2.71), (1.60, 2.79), (1.60, 4.14), (-1.06, 4.14)], [.18, .2, .3, .05, .05, .18], 30), -.02, .06, .01, "joint_noir").T(repere((2.325, 0, 0), (-1, 0, 0), UZ))
    for d, h in ((-.76, 2.24), (-.76, 3.84), (.34, 2.24), (.34, 3.84)): q = q + vis6(.21, "anodise_noir").T(repere((2.415, h, d), UX, UY))
    return q


def p_poussoir():
    M = repere((3.10, YC + .018, ZC), UY, UX); l = 3.02 - YC - .018
    q = revolution([(0, 0), (0, .10), (.03, .13), (.15, .13), (.15, .09), (l * .5, .09), (l * .5, 0)], 14, "acier_usine").T(M) + revolution([(l * .30, 0), (l * .30, .15), (l * .40, .21), (l * .48, .15), (l * .58, .23), (l * .66, .17), (l * .76, .26), (l, .26), (l, 0)], 16, "caoutchouc_noir").T(M)
    return q + revolution([(0, 0), (0, .27), (.16, .27), (.16, .22), (.24, .22), (.24, .28), (.42, .28), (.46, .24), (.46, 0)], 16, "inox").T(repere((3.10, 4.17, ZC), UY, UX))


C1 = [(-.62, 16.05, 3.25), (-.62, 15.2, 3.30), (-.45, 14.0, 3.28), (.02, 12.4, 3.14), (.16, 10.9, 3.08), (.22, 9.5, 3.22), (.70, 8.78, 3.62), (1.36, 8.05, 3.72), (1.66, 6.9, 3.42), (1.66, 5.6, 3.16), (1.64, 4.3, 3.24), (1.65, 3.35, 3.55), tuple(MV.DEPART + norme(MV.T_DEPART) * .06)]
C2 = [(1.62, 8.05, 3.30), (1.86, 7.45, 3.00), (2.42, 6.88, 2.60), (2.94, 6.20, 2.28), (3.10, 5.40, ZC + .008), (3.10, 4.60, ZC)]


def p_conduit():
    """conduit annele du frein : devant le fut, dans la fenetre des bras, puis par-dessus le bras diagonal vers l'exterieur"""
    q = annelee(C1, .245, .30, .045, 10, "tuyau_annele", .35); A, t = np.array(C1[0]), norme(np.array(C1[0]) - np.array(C1[1]))
    return q + revolution([(-.35, 0), (-.35, .30), (-.02, .30), (.0, .28), (0, .22), (.20, .22), (.20, .30), (.46, .30), (.48, .28), (.48, .15), (.72, .15), (.72, 0)], 12, "inox").T(repere(A, t))


def p_conduit_elec(): return balaye(souple(C2, .45), .175, 10, "gaine_noire")


def p_colliers():
    """cale bleu clair, colliers noirs du conduit"""
    A = MV.DEPART - norme(MV.T_DEPART) * .32; t = norme(MV.T_DEPART); q = bloc(rect(.74, .72, .07), -.24, .24, .03, "nylon_bleu", bas=.03).T(repere(P(.98, 2.95, 3.72), UZ, UX))
    q = q + bague(A, t, .25, .30, "nylon_bleu", 16, .10, .02) + bague(A, t, .335, .13, "noir_satin", 16, .045) + boite((-.13, .13), (-.09, .09), (-.10, .10), "noir_satin", .03).T(repere(A + P(.10, .33, .30), t, UX))
    P1 = souple(C1, .3); i = int(np.argmin(np.abs(P1[:, 1] - 8.55))); a, b = P1[i], norme(P1[i + 1] - P1[i - 1]); q = q + bague(a, b, .245, .24, "noir_satin", 14, .05) + bague(a, b, .28, .10, "inox", 14, .035)
    q = q + boite((-.055, .055), (-.26, .26), (-.10, .10), "inox", .02).T(repere(a + P(.02, -.36, .16), UX, UY)) + vis6(.17, "cadmium_jaune").T(repere(a + P(.065, -.50, .16), UX, UY))
    for h in (5.05, 7.25): i = int(np.argmin(np.abs(P1[:, 1] - h))); q = q + bague(P1[i], norme(P1[i + 1] - P1[i - 1]), .245, .16, "noir_satin", 14, .035)
    return q


def p_flexible():
    Q = MV.courbe(0.0); L_ = longueur(Q); s = np.linspace(0, L_[-1], 2 * MV.N_OS - 1); return balaye(np.stack([np.interp(s, L_, Q[:, i]) for i in range(3)], 1), .245, 12, "flexible_noir", bouts=True, lg=8.0)


def p_valve_haut(): return valve().T(repere(P(mil(1.9) * .5, 17.72, 3.735), UZ, UX))


def p_plaque_rivets():
    M = repere(P(mil(13.02) + .305, 12.98, 13.02), UX, UZ); q = bloc(rect(1.22, .64, .05), 0, .042, .008, "plaque_alu").T(M)
    for a in (-1, 1):
        for b in (-1, 1): q = q + revolution([(.02, 0), (.02, .05), (.055, .042), (.065, .02), (.065, 0)], 8, "alu_brosse", seuil=60).T(M @ tra(a * .54, b * .25, 0))
    return q


def p_boulon_verin():
    """boulon creux de l'oeil de tige : tete devant le bossage, rondelle grise, ecrou crenele dore, goupille ; z local vers l'arriere, origine au centre de l'oeil"""
    M = repere(VT, (0, 0, -1), UY); r = D["verin"] / 2; z0 = VT[2] - .46
    q = revolution([(z0 - .34, 0), (z0 - .34, .20), (z0 - .50, .20), (z0 - .50, .50), (z0 - .47, .53), (z0 - .10, .53), (z0 - .08, .66), (z0 + .03, .66), (z0 + .03, r), (1.03, r), (1.07, r - .04), (1.07, .17), (.60, .17), (.60, 0)], 24, "acier_usine", seuil=25).T(M)
    return q + revolution([(.535, r - .02), (.535, .72), (.55, .735), (.585, .735), (.60, .72), (.60, r - .02)], 28, "inox", ferme=True).T(M) + creneaux(1.06, .40, r - .01, "cadmium_jaune", e=.15).T(M @ tra(0, 0, .59)) + goup(.50, .14).T(M @ tra(0, 0, .90) @ rot("Z", 30))


# ================================================================== 5. pieces du groupe COULISSE
def p_chrome(): return rh([(HE + 12.40, 0), (HE + 12.40, RC - .02), (HE + 12.42, RC), (9.97, RC), (9.97, 0)], 48, "chrome")


def p_piston():
    """tete du tube coulissant, vue par l'ouverture du haut du fut [P] N101NX, C-GOWX : 10 a 11,5 in au-dessus du bas du fut, jambe detendue"""
    return rh([(9.94, 0), (9.94, 1.40), (9.97, 1.43), (9.97, 1.82), (10.02, 1.88), (10.12, 1.88), (10.14, 1.84), (10.19, 1.84), (10.21, 1.88), (11.24, 1.88), (11.26, 1.84), (11.31, 1.84), (11.33, 1.88), (11.42, 1.88), (11.48, 1.82), (11.48, 1.20), (10.60, 1.14), (10.60, 0)], 44, "train_blanc")


def p_fourche(): return forge(champ_fourche, (-2.7, -2.0, -2.6), (5.0, 13.0, 4.0), "JAMBE_FOURCHE", 5400, M=ME)


def p_essieu():
    r, f = G.D_ESSIEU["roulement"] / 2, G.D_ESSIEU["frein"] / 2
    q = rx([(4.60, 0), (4.60, .77), (4.765, .77), (4.785, .75), (4.785, .64), (4.76, .62), (4.76, .16), (4.70, .16), (4.70, 0)], 0, 0, 36, "acier_usine", seuil=25) + rx([(3.36, .40), (3.36, 1.02), (3.45, 1.02), (3.45, .40)], 0, 0, 36, "acier_usine", ferme=True)
    filet = [(x, y) for k in range(6) for x, y in ((-1.86 - .085 * k, r - .01), (-1.90 - .085 * k, r - .055))]
    return q + rx([(3.44, 0), (3.44, f), (2.36, f), (2.30, r + .02), (2.28, r), (-1.72, r), (-1.74, r - .04), (-1.80, r - .04), (-1.82, r - .01)] + filet + [(-2.36, r - .055), (-2.38, r - .08), (-2.38, .44), (-1.30, .42), (-1.30, 0)], 0, 0, 32, "acier_usine", seuil=30)


def p_joint_collier(): return rh([(12.52, RC + .012), (12.52, 1.59), (12.885, 1.59), (12.915, 1.54), (12.915, RC + .06), (12.88, RC + .012)], 44, "joint_noir", ferme=True)


_az = lambda deg: P(math.cos(math.radians(deg)), 0, math.sin(math.radians(deg)))            # direction horizontale : 0 = exterieur, 90 = avant, 180 = fuselage, 270 = arriere
def p_valve_bas(): n = _az(222); return valve().T(repere(P(0, 11.35, 0) + n * 2.36, n, UY))


def p_bouchons_bas():
    M = repere(P(.05, 10.66, 2.72), norme(P(0, -.27, .96)), UX); C = ovale(.36, .30); q = bloc(C, -.06, .10, .05, "caoutchouc_noir").T(M) + bloc([(x * .55 - .14, y * .62) for x, y in C], .08, .24, .06, "caoutchouc_noir").T(M) + bloc([(x * .40 + .20, y * .5) for x, y in C], .08, .19, .05, "caoutchouc_noir").T(M)
    n = _az(238); M = repere(P(0, 10.52, 0) + n * 2.12, n, UY); return q + bloc([(x * 1.2, y * .95) for x, y in C], -.06, .16, .06, "caoutchouc_noir").T(M) + revolution([(.15, 0), (.15, .14), (.21, .12), (.21, 0)], 12, "caoutchouc_noir").T(M)


def p_axe_bas(): return axe_compas(B0)
def p_bloc_bas(): return bloc_dore(B0, 2.32, 3.04, .33, .29) + vis6(.24, "cadmium_jaune").T(repere(B0 + P(2.64, 0, .335), UZ, UX)) + creneaux(.44, .22, .10, "cadmium_jaune").T(repere(B0 + P(2.64, 0, -.27), (0, 0, -1), UX)) + revolution([(-.05, 0), (-.05, .115), (.27, .115), (.30, .08), (.30, 0)], 10, "acier_usine").T(repere(B0 + P(2.64, 0, -.27), (0, 0, -1), UX))


def p_pince():
    """collier P : bande de caoutchouc, feuillard, patte serree par le boulon du bloc dore"""
    A, t = MV.PINCE, norme(MV.T_PINCE); q = bague(A, t, .245, .46, "caoutchouc_noir", 18, .085, .025) + bague(A, t, .30, .24, "inox", 18, .06)
    z = B0[2] + .275; c = adouci([(2.40, B0[1] - .22), (2.86, B0[1] - .22), (3.30, A[1] - .28), (3.30, A[1] + .16), (2.98, A[1] + .16), (2.40, B0[1] + .22)], [.2, .2, .1, .05, .1, .2], 30); q = q + bloc(c, z, z + .075, .015, "inox").T(PUH)
    return q + boite((-.09, .09), (-.12, .12), (-.12, .12), "inox", .02).T(repere(A + P(.34, .06, .06), t, UX)) + vis6(.15, "visserie").T(repere(A + P(.34, .15, .11), norme(P(0, .8, .6)), UX))


def _chemin_fourche():
    e = lambda u, h, d: P(u, h + HE, d); R = loc(G.RACCORD_FREIN); t = norme(MV.T_PINCE); return np.array([MV.PINCE - t * .10, MV.PINCE + t * .35, e(3.62, 10.95, 3.02), e(3.80, 9.9, 2.72), e(3.98, 8.4, 2.60), e(4.06, 6.8, 2.66), e(4.09, 5.3, 3.02), e(4.09, 3.9, 3.62), R + P(0, 1.35, .06), R + P(0, .75, 0), R])


def p_flexible_bas():
    Q = souple(_chemin_fourche(), .42); L_ = longueur(Q); R = loc(G.RACCORD_FREIN); q = balaye(Q[L_ < L_[-1] - .95], .225, 12, "flexible_noir", lg=8.0)
    return q + revolution([(1.10, 0), (1.10, .255), (1.06, .275), (.52, .275), (.49, .24), (.49, .19), (.38, .19), (.38, 0)][::-1], 16, "inox").T(repere(R, UY, UX)) + six_pans(.50, .40, trou=.12, fin="inox", z0=.012, deux_faces=True).T(repere(R, UY, UX))


def p_bagues():
    Q = souple(_chemin_fourche(), .2); q = Piece()
    for h, fin, l in ((5.75, "silicone_bleu", .30), (5.40, "jaune_vif", .26)): i = int(np.argmin(np.abs(Q[:, 1] - (h + HE)))); q = q + bague(Q[i], norme(Q[i + 1] - Q[i - 1]), .225, l, fin, 14, .02, .006)
    i = int(np.argmin(np.abs(Q[:, 1] - (8.9 + HE)))); A, t = Q[i], norme(Q[i + 1] - Q[i - 1]); return q + bague(A, t, .225, .22, "noir_satin", 14, .045) + boite((-.05, .05), (-.24, .24), (-.09, .09), "noir_satin", .02).T(repere(A + P(0, 0, -.40), UX, UZ))


# ================================================================== 6. compas : pieces
def p_compas_h(): return forge(champ_compas_h, (-3.4, -1.7, -.8), (2.3, 5.95, 1.8), "JAMBE_COMPAS_HAUT", 3900, M=MCH, dep=(_compas, _levier))
def p_compas_b(): return forge(champ_compas_b, (-2.3, -.8, -.8), (2.3, 5.95, .8), "JAMBE_COMPAS_BAS", 2700, M=MCB, dep=(_compas,))


def bagues_pied(M):
    """bagues a collerette des deux pieds, repere du compas"""
    q = Piece()
    for s in (-1, 1): q = q + revolution([(1.27, .40), (1.27, .468), (2.17, .468), (2.17, .565), (2.215, .58), (2.245, .58), (2.255, .565), (2.255, .40)], 28, "acier_sombre", ferme=True).T(repere(O, (s, 0, 0), UY))
    return q.T(M)


def vis_toile(M): return revolution([(0, 0), (0, .145), (.10, .145), (.125, .12), (.125, .06), (.07, .06), (.07, 0)], 12, "bronze").T(M @ repere((-.08, 3.72, -.05), UZ, UY))


def p_bagues_h():
    """bagues des pieds, vis laiton de la toile, fil de masse du compas superieur (vers le bout fuselage du sommet)"""
    f = [(1.72, .62, -.30), (1.45, 1.35, -.42), (.95, 2.6, -.62), (.62, 3.75, -.55), (.86, 4.72, -.36), (.88, 5.02, -.42)]; return bagues_pied(MCH) + vis_toile(MCH) + balaye(souple(f, .55), .03, 5, "gaine_noire").T(MCH) + bloc(rect(.24, .20, .06), -.05, .03, .008, "inox").T(MCH @ repere((1.72, .55, -.30), (0, 0, -1), UX))


def p_bagues_b(): return bagues_pied(MCB) + vis_toile(MCB)


def p_sommet():
    """empilage du sommet, le long de u : bague acier percee, bague sombre entre les oreilles, bague acier, chapeau ; boulon"""
    M = MJ @ repere(S0, UX, UY); q = revolution([(-1.00, .16), (-1.00, .42), (-.98, .46), (-.80, .46), (-.80, .52), (-.715, .52), (-.715, .27), (-.90, .27), (-.90, .16)], 28, "acier_usine", ferme=True, seuil=25).T(M) + revolution([(-.94, 0), (-.94, .18), (-.88, .18), (-.88, 0)], 12, "acier_sombre").T(M)
    q = q + revolution([(-.155, .37), (-.155, .62), (-.13, .64), (-.06, .64), (-.05, .605), (.05, .605), (.06, .64), (.13, .64), (.155, .62), (.155, .37)], 32, "acier_sombre", ferme=True, seuil=25).T(M)
    q = q + revolution([(.715, .27), (.715, .52), (.73, .54), (.82, .54), (.84, .50), (.92, .50), (.92, .27)], 28, "inox", ferme=True, seuil=25).T(M) + revolution([(.89, 0), (.89, .47), (1.12, .475), (1.30, .43), (1.46, .33), (1.56, .20), (1.60, .08), (1.60, 0)], 24, "acier_usine", seuil=40).T(M)
    return q + revolution([(-.90, 0), (-.90, .30), (.93, .30), (.93, 0)], 12, "acier_usine").T(M)


# ================================================================== 7. verin de train (repere : z le long de l'axe depuis l'oeil fixe, x vers le haut, y vers l'avant ; longueurs mesurees sur la vue de profil AVEX, verin rentre de 19,33 in)
ZV = (G.VERIN_TIGE0 - G.VERIN_FIXE) / np.linalg.norm(G.VERIN_TIGE0 - G.VERIN_FIXE); MV_ = repere(G.VERIN_FIXE, ZV, UY); LV = float(np.linalg.norm(G.VERIN_TIGE0 - G.VERIN_FIXE)); LR = 19.33
PZX = np.array([[0, 1.0, 0, 0], [0, 0, 1.0, 0], [1.0, 0, 0, 0], [0, 0, 0, 1.0]])           # contour (z, x) extrude suivant y
PZY = np.array([[0, 0, 1.0, 0], [0, -1.0, 0, 0], [1.0, 0, 0, 0], [0, 0, 0, 1.0]])          # contour (z, -y) extrude suivant x
RI = .56                                                                                  # passage interieur de la tige


def rz(profil, n, fin, **k): return revolution(profil, n, fin, **k).T(MV_)
def coq(profil, n, fin, **k): return rz([(profil[0][0], RI)] + list(profil) + [(profil[-1][0], RI)], n, fin, ferme=True, **k)
def xv(x, y, z, d, h=UX): return MV_ @ repere((x, y, z), d, h)
def tv(L_): return [(MV_ @ np.r_[np.array(p, float), 1])[:3] for p in L_]


def oeil(C, r, demi, zc, fin):
    """plaque d'oeil percee, contour (z, x)"""
    return bloc(C, -demi, demi, .045, fin, bas=.045, trous=[[(zc + r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 32, endpoint=False)]]).T(MV_ @ PZX)


def arc(zc, R, a0, a1, n): return [(zc + R * math.cos(math.radians(t)), R * math.sin(math.radians(t))) for t in np.linspace(a0, a1, n)]


def rotule_(zc, R, r, demi):
    """rotule : bague exterieure sertie, noyau spherique perce"""
    M = MV_ @ tra(0, 0, zc) @ repere(O, UY, UX); q = revolution([(-demi - .010, R * .80), (-demi - .010, R - .03), (-demi + .02, R + .02), (demi - .02, R + .02), (demi + .010, R - .03), (demi + .010, R * .80), (demi - .06, R * .77), (-demi + .06, R * .77)], 32, "acier_usine", ferme=True).T(M)
    s = [(z, math.sqrt((R * .80) ** 2 - z * z * .75)) for z in np.linspace(-demi - .02, demi + .02, 7)]; return q + revolution([(-demi - .02, r)] + s + [(demi + .02, r)], 28, "inox_poli", ferme=True, seuil=50).T(M)


def p_verin_corps():
    """corps arriere (oeil fixe) et corps avant, nez de presse-etoupe, plages des boitiers"""
    g = "verin_gris"; t = 37.0 + math.degrees(math.acos(1.315 / math.hypot(1.46, 1.10))); q = oeil([(1.46, -1.10), (1.46, 1.10)] + arc(0, 1.315, t, 360 - t, 34), .80, .50, 0, g)
    q = q + coq([(1.36, 1.05), (1.36, 1.10), (1.40, 1.14), (4.44, 1.14), (4.46, 1.12), (4.50, 1.12), (4.52, 1.135), (5.50, 1.135), (5.53, 1.10)], 44, g) + rz([(1.30, 0), (1.30, .98), (1.44, .98), (1.44, 0)], 16, g)
    q = q + coq([(12.80, 1.08), (12.80, 1.13), (12.86, 1.16), (12.95, 1.185), (15.82, 1.185), (15.90, 1.10)], 44, g) + coq([(15.80, .80), (16.62, .80), (16.76, .70), (16.80, .60)], 36, g)
    for a in (60, 180, 300): q = q + bloc([(15.86, .70), (16.62, .70), (16.62, .84), (16.50, .92), (16.05, 1.12), (15.86, 1.12)], -.12, .12, .03, g, bas=.03).T(MV_ @ rot("Z", a) @ PZX)      # goussets du nez
    for z, l in ((3.18, 1.45), (14.10, 1.35)): q = q + bloc([(z - l / 2 - .14, .70), (z + l / 2 + .14, .70), (z + l / 2, 1.18), (z + l / 2, 1.26), (z - l / 2, 1.26), (z - l / 2, 1.18)], -.52, .52, .05, g, bas=.05).T(MV_ @ PZX)      # plages des boitiers
    return q


def p_verin_tube(): return coq([(5.95, .86), (5.98, .88), (11.42, .88), (11.45, .86)], 44, "verin_bronze")


def p_verin_bagues():
    """bride six pans, bagues claires, fil frein"""
    q = six_pans(2.30, .46, trou=.70, fin="alu_brosse", deux_faces=True, n_trou=24).T(MV_ @ tra(0, 0, 5.56)) + coq([(5.42, 1.09), (5.45, 1.165), (5.55, 1.165), (5.59, 1.10)], 40, "alu_brosse")
    q = q + coq([(11.34, .94), (11.34, 1.06), (11.38, 1.10), (11.62, 1.10), (11.64, 1.06), (11.69, 1.06), (11.71, 1.115), (12.78, 1.115), (12.83, 1.06)], 44, "alu_brosse")
    return q + rz([(11.665 + .03 * math.sin(t), 1.075 + .03 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 6, endpoint=False)], 40, "inox", ferme=True)


def p_verin_contacts():
    """boitiers des contacts : train rentre (arriere, couche) et train verrouille sorti (avant, a tourelle)"""
    b = "gris_boitier"; q = Piece()
    for z, l in ((3.18, 1.45), (14.10, 1.35)):
        q = q + bloc([(a + z, c) for a, c in rect(l + .02, 1.06, .10)], 1.235, 1.37, .025, b).T(MV_ @ PZY)
        for a in (-1, 1):
            for c in (-1, 1): q = q + revolution([(0, 0), (0, .125), (.10, .125), (.125, .10), (.125, .05), (.07, .05), (.07, 0)], 12, "bronze").T(xv(1.35, c * .40, z + a * (l / 2 - .13), UX, UY))
    # boitier arriere : bloc couche, sortie de cable vers l'avant
    q = q + bloc(rect(1.02, .62, .10), 0, .42, .06, b).T(xv(1.34, 0, 3.12, UX, UZ)) + revolution([(-.05, 0), (-.05, .20), (.10, .20), (.10, .235), (.24, .235), (.24, .17), (.52, .17), (.52, 0)], 16, "inox").T(xv(1.56, 0, 3.62, UZ))
    # boitier avant : fonderie, tourelle verticale a vis fendue, connecteur vertical a bague noire [P] photo Daher e
    q = q + bloc(adouci([(-.56, -.34), (.30, -.34), (.52, -.16), (.52, .16), (.30, .34), (-.56, .34)], .10, 30), 0, .56, .07, b).T(xv(1.34, 0, 14.12, UX, UZ))
    q = q + revolution([(.45, 0), (.45, .27), (.86, .25), (.88, .23), (.89, .235), (.905, .255), (1.02, .255), (1.05, .225), (1.05, 0)], 20, b, seuil=25).T(xv(1.36, 0, 14.38, UX, UZ)) + boite((-.20, .20), (-.022, .022), (1.03, 1.062), "acier_sombre").T(xv(1.36, 0, 14.38, UX, UZ) @ rot("Z", 25))
    return q + revolution([(-.05, 0), (-.05, .19), (.14, .19), (.14, .245), (.30, .25), (.30, 0)], 16, "inox").T(xv(1.88, 0, 13.74, UX, UZ)) + revolution([(.27, 0), (.27, .27), (.31, .29), (.56, .29), (.60, .27), (.60, 0)], 16, "noir_satin").T(xv(1.88, 0, 13.74, UX, UZ)) + revolution([(.55, 0), (.55, .165), (.98, .165), (1.02, .13), (1.02, 0)], 14, "bronze").T(xv(1.88, 0, 13.74, UX, UZ))


def p_verin_bouchons():
    q = Piece()
    for z, a in ((2.18, 26), (15.32, 14), (15.05, 188)): q = q + revolution([(1.06, 0), (1.06, .21), (1.215, .21), (1.235, .17), (1.30, .17), (1.33, .13), (1.33, .07), (1.27, .07), (1.27, 0)], 14, "noir_satin").T(MV_ @ tra(0, 0, z) @ rot("Z", a) @ repere(O, UX, UY))
    return q


YH = -.80                                                                                 # les flexibles hydrauliques courent en haut et vers l'arriere du verin
def p_verin_valve():
    """bloc de la valve selectrice, bossage et coude de l'orifice avant, raccords"""
    q = bloc(rect(1.16, 1.02, .09), 0, 1.24, .07, "alu_brosse").T(xv(.92, -.52, 1.98, UX, UZ)) + chc(.30, "visserie", 14).T(xv(1.72, -.52, 1.42, (0, 0, -1)))
    for y, z in ((-.18, 2.42), (-.86, 2.42), (-.18, 1.54), (-.86, 1.54)): q = q + chc(.15, "visserie", 10).T(xv(2.14, y, z, UX))
    q = q + raccord(.16, "inox").T(xv(1.50, YH, 2.52, UZ)) + revolution([(-.4, 0), (-.4, .27), (.02, .27), (.04, .25), (.04, 0)], 18, "verin_gris").T(xv(1.12, YH, 13.32, UX)) + raccord(.16, "inox").T(xv(1.13, YH, 13.32, UX))
    return q + tuyau(tv([(1.60, YH, 13.32), (2.02, YH, 13.32), (2.02, YH, 12.72)]), .13, .30, 10, "inox") + raccord(.16, "inox").T(xv(2.02, YH, 12.86, (0, 0, -1))) + raccord(.16, "inox").T(xv(2.13, -.44, 1.98, UX)) + tuyau(tv([(2.55, -.44, 1.98), (2.96, -.44, 1.98), (2.96, -.44, 1.40)]), .13, .30, 10, "inox") + raccord(.16, "inox").T(xv(2.96, -.44, 1.52, (0, 0, -1)))


def p_verin_flexibles():
    """flexibles hydrauliques : de l'orifice avant au bloc arriere, puis vers la structure au-dessus de l'oeil fixe ; bagues jaune et bleue"""
    A = souple(tv([(2.02, YH, 12.40), (1.98, YH - .02, 11.6), (1.62, YH - .06, 10.2), (1.36, YH - .10, 8.4), (1.36, YH - .10, 6.4), (1.48, YH - .04, 4.6), (1.50, YH, 3.02)]), .6); B = souple(tv([(2.96, -.44, 1.05), (2.96, -.44, .4), (2.86, -.44, -.6), (2.74, -.44, -1.35)]), .5); q = balaye(A, .17, 10, "flexible_noir", bouts=True) + balaye(B, .17, 10, "flexible_noir", bouts=True)
    for Q, s in ((A, 1), (B, 1)): L_ = longueur(Q); p, t = au_long(Q, .62); q = q + bague(p, t, .17, .16, "silicone_bleu", 12, .018, .005); p, t = au_long(Q, .44); q = q + bague(p, t, .17, .16, "jaune_vif", 12, .018, .005)
    return q + raccord(.17, "inox").T(repere(B[-1], B[-1] - B[-2], UY))


def p_verin_faisceau():
    """faisceau des contacts : gaines noires, connecteur multibroche et sa bague rouge, fil gaine en spirale"""
    q = balaye(souple(tv([(2.86, 0, 13.74), (3.08, .02, 13.62), (3.10, .06, 13.20), (2.60, .14, 12.3), (1.95, .20, 11.4), (1.42, .24, 10.4), (1.22, .24, 9.4)]), .45), .125, 9, "gaine_noire") + balaye(souple(tv([(1.56, 0, 4.05), (1.54, .06, 4.7), (1.36, .22, 5.6), (1.20, .30, 6.8), (1.20, .26, 7.6)]), .5), .125, 9, "gaine_noire")
    q = q + balaye(souple(tv([(1.24, .20, 9.6), (1.27, .22, 8.2), (1.22, .24, 7.0), (1.40, .34, 5.8), (1.72, .46, 4.8), (2.06, .52, 4.0), (2.42, .42, 3.0), (2.62, .22, 2.0), (2.78, .10, 1.0), (3.05, .06, .20)]), .55), .22, 10, "gaine_noire")
    q = q + connecteur(.26, .95, "soute_kaki", "gaine_noire", 14, .5).T(xv(1.12, .82, 8.35, UZ)) + revolution([(-.36, 0), (-.36, .20), (-.30, .235), (.02, .235), (.02, 0)], 14, "manchon_rouge").T(xv(1.12, .82, 8.35, UZ))
    q = q + balaye(souple(tv([(1.12, .82, 9.75), (1.16, .74, 10.3), (1.38, .42, 10.9)]), .4), .11, 8, "gaine_noire") + balaye(souple(tv([(1.12, .82, 8.02), (1.16, .70, 7.4), (1.22, .40, 6.8)]), .4), .11, 8, "gaine_noire")
    h = [((.925 if 5.9 < z < 11.3 else 1.19) * math.cos(a), (.925 if 5.9 < z < 11.3 else 1.19) * math.sin(a), z) for z, a in ((4.2 + 8.2 * k / 34, math.radians(200 + 360 * 2.3 * k / 34)) for k in range(35))]
    return q + balaye(np.array(tv(h)), .040, 5, "plastique_blanc")


def p_verin_ligatures():
    """ligatures blanches"""
    q = Piece(); T_ = lambda p: tv([p])[0]
    for z, r, a in ((5.02, 1.135, 200), (6.50, .88, 25), (8.05, .88, 160), (10.55, .88, 30), (12.25, 1.115, 205)): q = q + ligature((0, 0, 0), (0, 0, 1), r, (math.cos(math.radians(a)), math.sin(math.radians(a)), 0), "plastique_blanc", .16, .035).T(MV_ @ tra(0, 0, z))
    for a, b in (((1.24, .235, 7.4), (1.27, .22, 8.2)), ((1.72, .46, 4.8), (1.40, .34, 5.8)), ((2.42, .42, 3.0), (2.06, .52, 4.0)), ((2.62, .22, 2.0), (2.42, .42, 3.0))): q = q + ligature(T_(a), norme(T_(b) - T_(a)), .225, (.2, 1, .3), "plastique_blanc", .15, .03)
    return q


def p_verin_rotule_fixe(): return rotule_(0, .80, D["verin"] / 2 + .012, .50)


ZT = LV - (LR - 17.55)                                                                    # bout visible de la tige, contre l'ecrou dore
def p_verin_tige():
    z0 = 15.35; return rz([(z0, 0), (z0, RI - .04), (z0 + .5, RI - .04), (z0 + .52, .5025), (ZT - .16, .5025), (ZT - .14, .485), (ZT - .11, .485), (ZT - .09, .5025), (ZT - .02, .5025), (ZT, .4825), (ZT, 0)], 36, "chrome")


def p_verin_oeil_tige():
    """oeil de tige dore, filetage, contre-ecrou, rondelle frein a languette rabattue"""
    g = "or_verin"; a, R = 180 - 40, 1.13; p, b = arc(LV, R, a, a, 1)[0], (LV - 1.10, .46); t = lambda s: [((1 - k) ** 2 * p[0] + 2 * k * (1 - k) * (LV - .98) + k * k * b[0], s * ((1 - k) ** 2 * p[1] + 2 * k * (1 - k) * .50 + k * k * b[1])) for k in (.2, .4, .6, .8, 1)]
    q = oeil(arc(LV, R, -a, a, 36) + t(1) + t(-1)[::-1], .79, .50, LV, g) + rz([(ZT - .02, 0), (ZT - .02, .40), (ZT + .60, .40), (ZT + .63, .47), (ZT + .75, .47), (ZT + .75, 0)], 24, g)
    q = q + six_pans(1.20, .30, trou=.38, fin="cadmium_jaune", deux_faces=True, n_trou=12).T(MV_ @ tra(0, 0, ZT + .10) @ rot("Z", 30)) + rz([(ZT + .015, .38), (ZT + .015, .60), (ZT + .075, .60), (ZT + .075, .38)], 24, "inox", ferme=True)
    return q + boite((-.86, -.52), (-.17, .17), (ZT + .02, ZT + .07), "inox", .015).T(MV_) + boite((-.70, -.64), (-.15, .15), (ZT + .05, ZT + .36), "inox", .012).T(MV_)


def p_verin_rotule_tige(): return rotule_(LV, .79, D["verin"] / 2 + .012, .50)


# ================================================================== 8. liste
def pieces():
    L_ = []; I = np.eye(4)

    def a(nom, p, g, lib, ref, ecl, T=None, **k): L_.append(dict(p=p if hasattr(p, "data") else p.T(MJ if T is None else T), nom="JAMBE_" + nom, os_=g, libelle=lib, ref=ref, eclate=ecl, atlas="J", **k))
    a("FUT", p_fut(), "JAMBE", "Fût forgé de la jambe gauche, avec ses deux bras et ses tourillons", "[M] photo Daher b, C-GOWX redressée, AOPA de face ; [P] ouverture arrière du haut : C-GOWX et N101NX (non vérifiée sur un 960)", (0, 0, 0), densite=1.15)
    a("TOURILLONS", p_tourillons(), "JAMBE", "Tourillons avant et arrière : l'axe sur lequel la jambe pivote", "[M] diamètres des cotes ; [E] bouts et écrou", (0, 6, 4))
    a("RACLEUR", p_racleur(), "JAMBE", "Racleur et joint au pied du fût : ils essuient le tube chromé", "[P] photo Daher b", (0, -4, 0))
    a("VIS_FUT", p_vis_fut(), "JAMBE", "Vis laiton de l'âme et graisseur de la patte du compas", "[P] photo Daher b", (-4, 0, 0), niv=1)
    a("BOUCHON_HAUT", p_bouchons(), "JAMBE", "Bouchon de caoutchouc sur la patte du compas supérieur", "[P] photos Daher b et e", (0, 0, 5), niv=1)
    a("AXE_COMPAS_HAUT", p_axe_haut(), "JAMBE", "Axe creux du compas supérieur et ses rondelles", "[M] photo Daher b", (-7, 0, 6))
    a("BLOC_COMPAS_HAUT", p_bloc_haut(), "JAMBE", "Bloc cadmié au bout de l'axe : il porte la bielle de la porte de jambe", "[P] photo Daher e ; [M] position", (9, 0, 6))
    a("CONTACTEUR", p_contacteur(), "JAMBE", "Boîtier du contacteur avion au sol et son embase", "[M] AOPA de face ; [E] profondeur, forme arrière", (8, 0, 0))
    a("CONTACTEUR_POUSSOIR", p_poussoir(), "JAMBE", "Poussoir du contacteur, touché par le levier du compas quand l'amortisseur est détendu", "[P] photo Daher e ; [E] détail", (8, -2, 0), niv=1)
    a("CONDUIT_FREIN", p_conduit(), "JAMBE", "Conduit annelé du frein, fixé devant le fût", "[P] photo Daher b ; [E] trajet au-dessus de la fenêtre", (5, 3, 9))
    a("CONDUIT_CONTACTEUR", p_conduit_elec(), "JAMBE", "Conduit électrique du contacteur, qui passe par l'extérieur du fût", "[M] AOPA de face ; [E] profondeur", (11, 2, 4))
    a("COLLIERS_FUT", p_colliers(), "JAMBE", "Cale bleu clair et colliers des conduits", "[P] photos Daher b et e", (7, 0, 11))
    a("FLEXIBLE_FREIN", p_flexible(), "FLEXIBLE_FREIN", "Flexible de frein : boucle libre qui suit l'enfoncement de l'amortisseur", "[P] photos Daher b et e", (6, 0, 13), densite=1.1)
    a("VALVE_HAUT", p_valve_haut(), "JAMBE", "Valve de gonflage du haut du fût, bouchon jaune", "[P] C-GOWX, N101NX", (0, 2, 9), niv=2)
    a("PLAQUE_BRAS", p_plaque_rivets(), "JAMBE", "Plaque d'identification rivetée au sommet des bras", "[P] C-GOWX", (6, 0, 4), niv=1, densite=1.4)
    a("BOULON_VERIN", p_boulon_verin(), "JAMBE", "Boulon creux de l'œil de tige du vérin, écrou crénelé doré et goupille", "[P] photo AVEX arrière", (0, 0, -9))
    a("CHROME", p_chrome(), "COULISSE", "Tube coulissant chromé de l'amortisseur", "[M] diamètre 2,70 in, photo Daher b", (0, -9, 0))
    a("PISTON", p_piston(), "COULISSE", "Tête du tube coulissant, visible par l'ouverture arrière du fût", "[P] N101NX, C-GOWX ; [E] gorges", (0, 14, 0), densite=.7)
    a("FOURCHE", p_fourche(), "COULISSE", "Collier et demi-fourche extérieure qui portent la roue", "[M] cotes de la fourche, AOPA de face, photo Daher b", (0, -13, 0), densite=1.1)
    a("ESSIEU", p_essieu(), "COULISSE", "Essieu creux et son bout fileté, côté fuselage", "[M] diamètres Parker 40-489 ; [E] bout et alésage", (-12, -13, 0), ME)
    a("JOINT_COLLIER", p_joint_collier(), "COULISSE", "Joint noir entre le tube chromé et le collier", "[P] photo Daher b", (0, -11, 0), ME)
    a("VALVE_BAS", p_valve_bas(), "COULISSE", "Valve de gonflage du collier, bouchon jaune", "[P] photo AVEX arrière", (-6, -13, -5), ME, niv=2)
    a("BOUCHONS_BAS", p_bouchons_bas(), "COULISSE", "Bouchons de caoutchouc du collier", "[P] photos Daher b, AVEX arrière", (0, -15, 5), ME, niv=1)
    a("AXE_COMPAS_BAS", p_axe_bas(), "COULISSE", "Axe creux du compas inférieur et ses rondelles", "[M] photo Daher b", (-7, -13, 6))
    a("BLOC_COMPAS_BAS", p_bloc_bas(), "COULISSE", "Bloc cadmié au bout de l'axe bas : il porte le collier du flexible", "[P] photos Daher b et e", (9, -13, 6))
    a("COLLIER_FLEXIBLE", p_pince(), "COULISSE", "Collier à patte du flexible de frein", "[P] photos Daher b et e", (11, -13, 9))
    a("FLEXIBLE_FOURCHE", p_flexible_bas(), "COULISSE", "Flexible de frein le long de la fourche et son embout serti", "[P] photo Daher b", (8, -14, 9))
    a("BAGUES_FLEXIBLE", p_bagues(), "COULISSE", "Bagues bleue et jaune et bride du flexible", "[P] photo Daher b ; [E] bride", (8, -14, 9), niv=1)
    a("COMPAS_HAUT", p_compas_h(), "COMPAS_H", "Compas supérieur forgé, avec l'anneau guide du flexible et le levier du contacteur", "[M] photo Daher b ; [P] photo Daher e ; [E] levier", (0, 0, 9), densite=1.25)
    a("COMPAS_BAS", p_compas_b(), "COMPAS_B", "Compas inférieur forgé : il empêche la roue de tourner autour du tube", "[M] photo Daher b", (0, -10, 9), densite=1.25)
    a("BAGUES_HAUT", p_bagues_h(), "COMPAS_H", "Bagues des pieds, vis et fil de masse du compas supérieur", "[P] photo Daher b", (0, 0, 9), I, niv=1)
    a("BAGUES_BAS", p_bagues_b(), "COMPAS_B", "Bagues des pieds et vis du compas inférieur", "[P] photo Daher b", (0, -10, 9), I, niv=1)
    a("SOMMET_COMPAS", p_sommet(), "COMPAS_B", "Boulon du sommet des compas : bagues d'acier et chapeau", "[M] photo Daher b", (4, -5, 14), I)
    a("VERIN_CORPS", p_verin_corps(), "VERIN_CORPS", "Corps du vérin de train : il rentre la jambe et la verrouille sortie", "[M] vue de profil AVEX", (0, 0, -12), I)
    a("VERIN_TUBE", p_verin_tube(), "VERIN_CORPS", "Tube bronze du vérin de train", "[M] vue de profil AVEX", (0, 0, -12), I)
    a("VERIN_BAGUES", p_verin_bagues(), "VERIN_CORPS", "Bride à six pans et bagues d'assemblage du vérin", "[M] vue de profil AVEX", (0, 0, -12), I)
    a("VERIN_CONTACTS", p_verin_contacts(), "VERIN_CORPS", "Boîtiers des contacts : train verrouillé sorti, train rentré", "[P] AVEX, photo Daher e", (0, 4, -12), I)
    a("VERIN_BOUCHONS", p_verin_bouchons(), "VERIN_CORPS", "Orifices bouchonnés du vérin", "[P] AVEX", (0, 3, -12), I, niv=1)
    a("VERIN_VALVE", p_verin_valve(), "VERIN_CORPS", "Valve sélectrice et raccords hydrauliques du vérin", "[P] AVEX, N101NX ; [E] coudes", (0, 5, -15), I)
    a("VERIN_FLEXIBLES", p_verin_flexibles(), "VERIN_CORPS", "Flexibles hydrauliques du vérin", "[P] N101NX ; [E] trajet", (0, 7, -15), I)
    a("VERIN_FAISCEAU", p_verin_faisceau(), "VERIN_CORPS", "Faisceau électrique du vérin et son connecteur", "[P] AVEX, photo Daher e ; [E] trajet", (0, 6, -12), I)
    a("VERIN_LIGATURES", p_verin_ligatures(), "VERIN_CORPS", "Ligatures blanches du faisceau", "[P] AVEX", (0, 0, -12), I, niv=1)
    a("VERIN_ROTULE_FIXE", p_verin_rotule_fixe(), "VERIN_CORPS", "Rotule de l'œil fixe du vérin, sur le longeron arrière", "[M] AVEX", (0, 0, -8), I)
    a("VERIN_TIGE", p_verin_tige(), "VERIN_TIGE", "Tige chromée du vérin de train", "[M] AVEX", (0, 0, -12), I)
    a("VERIN_OEIL", p_verin_oeil_tige(), "VERIN_TIGE", "Œil de tige doré, contre-écrou et rondelle frein", "[M] AVEX", (0, 0, -12), I)
    a("VERIN_ROTULE_TIGE", p_verin_rotule_tige(), "VERIN_TIGE", "Rotule de l'œil de tige, sur le bossage du fût", "[M] AVEX", (0, 0, -15), I)
    return L_


# ================================================================== 9. etiquettes
def _d(nom, sur, o, n, x, l, h, libelle, ref, **k): return dict(nom=nom, sur=sur, o=tuple(float(v) for v in o), n=tuple(float(v) for v in n), x=tuple(float(v) for v in x), l=l, h=h, forme="rect", libelle=libelle, ref=ref, **k)


_np, _nc = P(-.9994, 0, .035), _az(257); _nv = lambda v: MV_[:3, :3] @ norme(np.array(v, float))
DECORS = [
    _d("placard_pression", "JAMBE_FUT", BASE + P(0, .98, 0) + _np * 2.22, _np, np.cross(UY, _np), 2.05, .80, "Placard : pression des pneus du train principal", "[P] photo Daher b"),
    _d("plaque_verin", "JAMBE_VERIN_CORPS", tv([(-.40, 1.07, 2.92)])[0], _nv((-.35, .94, 0)), _nv((0, 0, 1)), 2.55, 1.32, "Plaque du vérin de train Hydro Leduc", "[P] AVEX"),
    _d("plaque_collier", "JAMBE_FOURCHE", G.ESSIEU + P(0, 11.78, 0) + _nc * 2.17, _nc, np.cross(UY, _nc), 1.05, .70, "Plaque du tube coulissant, à bord noir", "[P] photo AVEX arrière"),
    _d("plaque_bras", "JAMBE_PLAQUE_BRAS", BASE + P(mil(13.02) + .347, 12.98, 13.02), UX, (0, 0, -1), 1.0, .54, "Plaque d'identification de la jambe", "[P] C-GOWX", plat="mediane"),
]

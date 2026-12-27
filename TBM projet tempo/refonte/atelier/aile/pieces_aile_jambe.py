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
_rev, _rect = revolution, rect


def rect(l, h, r=0.0, cx=0.0, cy=0.0, pas=45): return _rect(l, h, r, cx, cy, pas)                 # coins en deux facettes


def revolution(profil, n=24, fin="acier", **k):
    """nombre de facettes limite selon le plus grand rayon : 10 a .12 in, 14 a .5 in, 19 a 1.1 in, 24 a 2 in"""
    return _rev(profil, min(n, int(5.5 + 13.5 * math.sqrt(max(abs(q[1]) for q in profil)))), fin, **k)


def rond(profil, n, fin, **k): return _rev(profil, n, fin, **k)                          # grands ronds vus de pres : nombre de facettes impose


BASE = np.array([G.X_JAMBE, G.Y_BAS_FUT, G.A_JAMBE]); MJ = tra(*BASE); ME = tra(*G.ESSIEU); HE = float(G.ESSIEU[1] - G.Y_BAS_FUT)      # HE : hauteur de l'essieu dans le repere jambe (-20.6)
AXH = repere(O, UY, UX)                           # revolution autour de l'axe du fut : z local = h
PDH = repere(O, (-1, 0, 0), UZ)                   # contour (d, h) extrude suivant u (z local = -u)
PUH = repere(O, UZ, UX)                           # contour (u, h) extrude suivant d
D = G.D_AXES; RC = G.D_CHROME / 2; HF = float(G.Y_HAUT_FUT - G.Y_BAS_FUT)
loc = lambda P: np.asarray(P, float) - BASE
AV, AR, H0, B0, S0, VT, VF, BF = (loc(p) for p in (G.ROTULE_AV, G.ROTULE_AR, G.COMPAS_H0, G.COMPAS_B0, G.COMPAS_S0, G.VERIN_TIGE0, G.VERIN_FIXE, G.BIELLE_FUT0))
DU, DS = -.26, -.16                                # les compas, leurs axes et leurs pattes sont deportes vers le fuselage ; milieu de l'empilage du sommet [M] photo Daher b : joints noirs, bouts des pieds, graisseur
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


_CACHE = os.environ.get("CACHE_FONTE") or os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "travail", "aile", "integration", "train"))      # maillages deja calcules, seulement pour gagner du temps ; tout se refait sans eux


def _fondues(N, G_, V, F, ecart=.88):
    """fond les normales des coins d'un meme sommet quand elles different de moins de 28 degres, au prorata des aires : les conges de deux ou trois triangles ne montrent plus de facettes, une grande face plane reste plane, une arete vive reste vive"""
    S = F.ravel(); w = np.repeat(np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1), 3); o = np.argsort(S, kind="stable"); d = np.r_[0, np.nonzero(np.diff(S[o]))[0] + 1, len(o)]; I, J = [], []
    for a, b in zip(d[:-1], d[1:]): q = o[a:b]; I.append(np.repeat(q, b - a)); J.append(np.tile(q, b - a))
    I, J = np.concatenate(I), np.concatenate(J); ok = ((N[I] * N[J]).sum(1) > ecart) & ((G_[I] * G_[J]).sum(1) > .60); R_ = np.zeros_like(N); np.add.at(R_, I[ok], N[J[ok]] * w[J[ok], None]); R_ /= np.maximum(np.linalg.norm(R_, axis=1, keepdims=True), 1e-12); k = (R_ * G_).sum(1) < .55; R_[k] = N[k]; return R_


def _normales(ob, f, M):
    """normales des coins prolongees depuis l'interieur de chaque triangle : une grande face plane reste plane jusqu'a son arete, seuls les petits triangles des conges tournent"""
    me = ob.data; V = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", V); W = np.diag([IN, IN, IN, 1.0]) @ fd.VERS_BLENDER @ M; V = (V.reshape(-1, 3) - W[:3, 3]) @ np.linalg.inv(W[:3, :3]).T
    F = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", F); F = F.reshape(-1, 3); C = V[F].mean(1); lit = lambda Q: fd.gradient(f, fd._projette(f, Q.reshape(-1, 3), 1, .03))
    Nc = np.repeat(lit(C), 3, 0); N = 2 * lit((V[F] + C[:, None]) / 2) - Nc; G_ = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); G_ = np.repeat(G_ / np.maximum(np.linalg.norm(G_, axis=1, keepdims=True), 1e-12), 3, 0)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); k = (N * G_).sum(1) < .5; N[k] = G_[k]; N = _fondues(_fondues(N, G_, V, F), G_, V, F); me.normals_split_custom_set((N @ (W[:3, :3] / IN).T).tolist()); me.update(); return ob


def forge(fonction, lo, hi, nom, triangles, fin="train_laque", M=None, pas=.05, vif=.03, dep=()):
    """piece forgee : fonction() rend (champ, zones) ; dep : fonctions dont depend la forme"""
    f, zones = fonction(); cle = hashlib.md5((inspect.getsource(fonction) + "".join(inspect.getsource(x) for x in dep) + repr((lo, hi, triangles, pas, KU, U0, HE, HF, H0.tolist(), B0.tolist(), S0.tolist(), E_VALVE, AZ_VALVE, AZ_BOSSE, VT.tolist(), AV.tolist(), AR.tolist(), [np.round(np.asarray(q, float), 4).tolist() for q in (FEN, CONT, CRETE, D_TETE, PATTE, LEVIER, MV.GUIDE, MV.AXE_GUIDE, MV.R_GUIDE, MV.L_GUIDE, OREILLE[True], OREILLE[False], X_PIED, VIS_TOILE)], FRONT(0), FRONT(9), OUV, BORD_OUV, DU)) + inspect.getsource(_aretes) + inspect.getsource(_repare)).encode()).hexdigest()[:16]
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
    try: return _normales(coule(f, lo, hi, nom, None, fin, MJ if M is None else M, pas, zones=zones, vif=vif), f, MJ if M is None else M)
    finally: fd.maille = m0


def biais(f): return lambda Q: f(Q - np.outer(U0 + KU * Q[:, 2], (1.0, 0, 0)))         # champ decrit autour du plan milieu des bras (u' = 0)


# ================================================================== 1. fut : manchon, deux bras, tete, corne arriere, bossages
FRONT = lambda d: 7.08 + .64 * (d - 6.0)          # chant avant du bras diagonal [M] moyenne des deux photos calees (pentes .61 C-GOWX et .67 Daher b)
FEN = adouci([(2.70, 7.05), (13.0, 13.53), (2.70, 13.53)], [.75, .74, 1.30], 15)       # fenetre triangulaire [M] memes photos
CONT = adouci([(.2, FRONT(.2)), (14.75, FRONT(14.75)), (15.22, 13.9), (15.22, 15.05), (.2, 15.05)], [0, .9, .6, .05, 0], 15)      # silhouette des deux bras, de cote : le chant avant se releve vers la tete
CRETE = [(.2, 4.50), (1.0, 4.56), (1.7, 4.78), (2.5, 5.14), (3.2, 5.55), (4.3, 6.32), (6.1, 7.51)]      # arete du flasque avant, cote fuselage : elle prolonge le ressaut du manchon [M] photo Daher b
D_TETE = (13.42, 15.40)                           # tete : faces planes, le long de l'axe des tourillons
OUV = 65.0                                        # l'ouverture du haut du fut regarde vers l'arriere et l'exterieur (degres depuis l'exterieur) [M] C-GOWX, N101NX
BORD_OUV = (11.6, .256)                           # son bord exterieur recule vers l'avant en montant : d = .256 (h - 11,6) [M] C-GOWX ; le col de cygne arriere de la porte y passe quand le train est rentre
FIN_ALESAGE = "train_laque"                       # alesage du haut du fut, vu par l'ouverture : plus clair que l'acier sombre, qui paraissait noir dans l'ombre du puits [E] (jamais vu sur un 960)
PATTE = repere((2.04, 0, -.65), (.5, 0, -.866), (.866, 0, .5))                          # patte du contacteur : x le long de la patte (vers l'exterieur et l'avant), y = -hauteur, z vers l'arriere [M] photo AVEX arriere


_pas = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


def _monte(f):
    """le ressaut du manchon ne reste pas a la meme hauteur : devant, il monte rejoindre l'arete du flasque [M] photo Daher b"""
    X, Y = np.array([(0, 0)] + [(d, h - 4.50) for d, h in CRETE[:5]]).T
    return lambda Q: f(np.column_stack([Q[:, 0], Q[:, 1] - _pas((Q[:, 1] - 2.2) / 2) * (1 - _pas((Q[:, 1] - 5.3) / 1.8)) * np.interp(Q[:, 2], X, Y), Q[:, 2]])) * .9


def _descend(f, k, h0, l):
    """deplace vers le bas (k > 0) la partie arriere d'une forme, sous la hauteur h0 + l"""
    return lambda Q: f(np.column_stack([Q[:, 0], Q[:, 1] + k * (np.sqrt(Q[:, 2] ** 2 + .12) - Q[:, 2] - .35) / 2 * (1 - _pas((Q[:, 1] - h0) / l)), Q[:, 2]]))


def champ_fut():
    manchon = _monte(tourne([(0, 0), (0, 2.12), (.12, 2.24), (1.50, 2.24), (1.74, 2.14), (4.20, 2.14), (4.50, 1.985), (8.2, 1.96), (8.2, 0)], AXH))
    haut = inter(cylindre(P(0, 5, 0), P(0, HF, 0), 2.30, .10), plan(P(0, 7.55, 0), (0, -1, .27)), r=.10)
    t = math.atan(.27); bas = lambda f_: _descend(f_, .35, 7.9, 1.6); fut = union(union(manchon, bas(haut), r=.16), bas(fd.tore(repere((0, 7.70, 0), (0, math.cos(t), -math.sin(t)), UX) @ np.eye(4), 2.29, .155)), r=.10); fut = union(fut, _descend(fd.tore(repere((0, 10.55, 0), UY, UX), 2.27, .13), -.13, 20, 1), r=.10)      # derriere, le cordon du bas plonge sous le bossage [M] photos Daher b (silhouette) et AVEX arriere, et celui du haut se releve un peu [P] AVEX
    # ouverture du haut : gouttiere ouverte jusqu'au bout, vers l'arriere et l'exterieur [P] N101NX
    o = P(math.cos(math.radians(OUV)), 0, -math.sin(math.radians(OUV))); bas = plan(P(0, 10.80, 0), (0, -1, 0)); h0, k = BORD_OUV
    fut = moins(fut, inter(plan(o * 1.05, -o), bas, r=.30), inter(plan(P(0, h0, 0), (0, -k, 1)), plan(P(.9, 0, 0), (-1, 0, 0)), bas, r=.30), r=.05)
    # les deux bras. Bras diagonal : flasque avant large de 1,7, ame epaisse decalee vers l'exterieur, a nu cote fuselage ; bras superieur : U ouvert vers l'exterieur
    bras = moins(prisme(CONT, PDH, -.85, .85, .20), prisme(FEN, PDH, -3, 3, .02), r=.18)      # aretes de 5 mm, douces [M] photo Daher b
    nu = prisme(adouci(CRETE + [(11.3, FRONT(11.3) + .39), (12.75, 12.1), (12.6, 13.0), (12.0, 13.42), (.2, 13.42)], [0, .3, .5, .8, .8, .8, 0, .5, .6, .4, .5, 0], 20), PDH, -3, 3, .02); bras = moins(bras, inter(nu, plan(P(0, 0, 0), UX), r=.20), r=.12)
    creuse = prisme([(.2, FRONT(.2) + .64), (10.0, FRONT(10.0) + .64), (13.55, FRONT(13.55) + .52), (13.72, 12.9), (13.62, 13.70), (.2, 13.70)], PDH, -3, 3, .02); bras = moins(bras, inter(creuse, plan(P(.70, 0, 0), (-1, 0, 0)), r=.16), r=.10)
    gorge = prisme(adouci([(1.2, 13.80), (13.35, 13.80), (13.80, 12.88), (14.25, 12.62), (14.92, 13.0), (15.0, 13.6), (15.0, 14.62), (1.2, 14.62)], [.1, .25, .35, .45, .45, .3, .3, .1], 15), PDH, -3, 3, .02); bras = moins(bras, inter(gorge, plan(P(-.40, 0, 0), (-1, 0, 0)), r=.20), r=.12)
    f = union(fut, biais(bras), r=.22); ame = biais(inter(bras, plan(P(0, 0, 0), (-1, 0, 0)))); f = union(f, union(fut, ame, r=.55), r=.02)                # conge de l'ame, des deux cotes
    f = union(f, inter(union(fut, biais(bras), r=1.10), plan(P(0, FRONT(0) + .22, 0), (0, 1, -.64)), r=.08), r=.02)      # sous le bras, le flasque s'evase vers le manchon [M] photo Daher b
    f = union(f, inter(union(fut, biais(bras), r=.90), biais(plan(P(.83, 0, 0), UX)), biais(plan(P(-.83, 0, 0), (-1, 0, 0))), plan(P(0, 14.7, 0), (0, -1, 0)), r=.05), r=.04)      # grand conge entre le bras superieur et la plage de la valve [P] C-GOWX
    # ame sous le bras, grand conge vers le manchon et le flasque ; levre basse, bossage avant en trompette
    ame = prisme([(1.0, 2.50), (3.4, 2.62), (4.5, 3.20), (5.02, 3.7), (5.02, 6.0), (5.8, 7.0), (1.0, 4.3)], PDH, -.21, .21, .15); f = union(f, biais(ame), r=.68)
    bosse = union(boudin([P(0, 2.40, 1.0), P(0, 2.40, 2.4), P(0, 2.48, 3.15)], [.38, .36, .27], ((1, 0, 0), 1.35)), cylindre(P(0, 3.62, 4.25), P(0, 3.62, 5.55), .28, .17, .55), r=.05); f = union(f, biais(bosse), r=.26)
    f = moins(f, cylindre(P(-1.2, 3.30, 2.78), P(-.10, 3.30, 2.78), .26, .02), r=.03)
    tete = cylindre(paxe(D_TETE[0]), paxe(D_TETE[1]), 1.20, .10); f = inter(union(f, tete, r=.32), plan(paxe(D_TETE[1]), AXE))
    f = union(f, pave(repere((mil(1.9) * .5, 17.72, 1.95), UY, UX), 1.70, 3.56, 1.40, .14), r=.28)                                # tete du fut : plage avant de la valve
    # corne arriere et son tourillon conique
    corne = union(cylindre(paxe(-.9), paxe(-3.46), 1.12, .08, .80), prisme(adouci([(-1.15, 10.2), (-1.72, 10.75), (-2.05, 12.0), (-2.6, 13.5), (-3.2, 14.45), (-3.2, 16.15), (-2.62, 16.85), (-2.15, 17.7), (-1.80, HF), (-1.15, HF)], [0, .8, 1.5, 1.2, .3, .3, .9, .8, 0, 0], 20), PDH, .88, 1.46, .18), r=.40); f = union(f, corne, r=.28)      # sa toile s'evase dans le prolongement de la paroi [P] C-GOWX
    # bossage de l'oeil de tige du verin : gros cylindre derriere [M] photo AVEX arriere, bout avant de .88 de rayon [M] photo Daher b, vu par la fenetre
    f = union(f, union(cylindre(P(VT[0], VT[1], -1.32), P(VT[0], VT[1], VT[2] + .77), 1.42, .15), cylindre(P(VT[0], VT[1], .15), P(VT[0], VT[1], -1.6), .88, .08), r=.12), r=.32); f = union(f, cylindre(P(VT[0], VT[1], 0), P(VT[0], VT[1], VT[2] + .645), .52, .03), r=.06)      # en retrait autour de l'epaulement : l'oeil du verin s'incline de 12 degres sur sa rotule pendant le repli
    # patte du compas, patte du contacteur
    f = union(f, union(cylindre(P(DU - 1.2, H0[1], H0[2]), P(DU + 1.2, H0[1], H0[2]), .60, .05), pave(repere((DU, H0[1], 2.45), UX, UZ), 2.0, 1.12, 2.16, .16), r=.12), r=.24)
    f = union(f, pave(PATTE @ tra(.25, -3.50, -.285), 1.80, 1.78, .35, .09), r=.14)
    # alesages
    f = moins(f, cylindre(P(0, -1, 0), P(0, 9.6, 0), RC + .02, .01), cylindre(P(0, 8.9, 0), P(0, 20, 0), 2.05, .12), cylindre(P(0, -1, 0), P(0, .34, 0), 1.72, .01), r=.03)
    f = moins(f, cylindre(paxe(D_TETE[0] - 1), paxe(D_TETE[0] + .26), .80, .02), r=.03); f = moins(f, cylindre(P(-2.4, H0[1], H0[2]), P(2, H0[1], H0[2]), .40, .01), r=.03)
    f = moins(f, cylindre(P(VT[0], VT[1], 1), P(VT[0], VT[1], VT[2]), D["verin"] / 2 + .01, .01), r=.03)
    interieur = inter(cylindre(P(0, .30, 0), P(0, 18.7, 0), 2.085, .02), plan(P(0, 9.05, 0), (0, -1, 0)))
    return f, [(interieur, FIN_ALESAGE)]


# ================================================================== 2. demi-fourche exterieure (repere essieu : u, e = hauteur, d)
EB = float(G.COMPAS_B0[1] - G.ESSIEU[1]); DB = float(G.COMPAS_B0[2] - G.ESSIEU[2])     # axe bas du compas
_fi, _fe = [(a - G.X_JAMBE, e) for e, a, b in G.FOURCHE], [(b - G.X_JAMBE, e) for e, a, b in G.FOURCHE]


AZ_VALVE, AZ_BOUCHON, AZ_PLAQUE, AZ_BOSSE = 271.4, 271.7, 291.5, 208; E_VALVE, E_BOUCHON, E_PLAQUE = 11.72, 10.48, 12.10      # valve, bouchon ovale et plaque a l'arriere du collier, hauteurs au-dessus de l'essieu [M] photo AVEX arriere, camera calee ; petit bossage [P] photo Daher b


def champ_fourche():
    col = tourne([(9.98, 0), (9.98, 1.98), (10.16, 2.17), (12.68, 2.17), (12.86, 2.0), (12.86, 0)], AXH)
    prof = adouci([(-.3, 12.70), (1.90, 12.70), (2.60, 11.98), (4.58, 10.84), _fe[1], _fe[2], _fe[3], (_fe[4][0], -1.9), (_fi[4][0], -1.9), _fi[3], _fi[2], (3.44, 8.75), (3.12, 9.62), (2.35, 10.02), (-.3, 10.02)], [0, .45, .45, .45, .5, .5, .2, 0, 0, .2, .8, .7, .7, .8, 0], 15)      # le dessus descend en biais de 30 degres du collier au coin exterieur [M] N2PD vu exactement de l'arriere (etiquette et collier pour echelle), photo Daher e
    arete = lambda f: (lambda Q: f(np.column_stack([Q[:, 0] + .055 * np.sqrt(Q[:, 2] ** 2 + .02) * (Q[:, 0] > 4.0), Q[:, 1], Q[:, 2]])))      # face exterieure a legere arete mediane [P]
    poutre = inter(arete(prisme(prof, PUH, -3, 3, .02)), prisme(adouci([(-2.02, 13.2), (-2.10, 10.4), (-1.98, 8.2), (-1.68, 5.0), (-1.65, 3.2), (-1.65, 0)] + [(-1.65 * math.cos(t), -1.65 * math.sin(t)) for t in np.linspace(.2, math.pi - .2, 11)] + [(1.65, 0), (1.65, 3.2), (1.68, 5.0), (1.98, 8.2), (2.10, 10.4), (2.02, 13.2)], .3, 15), PDH, -6, 6, .02), r=.13)
    f = union(col, poutre, r=.30)
    f = union(f, union(cylindre(P(DU - 1.2, EB, DB), P(DU + 1.2, EB, DB), .60, .05), pave(repere((DU, EB, 2.35), UX, UZ), 1.9, 1.12, 2.16, .16), r=.12), r=.24)
    f = union(f, cylindre(P(-.30, 10.9, 1.4), P(-.30, 10.44, 2.66), .60, .16), r=.30)                                             # nez sous la patte, avec son bouchon ovale [P]
    n = P(math.cos(math.radians(AZ_VALVE)), 0, math.sin(math.radians(AZ_VALVE))); f = union(f, cylindre(P(0, E_VALVE, 0) + n * 1.6, P(0, E_VALVE, 0) + n * 2.23, .50, .03), r=.05)      # plage de la valve
    n = P(math.cos(math.radians(AZ_BOSSE)), 0, math.sin(math.radians(AZ_BOSSE))); f = union(f, cylindre(P(0, 11.50, 0) + n * 1.6, P(0, 11.50, 0) + n * 2.34, .30, .08), r=.12)
    f = union(f, cylindre(P(4.2, 0, 0), P(4.80, 0, 0), 1.18, .06), cylindre(P(3.42, 0, 0), P(3.9, 0, 0), 1.22, .06), r=.10); f = moins(f, cylindre(P(4.73, 0, 0), P(5.2, 0, 0), .80, .01), r=.02)
    f = moins(f, cylindre(P(0, 12.55, 0), P(0, 13.5, 0), 1.60, .01), r=.03); f = moins(f, cylindre(P(-2.4, EB, DB), P(2, EB, DB), .40, .01), r=.03)
    return f, []


# ================================================================== 3. compas : la meme piece en haut et en bas (interchangeables, comme sur les photos des deux jambes)
# repere : X lateral, s le long du bras depuis l'axe du pied, w vers l'avant ; en haut X = -u, en bas X = +u ; contours decrits autour du milieu des pieds, puis deportes de DU
LC = G.L_COMPAS; R_PIED, X_PIED = .62, (1.25, 1.94); OREILLE = {k: (.155 + (DU - DS) * (-1 if k else 1), .615 + (DU - DS) * (-1 if k else 1)) for k in (True, False)}      # pieds et oreille du sommet (cote X < 0) [M] photo Daher b
VIS_TOILE = (-.86, 2.50)                          # vis laiton creuse au bas de la poche [M] photo Daher b


UC, ZC, H_DOIGT = 3.00, 1.40, 2.05                                                      # axe vertical du contacteur (u, d) et hauteur du bas de son poussoir [M] AVEX arriere, AOPA de face, photos Daher b et e
_s0 = norme(S0 - H0); _w0 = np.cross(np.array([-1.0, 0, 0]), _s0); _sw = lambda u, h, d: (-u, float((P(0, h, d) - P(0, H0[1], H0[2])) @ _s0), float((P(0, h, d) - P(0, H0[1], H0[2])) @ _w0))      # point du repere jambe (au repos) -> repere du compas superieur
LEVIER = [(-1.72, .46, -.36), (-1.76, .44, -.84), (-2.20, .13, -1.36), _sw(UC - .06, H_DOIGT - .25, ZC + .05)]      # levier : du pied exterieur vers l'arriere et l'exterieur [M] photo Daher e


def _compas(haut):
    """piece forgee : corps plein a deux bras, evide de deux poches, pieds, oreille ; contours [M] photo Daher b, ramenes dans le plan de la piece"""
    PUS = np.eye(4); a, b = OREILLE[haut]
    corps = prisme([(-1.94, -.2), (-1.94, 1.5), (-1.90, 2.1), (-1.72, 2.6), (-1.44, 3.15), (-1.27, 3.6), (-1.10, 4.1), (-.93, 4.5), (-b - .03, 4.95), (-a, 5.05), (-a + .04, 4.4), (-a * .6 + .03, 3.85), (.06, 3.42), (.28, 3.03), (.58, 2.71), (.93, 2.42), (1.30, 2.15), (1.60, 1.85), (1.94, 1.25), (1.94, -.2)], PUS, -.34, .34, .22)
    entre = prisme(adouci([(-1.25, -3), (-1.25, .82), (-.85, 1.10), (0, 1.26), (.85, 1.10), (1.25, .82), (1.25, -3)], [0, .12, .4, .8, .4, .12, 0], 20), PUS, -3, 3, .02); f = moins(corps, entre, r=.20)
    poche = prisme(adouci([(1.12, 1.76), (.40, 2.38), (-.12, 2.93), (-.50, 3.16), (-.98, 2.96), (-1.26, 2.35), (-1.26, 1.76)], [.22, .5, .4, .25, .3, .4, .22], 20), PUS, -3, 3, .02); f = moins(f, inter(poche, plan(P(0, 0, .07), (0, 0, -1)), r=.28), inter(poche, plan(P(0, 0, -.12), UZ), r=.28), r=.20)
    f = union(f, boudin([P(-1.50, 1.14, .09), P(-.95, 1.37, .13), P(-.35, 1.50, .15), P(.35, 1.50, .15), P(.95, 1.37, .13), P(1.50, 1.14, .09)], [.23, .26, .28, .28, .26, .23]), r=.16)      # gros bandeau rond d'un pied a l'autre, sous l'entretoise blanche [M] photos Daher b et e
    f = union(f, union(cylindre(P(-X_PIED[1], 0, 0), P(-X_PIED[0], 0, 0), R_PIED, .05), cylindre(P(X_PIED[0], 0, 0), P(X_PIED[1], 0, 0), R_PIED, .07)), r=.24)
    f = moins(f, cylindre(P(-X_PIED[0], 0, 0), P(X_PIED[0], 0, 0), .72, .02), r=.04)                                            # place de la patte du fut
    f = moins(f, cylindre(P(-a + .01, LC, 0), P(1.6, LC, 0), .70, .02), cylindre(P(-b - .01, LC, 0), P(-2.4, LC, 0), .62, .02), r=.05)      # places de l'oreille de l'autre compas et du chapeau
    f = union(f, cylindre(P(-b, LC, 0), P(-a, LC, 0), .585, .06), r=.20); f = moins(f, cylindre(P(-3, LC, 0), P(3, LC, 0), .36, .01), cylindre(P(-3, 0, 0), P(3, 0, 0), .475, .01), r=.03)
    f = moins(f, cylindre(P(*VIS_TOILE, -.06), P(*VIS_TOILE, 1), .18, .01), r=.02); cx = P(-DU if haut else DU, 0, 0); f0 = f; f = lambda Q: f0(Q - cx)
    if haut:                                                                                                                    # anneau guide du flexible, venu de forge avec le bras exterieur ; platine et levier du contacteur (X = -u)
        A, t = MV.GUIDE * P(-1, 1, 1), norme(MV.AXE_GUIDE * P(-1, 1, 1)); (ri, re), l = MV.R_GUIDE, MV.L_GUIDE / 2
        for q in (2.76, 2.98, 3.20): f = union(f, capsule(P(-1.40 + .55 * (q - 2.6), q, .04), P(-1.64, q, .42), .21, .15), r=.10)
        f = union(moins(f, cylindre(A - t, A + t, ri, .01)), moins(cylindre(A - t * l, A + t * l, re, .04), cylindre(A - t, A + t, ri, .01), r=.03), r=.07)
        L_ = coude(LEVIER, .5, 20); k = longueur(L_) / longueur(L_)[-1]; f = union(f, union(cylindre(P(-1.80, 0, 0), P(-1.62, 0, 0), .70, .03), cylindre(P(-1.80, .44, -.06), P(-1.62, .44, -.06), .50, .03), r=.25), r=.04); f = moins(f, cylindre(P(-3, 0, 0), P(-1.5, 0, 0), .475, .01), r=.02)
        f = union(f, boudin(L_, .22 - .10 * k, ((0, 1, 0), 1.3)), r=.14); E = P(*LEVIER[3]); f = union(f, cylindre(E + P(0, .17, 0), E - P(0, .235, 0), .19, .05), r=.06)
        f = moins(f, cylindre(P(-3, 0, 0), P(-1.4, 0, 0), .475, .01), cylindre(P(-3, 0, 0), P(-1.80, 0, 0), .60, .02), r=.02)      # passage de l'axe et du bloc dans la racine du levier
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
        a = 360 * k / n; q = q + bloc([polaire(r, a - 19), polaire(plat * .47, a - 21), polaire(plat * .47, a + 21), polaire(r, a + 19)], h - e - .02, h, 0, fin)
    return q


def goup(r, l, fin="inox", d=.04):
    """goupille fendue : anneau d'un cote, branches repliees de l'autre ; axe X"""
    return balaye(coude([(-r - .11, .05, 0), (-r - .16, 0, 0), (-r - .11, -.05, 0), (-r + .02, 0, 0), (r + .05, 0, 0), (r + .09, .02, l)], .05, 40), d / 2, 4, fin, bouts=True)


def bague(p, t, r, l, fin, n=14, ep=.03, ch=.012):
    """bague ou bande serree sur un tuyau, centree en p"""
    c = [(-l / 2, r + ep - ch), (-l / 2 + ch, r + ep), (l / 2 - ch, r + ep), (l / 2, r + ep - ch)] if ch > .015 else [(-l / 2, r + ep), (l / 2, r + ep)]
    return revolution([(-l / 2, r * .94)] + c + [(l / 2, r * .94)], n, fin).T(repere(p, t))


def valve(fin="anodise_noir", base=.36):
    """valve de gonflage : embase six pans noire, corps, bouchon jaune ; axe z, base en 0"""
    return revolution([(-.05, 0), (-.05, base), (.06, base), (.09, base - .03), (.09, 0)], 20, "noir_satin") + six_pans(.60, .26, fin=fin, z0=.08) + revolution([(.33, 0), (.33, .265), (.51, .265), (.53, .24), (.53, 0)], 18, fin) \
        + six_pans(.40, .17, fin=fin, z0=.52) + revolution([(.68, 0), (.68, .115), (.80, .115), (.80, 0)], 12, "acier_usine") + revolution([(.78, 0), (.78, .165), (1.06, .165), (1.12, .13), (1.14, 0)], 12, "jaune_vif", seuil=40)


def graisseur(fin="acier_usine"):
    return six_pans(.25, .10, fin=fin) + revolution([(.09, 0), (.09, .085), (.15, .07), (.19, .075), (.225, .05), (.235, 0)], 10, fin, seuil=50)


# ================================================================== 4. pieces du groupe JAMBE
def p_fut(): return forge(champ_fut, (-2.6, 0, -3.6), (3.7, 18.5, 15.6), "JAMBE_FUT", 5750, dep=(_monte, _descend))


def p_tourillons():
    M1 = repere(paxe(D_TETE[1]), AXE, UY); M2 = repere(paxe(-3.46), -AXE, UY); a = D["rotule_av"] / 2; b = D["rotule_ar"] / 2; e = float((paxe(15.92) - paxe(D_TETE[1])) @ AXE); g = float((paxe(-3.46) - paxe(-4.72)) @ AXE)
    q = revolution([(-.10, 0), (-.10, .98), (.05, .98), (.08, .95), (.08, a + .10), (.18, a), (e - .10, a), (e, a - .10), (e, .22), (e - .30, .22), (e - .30, 0)], 20, "acier_usine").T(M1)
    q = q + revolution([(-.10, 0), (-.10, .74), (.03, .74), (.06, .71), (.52, b), (g - .10, b), (g, b - .10), (g, .26), (g - .35, .26), (g - .35, 0)], 20, "acier_usine").T(M2)
    # derriere la tete : ecrou freine dans son lamage
    M3 = repere(paxe(D_TETE[0] + .24), -AXE, UY); q = q + revolution([(0, 0), (0, .72), (.06, .72), (.06, 0)], 24, "inox").T(M3) + creneaux(1.02, .42, .32, "cadmium_jaune").T(M3 @ tra(0, 0, .05))
    return q + revolution([(.05, 0), (.05, .31), (.52, .31), (.54, .28), (.54, 0)], 12, "acier_usine").T(M3) + goup(.52, .16).T(M3 @ tra(0, 0, .41))


def p_racleur():
    return rond([(-.035, RC + .006), (-.035, 1.64), (-.015, 1.69), (.10, 1.69), (.10, RC + .006)], 40, "joint_noir", ferme=True).T(AXH)


def p_vis_fut():
    """vis laiton de l'ame, bout tourne du bossage avant et graisseur de la patte du compas"""
    M = repere(P(-.12, 3.30, 2.78), (-1, 0, 0), UY); q = revolution([(0, 0), (0, .215), (.10, .215), (.13, .19), (.13, .105), (.06, .105), (.06, 0)], 16, "bronze").T(M)
    M = np.array([[1.0, 0, KU, U0], [0, 1.0, 0, 3.62], [0, 0, 1.0, 0], [0, 0, 0, 1.0]]); q = q + rond([(5.16, .43), (5.17, .4765), (5.37, .5165), (5.46, .498), (5.53, .428), (5.555, .341), (5.555, 0)], 24, "train_laque", seuil=70).T(M)      # bout du bossage, a .005 au-dessus de la fonderie : rond et non a facettes
    M = repere(P(-.29, H0[1] - .05, H0[2] + .592), norme(P(0, -.085, 1)), UX); return q + revolution([(-.06, 0), (-.06, .19), (.015, .19), (.025, .13), (.005, .12), (.005, .07), (.045, .055), (.06, 0)], 16, "inox").T(M)


def film(M, a, L, l, R, n, fin):
    """bande cintree de n facettes, centree sur l'azimut a (degres) du repere M (axe z), longueur L = (z0, z1), largeur l en projection : l'etiquette posee dessus ne coupe plus les facettes de la piece"""
    t = math.degrees(math.asin(l / 2 / R)); return garde_sens(_rev([(L[0], R), (L[1], R)], n, fin, ang0=a - t, tour=2 * t).T(M))


def ovale(a, b, n=18): return [(a * math.cos(t), b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def p_bouchons():
    """bouchon de caoutchouc noir pose sur la patte du compas superieur"""
    M = repere(P(-.20, H0[1] + .56, 2.45), UY, UX); return bloc(ovale(.43, .27, 14), -.10, .11, .05, "caoutchouc_noir").T(M) + revolution([(.10, 0), (.10, .13), (.17, .12), (.20, .07), (.20, 0)], 12, "caoutchouc_noir").T(M)


def axe_compas(C):
    """axe creux d'un pied de compas, dans la patte, et ses deux rondelles noires"""
    y, z = C[1], C[2]; q = rx([(-1.62, 0), (-1.62, .275), (-2.31, .275), (-2.31, .37), (-2.29, .39), (1.90, .39), (1.90, 0)][::-1], y, z, 24, "acier_usine")
    for s in (-1, 1): q = q + rx([(DU + s * 1.205, .42), (DU + s * 1.205, .655), (DU + s * 1.245, .655), (DU + s * 1.245, .42)][::s], y, z, 18, "noir_satin", ferme=True)
    return q


def bloc_dore(C, u0, u1, h2, d2, trou=None, patte=None, axe=None):
    """bloc usine cadmie au bout exterieur d'un axe de compas ; trou = (u, h, rayon) perce le long de d ; patte = (u, demi-epaisseur) : aminci et arrondi a partir de u ; axe : centre de la bague noire s'il differe du bloc, elle est alors ouverte et on voit le bout de l'axe [M] photo Daher e"""
    y, z = C[1], C[2]; M = repere((0, y, z), UZ, UX); ha, hb = h2 if isinstance(h2, tuple) else (-h2, h2); c = adouci([(u0, ha), (u1, ha), (u1, hb), (u0, hb)], .07, 45); t = [[(trou[0] + trou[2] * math.cos(a), trou[1] + trou[2] * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]] if trou else ()
    q = bloc(c, -d2, d2, .035, "cadmium_pale", bas=.035, trous=t).T(M) if patte is None else bloc([(u0, ha), (patte[0], ha), (patte[0], hb), (u0, hb)], -d2, d2, .03, "cadmium_pale", bas=.03).T(M) + bloc(adouci([(patte[0] - .04, ha), (u1, ha), (u1, hb), (patte[0] - .04, hb)], [0, .30, .30, 0], 45), -patte[1], patte[1], .03, "cadmium_pale", bas=.03, trous=t).T(M)
    return q + (rx([(u0 - .08, 0), (u0 - .08, .50), (u0 - .06, .52), (u0 + .03, .52), (u0 + .03, 0)], y, z, 24, "noir_satin") if axe is None else rx([(u0 - .09, .42), (u0 - .09, .57), (u0 - .015, .57), (u0 - .015, .42)], *axe[1:], 24, "noir_satin", ferme=True))


def p_axe_haut(): return axe_compas(H0)
def p_bloc_haut():
    """chape cadmiee au bout de l'axe : fond et deux joues de 1,07 in sur 0,67 entre lesquelles tourne l'embout noir de la bielle de porte [M] photo Daher e, [P] photo Daher b ; la fente laisse la bielle s'incliner de 23 degres pendant le repli [E]"""
    M = repere((0, BF[1], BF[2]), UZ, UX); c = adouci([(1.90, -.335), (BF[0] + .40, -.335), (BF[0] + .40, .335), (1.90, .335)], [.05, .14, .14, .05], 45); q = bloc([(1.90, -.33), (2.09, -.33), (2.09, .33), (1.90, .33)], -.32, .32, .012, "cadmium_pale").T(M)
    b = adouci([(1.90, -.335), (BF[0] + .40, -.335), (BF[0] + .40, .335), (1.90, .335)], [.05, .28, .28, .05], 45)      # joue arriere a bout rond : la bielle penche vers elle [E]
    for z0, z1, k in ((.31, .43, c), (-.43, -.31, b)): q = q + bloc(k, z0, z1, .025, "cadmium_pale", bas=.025).T(M)
    return q + rx([(1.825, .42), (1.825, .57), (1.89, .57), (1.89, .42)], H0[1], H0[2], 24, "noir_satin", ferme=True)      # bague noire ouverte : on voit le bout de l'axe [M] photo Daher e
def p_noyau_bielle():
    """boulon de la chape, noyau de rotule et ses deux entretoises : tete ronde cuivree dans sa coupelle sombre devant [M] photos Daher b et e, ecrou derriere [E]"""
    M = repere(BF, UZ, UX); q = revolution([(-.312, .195), (-.19, .165), (-.10, .229), (.10, .229), (.19, .165), (.312, .195)], 11, "inox_poli", seuil=60).T(M)
    q = q + revolution([(.42, .215), (.462, .205), (.462, .150), (.57, .142), (.59, .115), (.59, .055), (.53, 0)], 12, None, fins=["noir_satin"] * 2 + ["bronze"] * 4, seuil=30).T(M); return q + six_pans(.42, .19, fin="cadmium_jaune").T(M @ tra(0, 0, -.42) @ rot("X", 180))


CT = repere((2.04 - .5 * .46, 0, -.65 + .866 * .46), (0, 1.0, 0), (.866, 0, .5))          # equerre du contacteur, contour vu de dessus : x le long de la patte, y vers l'arriere, z = hauteur
VIS_PATTE = [(.476, 3.97), (.909, 3.80), (.348, 3.00)]                                      # trois vis a tete noire [M] AVEX arriere : (le long de la patte, hauteur)


def p_contacteur():
    """equerre du contacteur : plaque arriere cernee de mastic noir et ses trois vis, semelle, tablette et gousset"""
    c = rect(1.24, 1.84, .16, .60, -3.50, 30); q = bloc(c, -.115, 0, .025, "train_laque").T(PATTE) + bloc(rentre(c, -.045), -.125, -.07, .012, "joint_noir").T(PATTE)
    for x, h in VIS_PATTE: q = q + revolution([(-.02, 0), (-.02, .25), (.03, .25), (.05, .215), (.12, .18), (.17, 0)], 10, "anodise_noir", seuil=50).T(PATTE @ tra(x, -h, 0))
    XZ, YZ = np.array([[1.0, 0, 0, 0], [0, 0, -1.0, 0], [0, 1.0, 0, 0], [0, 0, 0, 1.0]]), np.array([[0, 0, 1.0, 0], [1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 0, 1.0]])
    q = q + bloc(adouci([(.10, 2.74), (1.22, 2.74), (1.22, 3.45), (1.08, 4.36), (.10, 4.36)], [.05, .05, .3, .2, .1], 30), -.01, .12, .02, "train_laque").T(CT @ XZ)
    q = q + bloc(adouci([(.10, .0), (.10, -.42), (1.12, -1.26), (2.30, -1.26), (2.30, -.10), (2.06, .0)], [0, .2, .5, .42, .3, .2], 30), 2.74, 2.88, .03, "train_laque", bas=.02).T(CT)
    return q + bloc([(-.10, 2.86), (-.10, 4.12), (-.86, 2.86)][::-1], .91, 1.05, .015, "train_laque", bas=.015).T(CT @ YZ)


def p_poussoir():
    """contacteur : corps et connecteur au-dessus de la tablette, soufflet et poussoir au-dessous"""
    M = repere((UC, .24, ZC), UY, UX); q = six_pans(.80, .17, fin="inox", z0=2.64).T(M) + revolution([(2.78, 0), (2.78, .33), (3.30, .33), (3.34, .30), (3.38, .30), (3.41, .36), (3.78, .36), (3.84, .29), (4.02, .285), (4.14, .20), (4.14, 0)], 15, "inox").T(M)
    return q + six_pans(.74, .16, fin="inox", z0=2.33).T(M) + revolution([(H_DOIGT - .23, 0), (H_DOIGT - .23, .05), (1.90, .085), (1.99, .09), (2.05, .17), (2.11, .15), (2.16, .23), (2.22, .20), (2.27, .27), (2.35, .26), (2.35, 0)], 12, "caoutchouc_noir").T(M)


C1 = [(-.97, 16.05, 3.12), (-.97, 14.9, 3.16), (-.95, 14.1, 3.17), (-.87, 13.48, 3.16), (-.62, 13.0, 3.14), (-.28, 12.45, 3.12), (.08, 11.88, 3.12), (.35, 11.3, 3.12), (.48, 10.7, 3.15), (.52, 9.7, 3.15), (.56, 8.85, 3.16), (.62, 8.24, 3.21), (.82, 7.93, 3.38), (1.18, 7.69, 3.50), (1.47, 7.2, 3.46), (1.55, 6.4, 3.29), (1.57, 5.2, 3.16), (1.54, 3.7, 3.35), tuple(MV.DEPART + norme(MV.T_DEPART) * .06)]      # [M] photo Daher b jusqu'a h 12 : droit dans la fenetre, puis par-dessus l'ame du bras, vers l'exterieur ; [E] plus haut, le long du bras superieur, cote fuselage
C2 = [(1.40, 7.38, 3.46), (1.70, 7.32, 3.10), (2.16, 6.98, 2.45), (2.66, 6.45, 1.90), (2.94, 5.75, 1.52), (3.01, 5.1, 1.41), (UC, 4.32, ZC)]                       # conduit du contacteur [M] AOPA de face, AVEX arriere


def p_conduit():
    """conduit annele du frein : devant le fut, dans la fenetre des bras, puis par-dessus l'ame du bras diagonal vers l'exterieur"""
    Q = souple(C1, .3); i = int(np.argmin(np.abs(Q[:, 1] - 13.4))); B = Q[i:]; L_ = longueur(B); k = int(L_[-1] / .245); d = np.linspace(0, L_[-1], k + 1); R = np.stack([np.interp(d, L_, B[:, j]) for j in range(3)], 1)
    q = balaye(allege(Q[:i + 1], 9), .26, 8, "tuyau_annele") + balaye(R, np.interp(R[:, 1], [2.6, 3.6, 7.0, 8.2], [.22, .27, .27, .30]) - .04 * (np.arange(k + 1) % 2), 8, "tuyau_annele", lg=9.0); A, t = np.array(C1[0]), norme(np.array(C1[0]) - np.array(C1[1]))
    return q + revolution([(-.35, 0), (-.35, .30), (-.02, .30), (0, .22), (.20, .22), (.20, .30), (.46, .30), (.48, .15), (.72, .15), (.72, 0)], 10, "inox").T(repere(A, t))


def p_conduit_elec():
    a = np.array(C2[0]); t = norme(np.array(C2[1]) - a); return balaye(allege(souple(C2, .3), 9), .175, 10, "gaine_noire") + revolution([(-.22, 0), (-.22, .20), (-.16, .24), (.30, .24), (.36, .20), (.36, 0)], 10, "gaine_noire", seuil=60).T(repere(a, t))


def p_colliers():
    """cale bleu clair et collier noir au pied du conduit ; colliers du conduit"""
    A = MV.DEPART - norme(MV.T_DEPART) * .10; t = norme(MV.T_DEPART); q = bloc(rect(.50, .74, .07), -.27, .24, .03, "plastique_ciel").T(repere(P(.96, 2.36, 3.62), UZ, UX))
    q = q + bague(A, t, .205, .26, "noir_satin", 12, .05, .02) + bloc(adouci([(-.10, -.12), (.46, -.12), (.46, .12), (-.10, .12)], .05, 45), -.05, .05, .015, "noir_satin").T(repere(P(1.10, 2.44, 3.86), UZ, UX))
    P1 = souple(C1, .3)
    for h, fin, r, l in ((8.16, "plastique_blanc", .315, .20), (6.75, "noir_satin", .285, .16), (4.75, "noir_satin", .285, .16)): i = int(np.argmin(np.abs(P1[:, 1] - h))); q = q + bague(P1[i], norme(P1[i + 1] - P1[i - 1]), r, l, fin, 12, .03)
    i = int(np.argmin(np.abs(P1[:, 1] - 10.2))); a, b = P1[i], norme(P1[i + 1] - P1[i - 1]); q = q + bague(a, b, .305, .20, "inox", 12, .035)
    return q + boite((-.05, .05), (-.10, .10), (-.62, .02), "inox").T(repere(a + P(-.20, 0, -.20), UZ, UX))


R_FLEX = (.205, .185)                                                                     # rayons du flexible avant et apres l'anneau [M] photo Daher b


def anneaux(C, n, plancher=.10, lisse=5):
    """places des n anneaux d'un flexible, en fractions de sa longueur : serrees la ou il plie dans un de ses etats C, laches ailleurs"""
    s = np.linspace(0, 1, 241); k = np.zeros(len(s))
    for Q in C: L_ = longueur(Q) / longueur(Q)[-1]; t = np.gradient(np.stack([np.interp(s, L_, Q[:, i]) for i in range(3)], 1), axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; k = np.maximum(k, np.linalg.norm(np.gradient(t, axis=0), axis=1))
    k = np.convolve(np.pad(k, lisse, mode="edge"), np.ones(2 * lisse + 1) / (2 * lisse + 1), "valid"); k = k + plancher * k.max(); u = np.r_[0, np.cumsum((k[1:] + k[:-1]) / 2)]; return np.interp(np.linspace(0, 1, n), u / u[-1], s)


def p_flexible():
    Q = MV.courbe(0.0); L_ = longueur(Q); s = anneaux([MV.courbe(v) for v in (0, .25, .5, .75, 1.0)], 2 * MV.N_OS - 1) * L_[-1]; r = np.interp(s, [4.0, 4.9], R_FLEX); return balaye(np.stack([np.interp(s, L_, Q[:, i]) for i in range(3)], 1), r, 12, "flexible_noir", bouts=True, lg=8.0)


def p_valve_haut(): return valve().T(repere(P(mil(1.9) * .5, 17.72, 3.735), UZ, UX))


PLAQUE = P(mil(12.86) + .70, 13.28, 12.86)                                                  # [M] C-GOWX : entre la pointe de la fenetre et la gorge


NBRAS = norme(P(1, 0, -KU))                                                                 # normale a la face exterieure des bras, qui suivent leur plan milieu
def p_plaque_rivets():
    M = repere(PLAQUE, NBRAS, UZ); q = bloc(rect(1.22, .64, .05), 0, .042, .008, "plaque_alu").T(M)
    for a in (-1, 1):
        for b in (-1, 1): q = q + revolution([(.02, .0), (.02, .05), (.055, .038), (.062, 0)], 7, "alu_brosse", seuil=60).T(M @ tra(a * .54, b * .25, 0))
    return q


def p_boulon_verin():
    """boulon creux de l'oeil de tige et noyau de sa rotule, serre dessus : tete devant le bossage, rondelle grise, ecrou crenele dore, goupille ; z local vers l'arriere, origine au centre de l'oeil"""
    M = repere(VT, (0, 0, -1), UY); r = D["verin"] / 2; z0 = VT[2] - .15
    q = revolution([(z0 - .34, 0), (z0 - .34, .27), (z0 - .50, .27), (z0 - .50, .47), (z0 - .47, .50), (z0 - .10, .50), (z0 - .08, .62), (z0 + .03, .62), (z0 + .03, r), (1.03, r), (1.07, r - .04), (1.07, .17), (.60, .17), (.60, 0)], 20, "acier_usine", seuil=25).T(M)
    return q + noyau_(.79, r - .004, .645).T(M) + revolution([(.635, r), (.635, .56), (.72, .56), (.72, .90), (.775, .90), (.79, .88), (.79, r)], 24, "inox", ferme=True).T(M) + creneaux(1.06, .27, r - .01, "cadmium_jaune", e=.10).T(M @ tra(0, 0, .785)) + goup(.50, .14).T(M @ tra(0, 0, 1.0) @ rot("Z", 30))      # grande rondelle grise a distance de l'oeil [M] photo AVEX arriere


# ================================================================== 5. pieces du groupe COULISSE
def p_chrome(): return rond([(HE + 12.40, 0), (HE + 12.40, RC - .02), (HE + 12.42, RC), (9.97, RC), (9.97, 0)], 40, "chrome_dur").T(AXH)


def p_piston():
    """tete du tube coulissant, vue par l'ouverture du haut du fut [P] N101NX, C-GOWX : 10 a 11,5 in au-dessus du bas du fut, jambe detendue"""
    return rh([(9.97, 0), (9.97, 1.82), (10.02, 1.88), (11.16, 1.88), (11.18, 1.83), (11.28, 1.83), (11.30, 1.88), (11.42, 1.88), (11.48, 1.82), (11.48, 1.20), (10.60, 1.14), (10.60, 0)], 18, "train_laque")


def p_fourche(): return forge(champ_fourche, (-2.7, -2.0, -2.6), (5.0, 13.0, 4.0), "JAMBE_FOURCHE", 2350, M=ME)


def p_essieu():
    r, f = G.D_ESSIEU["roulement"] / 2, G.D_ESSIEU["frein"] / 2
    q = rx([(4.60, 0), (4.60, .77), (4.765, .77), (4.785, .75), (4.785, .64), (4.76, .62), (4.76, .16), (4.70, .16), (4.70, 0)], 0, 0, 28, "acier_usine", seuil=25) + rx([(3.36, .40), (3.36, 1.02), (3.45, 1.02), (3.45, .40)], 0, 0, 24, "acier_usine", ferme=True)
    filet = [(x, y) for k in range(2) for x, y in ((-1.88 - .14 * k, r - .01), (-1.95 - .14 * k, r - .055))]
    return q + rx([(3.44, 0), (3.44, f), (2.36, f), (2.30, r + .02), (2.28, r), (-1.72, r), (-1.74, r - .04), (-1.80, r - .04), (-1.82, r - .01)] + filet + [(-2.36, r - .055), (-2.38, r - .08), (-2.38, .44), (-1.30, .42), (-1.30, 0)], 0, 0, 32, "acier_usine", seuil=30)


def p_joint_collier(): return rond([(12.52, RC + .004), (12.52, 1.59), (12.885, 1.59), (12.92, 1.55), (12.935, 1.47), (12.925, RC + .004)], 40, "joint_noir", ferme=True, seuil=60).T(AXH)      # memes facettes que le chrome, qu'il touche : aucun jour clair entre les deux


_az = lambda deg: P(math.cos(math.radians(deg)), 0, math.sin(math.radians(deg)))            # direction horizontale : 0 = exterieur, 90 = avant, 180 = fuselage, 270 = arriere
def p_valve_bas(): n = _az(AZ_VALVE); return valve(base=.46).T(repere(P(0, E_VALVE, 0) + n * 2.23, n, UY))


def mastic(C, o, h, fin):
    """bouchon de mastic modele a la main : contour ferme quelconque, dome irregulier vers le point o"""
    B = np.array(courbe(C, 2)); o = np.array(o, float); n = len(B); t = np.arange(n) * 2 * math.pi / n; V = []
    for e, z, b in ((1.0, -.06, 0), (1.03, .03, 0), (.98, .10, .012), (.84, .17, .026), (.52, h * .93, .034)): V += [(*q, z + b * math.sin(3 * a + 1.0) + .6 * b * math.sin(5 * a)) for q, a in zip(o + (B - o) * e, t)]
    V.append((*o, h)); u = longueur(np.vstack([B, B[:1]])); F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(4) for i in range(n)] + [(4 * n + i, 4 * n + (i + 1) % n, 5 * n) for i in range(n)]
    lu = np.array(V)[:, :2]; w = lambda f: [(u[f[0] % n], -.2), (u[f[0] % n + 1], -.2), (u[f[0] % n + 1], -.08), (u[f[0] % n], -.08)] if f[0] < n else [tuple(lu[i] * 1.1 + 40) for i in f]; q = Piece().ajoute(np.array(V), F, [w(f) for f in F], fin); return garde_sens(q)


def p_bouchons_bas():
    M = repere(P(-.24, 10.44, 2.66), norme(P(0, -.34, .94)), UX); C = ovale(.36, .30, 14); q = mastic([(-.44, -.04), (-.38, -.27), (-.18, -.40), (.06, -.36), (.20, -.16), (.38, .02), (.64, .20), (.58, .31), (.24, .31), (-.10, .30), (-.34, .20)], (-.13, -.06), .24, "caoutchouc_gris").T(M)      # masse grise irreguliere, sa queue vers le haut et l'exterieur [M] photo Daher b
    n = _az(AZ_BOUCHON); M = repere(P(0, E_BOUCHON, 0) + n * 2.12, n, UY); return q + bloc([(x * 1.36, y * 1.26) for x, y in C], -.06, .16, .06, "caoutchouc_noir").T(M) + revolution([(.15, 0), (.15, .14), (.21, .12), (.21, 0)], 12, "caoutchouc_noir").T(M)


def p_axe_bas(): return axe_compas(B0)
def p_bloc_bas():
    """bloc du bas, vis et ecrou du collier P, bouchon noir sur le dessus [M] photo Daher b"""
    c = B0 + P(2.85, .14, 0); q = bloc_dore(B0, 1.86, 3.06, (-.17, .36), .30) + vis6(.24, "cadmium_pale").T(repere(c + P(0, 0, .385), UZ, UX)) + creneaux(.44, .22, .10, "cadmium_pale").T(repere(c + P(0, 0, -.28), (0, 0, -1), UX))
    return q + revolution([(-.05, 0), (-.05, .115), (.27, .115), (.30, .08), (.30, 0)], 10, "acier_usine").T(repere(c + P(0, 0, -.28), (0, 0, -1), UX)) + bloc(ovale(.40, .27, 12), -.03, .17, .08, "caoutchouc_noir").T(repere(B0 + P(2.72, .36, -.02), UY, UX))


def p_pince():
    """collier P : bande de caoutchouc, feuillard, patte serree par la vis du bloc dore"""
    A, t = MV.PINCE, norme(MV.T_PINCE); q = bague(A, t, R_FLEX[1], .56, "caoutchouc_noir", 18, .19, .04) + bague(A, t, R_FLEX[1] + .16, .25, "inox", 18, .055)
    z = B0[2] + .305; c = adouci([(2.62, B0[1] - .08), (3.02, B0[1] - .08), (3.28, A[1] - .125), (3.28, A[1] + .125), (3.02, B0[1] + .36), (2.62, B0[1] + .36)], [.2, .2, .05, .05, .2, .2], 30); q = q + bloc(c, z, z + .075, .015, "inox").T(PUH)
    return q + boite((-.09, .09), (-.12, .12), (-.12, .12), "inox", .02).T(repere(A + P(.42, .04, .06), t, UX)) + vis6(.15, "visserie").T(repere(A + P(.42, .13, .11), norme(P(0, .8, .6)), UX))


def _chemin_fourche():
    """du collier P au raccord du frein, devant la fourche [M] photo Daher b (visee) et AOPA de face (cote u)"""
    e = lambda u, h, d: P(u, h + HE, d); R = loc(G.RACCORD_FREIN); t = norme(MV.T_PINCE); bas = [e(4.09, 5.3, 3.72), e(4.10, 3.9, 3.95)] if R[1] - HE < 3.4 else []
    return np.array([MV.PINCE - t * .10, MV.PINCE + t * .35, e(3.68, 10.95, 3.30), e(3.88, 9.9, 3.13), e(4.02, 8.4, 3.12), e(4.06, 6.8, 3.36)] + bas + [R + P(0, 1.35, -.10), R + P(0, .75, -.02), R])


def p_flexible_bas():
    Q = souple(_chemin_fourche(), .42); L_ = longueur(Q); R = loc(G.RACCORD_FREIN); q = balaye(allege(Q[L_ < L_[-1] - .95], 6, 3.0), R_FLEX[1], 12, "flexible_noir", lg=8.0)
    return q + revolution([(1.10, 0), (1.10, .255), (1.06, .275), (.52, .275), (.49, .24), (.49, .19), (.38, .19), (.38, 0)][::-1], 16, "inox").T(repere(R, UY, UX)) + six_pans(.50, .40, trou=.12, fin="inox", z0=.012, deux_faces=True).T(repere(R, UY, UX))


def p_bagues():
    """bagues bleue et jaune et plaquette marquee du flexible [M] hauteurs : photo Daher b"""
    Q = souple(_chemin_fourche(), .15); q = Piece()
    for h, fin, l, ep in ((6.57, "silicone_bleu", .30, .02), (6.18, "jaune_vif", .44, .018), (5.86, "alu_brosse", .17, .03)): i = int(np.argmin(np.abs(Q[:, 1] - (h + HE)))); q = q + bague(Q[i], norme(Q[i + 1] - Q[i - 1]), R_FLEX[1], l, fin, 14, ep, .006)
    return q


# ================================================================== 6. compas : pieces
def p_compas_h(): return forge(champ_compas_h, (-3.5, -.95, -2.8), (2.3, 5.95, 1.75), "JAMBE_COMPAS_HAUT", 3150, M=MCH, dep=(_compas,))
def p_compas_b(): return forge(champ_compas_b, (-2.3, -.8, -.8), (2.3, 5.95, .8), "JAMBE_COMPAS_BAS", 2000, M=MCB, dep=(_compas,))


FIL_MASSE = [(1.80, .95, -.34), (1.32, 2.05, -.45), (1.24, 2.45, -.42), (1.16, 3.18, -.30), (.88, 3.74, -.20), (.72, 4.12, -.14), (.80, 4.42, -.11), (.875, 4.635, -.09)]      # [M] photo Daher b ; il finit au ras de la bague du sommet, qui tourne dessous ; profondeur [E]


def bagues_pied(M, cx, cotes=(-1, 1)):
    """bagues a collerette des bouts des pieds, repere du compas"""
    q = Piece()
    for s in cotes: q = q + rond([(1.88, .41), (1.88, .565), (1.99, .58), (2.005, .565), (2.005, .41)], 26, "acier_sombre", ferme=True).T(repere((cx, 0, 0), (s, 0, 0), UY))
    return q.T(M)


def vis_levier():
    """cordon noir autour de la platine du levier et sa vis de fixation [P] photo Daher e"""
    c = [(.705 * math.sin(t), -.705 * math.cos(t)) for t in np.linspace(-1.75, 1.75, 15)] + [(.505 * math.sin(t) - .06, .44 - .505 * math.cos(t)) for t in np.linspace(1.75, 2 * math.pi - 1.75, 11)]
    return bloc([(x, y) for x, y in c], 1.70, 1.765, 0, "noir_satin").T(MCH @ repere(O, (-1, 0, 0), UZ)) + revolution([(0, 0), (0, .17), (.40, .17), (.44, .13), (.44, 0)], 10, "anodise_noir").T(MCH @ repere((-1.80, .62, -.46), (-1, 0, 0), UY))


def vis_toile(M, cx): return revolution([(0, 0), (0, .165), (.12, .165), (.12, .09), (.05, .09), (.05, 0)], 10, "bronze").T(M @ repere((VIS_TOILE[0] + cx, VIS_TOILE[1], -.05), UZ, UY))


def p_bagues_h():
    """bagues des pieds, vis laiton de la toile, fil de masse du compas superieur (vers le bout fuselage du sommet)"""
    f = FIL_MASSE; return bagues_pied(MCH, -DU, (1,)) + vis_toile(MCH, -DU) + vis_levier() + balaye(allege(souple(f, .12), 11, .9), .03, 5, "gaine_noire").T(MCH) + bloc(rect(.24, .20), -.05, .03, 0, "inox").T(MCH @ repere((1.80, .90, -.30), (0, 0, -1), UX))


def p_bagues_b(): return bagues_pied(MCB, DU) + vis_toile(MCB, DU)


def p_sommet():
    """empilage du sommet, le long de u : bague acier percee, collier sombre entre les oreilles, chapeau court : bande claire puis bout arrondi mat et sombre ; boulon [M] photo Daher b"""
    M = MJ @ repere(S0 + P(DS, 0, 0), UX, UY); q = revolution([(-.70, 0), (-.70, .125), (-.895, .125), (-.895, .235), (-.875, .255), (-.835, .255), (-.835, .315), (-.855, .335), (-.855, .44), (-.83, .53), (-.78, .565), (-.66, .565), (-.62, .53), (-.62, 0)], 24, None, fins=["interieur_noir"] * 2 + ["acier_usine"] * 3 + ["noir_satin"] * 2 + ["acier_usine"] * 6, seuil=25).T(M)
    q = q + revolution([(-.155, .37), (-.155, .61), (-.13, .645), (-.06, .645), (-.045, .60), (.045, .60), (.06, .645), (.13, .645), (.155, .61), (.155, .37)], 32, None, fins=["acier_sombre"] * 4 + ["acier_usine"] + ["acier_sombre"] * 5, ferme=True, seuil=25).T(M)
    q = q + rond([(.62, 0), (.62, .55), (.65, .565), (.72, .565), (.74, .505), (.92, .50), (.94, .475), (1.12, .44), (1.26, .36), (1.35, .25), (1.40, .12), (1.415, 0)], 24, None, fins=["acier_usine"] * 6 + ["acier_phosphate"] * 5, seuil=32).T(M)
    return q + revolution([(-.63, 0), (-.63, .30), (.63, .30), (.63, 0)], 12, "acier_usine").T(M)


# ================================================================== 7. verin de train (repere : z le long de l'axe depuis l'oeil fixe, x vers le haut, y vers l'avant ; longueurs mesurees sur la vue de profil AVEX, verin rentre de 19,33 in)
ZV = (G.VERIN_TIGE0 - G.VERIN_FIXE) / np.linalg.norm(G.VERIN_TIGE0 - G.VERIN_FIXE); MV_ = repere(G.VERIN_FIXE, ZV, UY); LV = float(np.linalg.norm(G.VERIN_TIGE0 - G.VERIN_FIXE)); LR = 19.33
PZX = np.array([[0, 1.0, 0, 0], [0, 0, 1.0, 0], [1.0, 0, 0, 0], [0, 0, 0, 1.0]])           # contour (z, x) extrude suivant y
PZY = np.array([[0, 0, 1.0, 0], [0, -1.0, 0, 0], [1.0, 0, 0, 0], [0, 0, 0, 1.0]])          # contour (z, -y) extrude suivant x
RI = .56                                                                                  # passage interieur de la tige


def rz(profil, n, fin, **k): return revolution(profil, n, fin, **k).T(MV_)
def raccord(r, fin="inox"):
    """ecrou de raccord hydraulique et sa manchette, axe z, entree en z = 0"""
    return six_pans(3.3 * r, 1.75 * r, fin=fin) + revolution([(1.6 * r, r * 1.3), (3.05 * r, r * 1.3), (3.2 * r, r * 1.0)], 10, fin)


def coq(profil, n, fin, **k): return rz([(profil[0][0], RI)] + list(profil) + [(profil[-1][0], RI)], n, fin, **k)      # ouvert au dedans, contre la tige
def xv(x, y, z, d, h=None): return MV_ @ repere((x, y, z), d, h if h is not None else (UZ if abs(norme(np.array(d, float))[0]) > .9 else UX))
def tv(L_): return [(MV_ @ np.r_[np.array(p, float), 1])[:3] for p in L_]


def oeil(C, r, demi, zc, fin):
    """plaque d'oeil percee, contour (z, x)"""
    return bloc(C, -demi, demi, .045, fin, bas=.045, trous=[[(zc + r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 22, endpoint=False)]]).T(MV_ @ PZX)


def arc(zc, R, a0, a1, n): return [(zc + R * math.cos(math.radians(t)), R * math.sin(math.radians(t))) for t in np.linspace(a0, a1, n)]


def noyau_(R, r, b):
    """noyau spherique perce, de demi-largeur b, autour de z"""
    k = ((R * .80) ** 2 - (r + .06) ** 2) / b ** 2; return revolution([(-b, r)] + [(z, math.sqrt((R * .80) ** 2 - z * z * k)) for z in np.linspace(-b, b, 5)] + [(b, r)], 28, "inox_poli", ferme=True, seuil=50)


def rotule_(zc, R, r, demi, noyau=True):
    """rotule : bague exterieure sertie et, s'il ne tourne pas avec une autre piece, son noyau"""
    M = MV_ @ tra(0, 0, zc) @ repere(O, UY, UX); q = revolution([(-demi - .010, R * .79), (-demi - .010, R + .005), (demi + .010, R + .005), (demi + .010, R * .79)], 32, "acier_usine", ferme=True).T(M)
    return q + noyau_(R, r, demi + .02).T(M) if noyau else q


def p_verin_corps():
    """corps arriere (oeil fixe) et corps avant, nez de presse-etoupe, plages des boitiers"""
    g = "verin_gris"; t = 37.0 + math.degrees(math.acos(1.315 / math.hypot(1.46, 1.10))); q = oeil([(1.46, -1.10), (1.46, 1.10)] + arc(0, 1.315, t, 360 - t, 24), .80, .50, 0, g)
    q = q + coq([(1.36, 1.05), (1.36, 1.10), (1.40, 1.14), (5.50, 1.14), (5.53, 1.10)], 44, g) + rz([(1.30, 0), (1.30, .98), (1.44, .98), (1.44, 0)], 16, g)
    q = q + coq([(12.80, 1.08), (12.80, 1.13), (12.86, 1.16), (12.95, 1.185), (15.82, 1.185), (15.90, 1.10)], 44, g) + coq([(15.80, .80), (16.62, .80), (16.76, .70), (16.80, .60)], 36, g)
    q = q + film(MV_, math.degrees(math.atan2(.94, -.35)), (1.645, 4.195), 1.32, 1.153, 5, "alu_brosse")      # plaque Hydro Leduc
    for a in (60, 180, 300): q = q + bloc([(15.86, .70), (16.62, .70), (16.62, .84), (16.50, .92), (16.05, 1.12), (15.86, 1.12)], -.12, .12, .03, g, bas=.03).T(MV_ @ rot("Z", a) @ PZX)      # goussets du nez
    for z, l in ((3.18, 1.45), (14.10, 1.35)): q = q + bloc([(z - l / 2 - .14, .70), (z + l / 2 + .14, .70), (z + l / 2, 1.18), (z + l / 2, 1.26), (z - l / 2, 1.26), (z - l / 2, 1.18)], -.52, .52, .05, g, bas=.05).T(MV_ @ PZX)      # plages des boitiers
    return garde_sens(q)


def p_verin_tube(): return coq([(5.95, .86), (5.98, .88), (11.42, .88), (11.45, .86)], 44, "verin_bronze")


def p_verin_bagues():
    """bride six pans, bagues claires, fil frein"""
    q = six_pans(2.30, .46, trou=.60, fin="alu_brosse", deux_faces=True, n_trou=12).T(MV_ @ tra(0, 0, 5.56)) + coq([(5.42, 1.09), (5.45, 1.165), (5.55, 1.165), (5.59, 1.10)], 40, "alu_brosse")
    q = q + coq([(11.34, .94), (11.34, 1.06), (11.38, 1.10), (11.62, 1.10), (11.64, 1.06), (11.69, 1.06), (11.71, 1.115), (12.78, 1.115), (12.83, 1.06)], 44, "alu_brosse")
    return q + rz([(11.665 + .03 * math.sin(t), 1.075 + .03 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 3, endpoint=False)], 30, "inox", ferme=True)


def p_verin_contacts():
    """boitiers des contacts : train rentre (arriere, couche) et train verrouille sorti (avant, a tourelle)"""
    b = "gris_boitier"; q = Piece()
    for z, l in ((3.18, 1.45), (14.10, 1.35)):
        q = q + bloc([(a + z, c) for a, c in rect(l + .02, 1.06, .10)], 1.235, 1.37, .025, b).T(MV_ @ PZY)
        for a in (-1, 1):
            for c in (-1, 1): q = q + revolution([(0, 0), (0, .125), (.105, .125), (.125, .10), (.125, 0)], 6, "bronze").T(xv(1.35, c * .40, z + a * (l / 2 - .13), UX, UY))
    # boitier arriere : bloc couche, sortie de cable vers l'avant
    q = q + bloc(rect(1.02, .62, .10), 0, .42, .06, b).T(xv(1.34, 0, 3.12, UX, UZ)) + revolution([(-.05, 0), (-.05, .20), (.10, .20), (.10, .235), (.24, .235), (.24, .17), (.52, .17), (.52, 0)], 16, "inox").T(xv(1.56, 0, 3.62, UZ))
    # boitier avant : fonderie, tourelle verticale a vis fendue, connecteur vertical a bague noire [P] photo Daher e
    q = q + bloc(adouci([(-.56, -.34), (.30, -.34), (.52, -.16), (.52, .16), (.30, .34), (-.56, .34)], .10, 30), 0, .56, .07, b).T(xv(1.34, 0, 14.12, UX, UZ))
    q = q + revolution([(.45, 0), (.45, .27), (.86, .25), (.88, .225), (.905, .255), (1.02, .255), (1.05, .225), (1.05, 0)], 20, b, seuil=25).T(xv(1.36, 0, 14.38, UX, UZ)) + boite((-.20, .20), (-.022, .022), (1.03, 1.062), "acier_sombre").T(xv(1.36, 0, 14.38, UX, UZ) @ rot("Z", 25))
    return q + revolution([(-.05, 0), (-.05, .19), (.14, .19), (.14, .245), (.30, .25), (.30, 0)], 16, "inox").T(xv(1.88, 0, 13.74, UX, UZ)) + revolution([(.27, 0), (.27, .27), (.31, .29), (.56, .29), (.60, .27), (.60, 0)], 16, "noir_satin").T(xv(1.88, 0, 13.74, UX, UZ)) + revolution([(.55, 0), (.55, .165), (.98, .165), (1.02, .13), (1.02, 0)], 14, "bronze").T(xv(1.88, 0, 13.74, UX, UZ))


def p_verin_bouchons():
    q = Piece()
    for z, a in ((2.18, 26), (15.32, 14), (15.05, 188)): q = q + revolution([(1.06, 0), (1.06, .21), (1.215, .21), (1.235, .17), (1.30, .17), (1.33, .13), (1.33, 0)], 12, "noir_satin").T(MV_ @ tra(0, 0, z) @ rot("Z", a) @ repere(O, UX, UY))
    return q


def _al(P_, a=9): return allege(souple(P_, .3), a, 3.5)                                    # trajet lisse, points seulement dans les coudes


YH = -.80                                                                                 # les flexibles hydrauliques courent en haut et vers l'arriere du verin
def p_verin_valve():
    """bloc de la valve selectrice, bossage et coude de l'orifice avant, raccords"""
    q = bloc(rect(1.16, 1.02, .09), 0, 1.24, .07, "alu_brosse").T(xv(.92, -.52, 1.98, UX, UZ)) + chc(.30, "visserie", 14).T(xv(1.72, -.52, 1.42, (0, 0, -1)))
    for y, z in ((-.18, 2.42), (-.86, 2.42), (-.18, 1.54), (-.86, 1.54)): q = q + six_pans(.27, .13, fin="visserie").T(xv(2.14, y, z, UX))
    q = q + raccord(.16, "inox").T(xv(1.50, YH, 2.52, UZ)) + revolution([(-.4, 0), (-.4, .27), (.02, .27), (.04, .25), (.04, 0)], 18, "verin_gris").T(xv(1.12, YH, 13.32, UX)) + raccord(.16, "inox").T(xv(1.13, YH, 13.32, UX))
    return q + tuyau(tv([(1.60, YH, 13.32), (2.02, YH, 13.32), (2.02, YH, 12.72)]), .13, .30, 8, "inox") + raccord(.16, "inox").T(xv(2.02, YH, 12.86, (0, 0, -1))) + raccord(.16, "inox").T(xv(2.13, -.44, 1.98, UX)) + tuyau(tv([(2.55, -.44, 1.98), (2.96, -.44, 1.98), (2.96, -.44, 1.40)]), .13, .30, 8, "inox") + raccord(.16, "inox").T(xv(2.96, -.44, 1.52, (0, 0, -1)))


def p_verin_flexibles():
    """flexible hydraulique de l'orifice avant au bloc arriere, bagues jaune et bleue"""
    A = _al(tv([(2.02, YH, 12.40), (1.98, YH - .02, 11.6), (1.62, YH - .06, 10.2), (1.36, YH - .10, 8.4), (1.36, YH - .10, 6.4), (1.48, YH - .04, 4.6), (1.50, YH, 3.02)])); return balaye(A, .17, 12, "flexible_noir") + _bagues_v(A)


def _bagues_v(Q): return somme([bague(*au_long(Q, d), .17, .16, f, 9, .022, .005) for d, f in ((.62, "silicone_bleu"), (.44, "jaune_vif"))])


def p_flexible_verin():
    """flexible du coude de la valve selectrice au tuyau fixe, derriere la poche : un bout suit le verin, l'autre ne bouge pas"""
    Q = MV.courbe_v(0.0); L_ = longueur(Q); s = np.linspace(0, L_[-1], 12); R = np.stack([np.interp(s, L_, Q[:, i]) for i in range(3)], 1); return balaye(R, .17, 12, "flexible_noir", lg=8.0) + _bagues_v(Q) + raccord(.17, "inox").T(repere(Q[-1], MV.T_TUYAU_V, UY))


def _sur(A, p):
    """point de la ligne A le plus proche de p : un fil secondaire y rejoint son faisceau"""
    Q = np.concatenate([np.linspace(a, b, 9) for a, b in zip(A, A[1:])]); return Q[np.linalg.norm(Q - np.asarray(p, float), axis=1).argmin()]


def p_verin_faisceau():
    """faisceau des contacts : gaines noires, connecteur multibroche et sa bague rouge, fil gaine en spirale"""
    g = "gaine_noire"; A = _al(tv([(2.86, 0, 13.74), (3.08, .02, 13.62), (3.10, .06, 13.20), (2.60, .14, 12.3), (1.95, .20, 11.4), (1.42, .24, 10.4), (1.22, .24, 9.4)]), 14); q = balaye(A, .125, 7, g) + balaye(_al(tv([(1.56, 0, 4.05), (1.54, .06, 4.7), (1.36, .22, 5.6), (1.20, .30, 6.8), (1.20, .26, 7.6)]), 12), .125, 7, g)
    B = _al(tv([(1.24, .20, 9.6), (1.27, .22, 8.2), (1.22, .24, 7.0), (1.40, .34, 5.8), (1.72, .46, 4.8), (2.06, .52, 4.0), (2.42, .42, 3.0), (2.62, .24, 2.0), (2.80, .21, 1.60), (2.96, .19, 1.15), (3.04, .18, .70), (3.05, .18, .20)])); q = q + balaye(B, np.interp((B - G.VERIN_FIXE) @ ZV, [1.15, 1.65], [.13, .22]), 10, g)      # au bout, la gaine s'amincit et coulisse dans le fourreau fixe du puits quand le verin bascule [E]
    q = q + revolution([(0, 0), (0, .265), (.17, .25), (.17, .295), (.52, .295), (.55, .24), (.95, .21), (1.15, .19), (1.45, .13), (1.45, 0)], 12, None, fins=["soute_kaki"] * 6 + [g] * 3, seuil=30).T(xv(1.12, .82, 8.35, UZ)) + revolution([(-.36, 0), (-.36, .20), (-.30, .235), (.02, .235), (.02, 0)], 12, "manchon_rouge").T(xv(1.12, .82, 8.35, UZ))
    q = q + balaye(_al(tv([(1.12, .82, 9.75), (1.16, .74, 10.25)]) + [_sur(A, tv([(1.80, .21, 11.15)])[0])], 14), .11, 7, g) + balaye(_al(tv([(1.12, .82, 8.02), (1.16, .70, 7.4), (1.22, .40, 6.8)]), 14), .11, 7, g)
    h = [((.925 if 5.9 < z < 11.3 else 1.19) * math.cos(a), (.925 if 5.9 < z < 11.3 else 1.19) * math.sin(a), z) for z, a in ((4.2 + 8.2 * k / 28, math.radians(200 + 360 * 2.3 * k / 28)) for k in np.linspace(0, 28, 24))]
    return q + balaye(np.array(tv(h)), .042, 3, "plastique_blanc")


def lien(p, d, r, tete, fin="plastique_blanc", l=.16, ep=.035):
    """collier de serrage en nylon : ruban et tete"""
    return (revolution([(-l / 2, r * .97), (-l / 2, r + ep), (l / 2, r + ep), (l / 2, r * .97)], 12 if r > .5 else 8, fin) + boite((r - .01, r + .15), (-.12, .12), (-l * .72, l * .72), fin)).T(repere(p, d, tete))


def p_verin_ligatures():
    """ligatures blanches"""
    q = Piece(); T_ = lambda p: tv([p])[0]
    for z, r, a in ((5.02, 1.135, 200), (6.50, .88, 25), (8.05, .88, 160), (10.55, .88, 30), (12.25, 1.115, 205)): q = q + lien((0, 0, 0), (0, 0, 1), r, (math.cos(math.radians(a)), math.sin(math.radians(a)), 0)).T(MV_ @ tra(0, 0, z))
    for a, b in (((1.24, .235, 7.4), (1.27, .22, 8.2)), ((1.72, .46, 4.8), (1.40, .34, 5.8)), ((2.42, .42, 3.0), (2.06, .52, 4.0)), ((2.62, .22, 2.0), (2.42, .42, 3.0))): q = q + lien(T_(a), norme(T_(b) - T_(a)), .225, (.2, 1, .3), l=.15, ep=.03)
    return q


def p_verin_rotule_fixe(): return rotule_(0, .80, D["verin"] / 2 + .012, .50)


ZT = LV - (LR - 17.55)                                                                    # bout visible de la tige, contre l'ecrou dore
def p_verin_tige():
    z0 = 15.35; return rz([(z0, 0), (z0, RI - .04), (z0 + .5, RI - .04), (z0 + .52, .5025), (ZT - .16, .5025), (ZT - .14, .485), (ZT - .11, .485), (ZT - .09, .5025), (ZT - .02, .5025), (ZT, .4825), (ZT, 0)], 36, "chrome")


def p_verin_oeil_tige():
    """oeil de tige dore, filetage, contre-ecrou, rondelle frein a languette rabattue"""
    g = "or_verin"; a, R = 180 - 40, 1.13; p, b = arc(LV, R, a, a, 1)[0], (LV - 1.10, .46); t = lambda s: [((1 - k) ** 2 * p[0] + 2 * k * (1 - k) * (LV - .98) + k * k * b[0], s * ((1 - k) ** 2 * p[1] + 2 * k * (1 - k) * .50 + k * k * b[1])) for k in (.2, .4, .6, .8, 1)]
    q = oeil(arc(LV, R, -a, a, 25) + t(1) + t(-1)[::-1], .79, .50, LV, g) + rz([(ZT - .02, 0), (ZT - .02, .40), (ZT + .60, .40), (ZT + .63, .47), (ZT + .75, .47), (ZT + .75, 0)], 24, g)
    q = q + six_pans(1.20, .30, trou=.38, fin="cadmium_jaune", deux_faces=True, n_trou=12).T(MV_ @ tra(0, 0, ZT + .10) @ rot("Z", 30)) + rz([(ZT + .015, .38), (ZT + .015, .60), (ZT + .075, .60), (ZT + .075, .38)], 24, "inox", ferme=True)
    return q + boite((-.86, -.52), (-.17, .17), (ZT + .02, ZT + .07), "inox", .015).T(MV_) + boite((-.70, -.64), (-.15, .15), (ZT + .05, ZT + .36), "inox", .012).T(MV_)


def p_verin_rotule_tige(): return rotule_(LV, .79, D["verin"] / 2 + .012, .50, False)


# ================================================================== 8. liste
def pieces():
    L_ = []; I = np.eye(4)      # ouvert=1 : bagues, raccords et corps de verin enfiles sur un tuyau ou une tige, leurs bords sont noyes dedans

    def a(nom, p, g, lib, ref, ecl, T=None, **k):
        q = p if hasattr(p, "data") else propre(p).T(MJ if T is None else T)
        if getattr(p, "sens", False): garde_sens(q)                 # nappe ouverte : elle garde ses faces vers l'exterieur, le simulateur ne dessine que celles-la
        if nom in ("CONDUIT_FREIN", "CONDUIT_CONTACTEUR", "VERIN_FAISCEAU"): q.angle = 54.0      # gaines rondes de 7 a 10 cotes : pas d'arete dure le long du tube
        L_.append(dict(p=q, nom="JAMBE_" + nom, os_=g, libelle=lib, ref=ref, eclate=ecl, atlas="J", **k))
    a("FUT", p_fut(), "JAMBE", "Fût forgé de la jambe gauche, avec ses deux bras et ses tourillons", "[M] photo Daher b, C-GOWX redressée, AOPA de face ; ouverture du haut : [M] bord extérieur C-GOWX, [P] N101NX (pas vue sur un 960)", (0, 0, 0), densite=1.05)
    a("TOURILLONS", p_tourillons(), "JAMBE", "Tourillons avant et arrière : l'axe sur lequel la jambe pivote", "[M] diamètres des cotes ; [E] bouts et écrou", (0, 6, 4), densite=.6)
    a("RACLEUR", p_racleur(), "JAMBE", "Racleur et joint au pied du fût : ils essuient le tube chromé", "[P] photo Daher b", (0, -4, 0))
    a("VIS_FUT", p_vis_fut(), "JAMBE", "Vis laiton de l'âme et graisseur de la patte du compas", "[P] photo Daher b", (-4, 0, 0), niv=1)
    a("FILM_PLACARD", film(AXH, math.degrees(math.atan2(-.035, -.9994)), (.32, 1.12), 2.05, 2.252, 7, "train_laque"), "JAMBE", "Placard de pression des pneus, collé sur le fût", "[P] photo Daher b", (0, 0, 0), niv=1, ouvert=1)
    a("BOUCHON_HAUT", p_bouchons(), "JAMBE", "Bouchon de caoutchouc sur la patte du compas supérieur", "[P] photos Daher b et e", (0, 0, 5), niv=1)
    a("AXE_COMPAS_HAUT", p_axe_haut(), "JAMBE", "Axe creux du compas supérieur et ses rondelles", "[M] photo Daher b", (-7, 0, 6))
    a("BLOC_COMPAS_HAUT", p_bloc_haut(), "JAMBE", "Chape cadmiée au bout de l'axe : elle porte la bielle de la porte de jambe", "[M] photo Daher e : 1,07 in sur 0,67 ; [P] photo Daher b ; [E] fente et face arrière", (9, 0, 6))
    a("BIELLE_NOYAU", p_noyau_bielle(), "JAMBE", "Boulon de la chape et noyau de rotule : l'embout de la bielle de porte pivote dessus", "[P] tête : photos Daher b et e ; [E] noyau et écrou", (9, 0, 11), ouvert=1)
    a("CONTACTEUR", p_contacteur(), "JAMBE", "Équerre du contacteur avion au sol, vissée derrière le fût", "[M] AVEX arrière, AOPA de face ; [E] position avant-arrière à .4 in près", (8, 0, 0))
    a("CONTACTEUR_POUSSOIR", p_poussoir(), "JAMBE", "Contacteur avion au sol : le levier du compas touche son poussoir quand l'amortisseur est détendu", "[P] photos Daher b et e, AVEX arrière ; [E] détail", (8, -2, 0), niv=1)
    a("CONDUIT_FREIN", p_conduit(), "JAMBE", "Conduit annelé du frein, fixé devant le fût", "[M] photo Daher b ; [E] trajet au-dessus de la fenêtre", (5, 3, 9))
    a("CONDUIT_CONTACTEUR", p_conduit_elec(), "JAMBE", "Conduit électrique du contacteur, qui passe par l'extérieur du fût", "[M] AOPA de face ; [E] profondeur", (11, 2, 4))
    a("COLLIERS_FUT", p_colliers(), "JAMBE", "Cale bleu clair et colliers des conduits", "[P] photos Daher b et e", (7, 0, 11), ouvert=1)
    a("FLEXIBLE_FREIN", p_flexible(), "FLEXIBLE_FREIN", "Flexible de frein : boucle libre qui suit l'enfoncement de l'amortisseur", "[P] photos Daher b et e", (6, 0, 13), densite=1.1)
    a("VALVE_HAUT", p_valve_haut(), "JAMBE", "Valve de gonflage du haut du fût, bouchon jaune", "[P] C-GOWX, N101NX", (0, 2, 9), niv=2)
    a("PLAQUE_BRAS", p_plaque_rivets(), "JAMBE", "Plaque d'identification rivetée au sommet des bras", "[P] C-GOWX", (6, 0, 4), niv=1, densite=1.4)
    a("BOULON_VERIN", p_boulon_verin(), "JAMBE", "Boulon creux de l'œil de tige du vérin, écrou crénelé doré et goupille", "[P] photo AVEX arrière", (0, 0, -9), densite=.75)
    a("CHROME", p_chrome(), "COULISSE", "Tube coulissant chromé de l'amortisseur", "[M] diamètre 2,70 in, photo Daher b", (0, -9, 0))
    a("PISTON", p_piston(), "COULISSE", "Tête du tube coulissant, visible par l'ouverture arrière du fût", "[P] N101NX, C-GOWX ; [E] gorges", (0, 14, 0), densite=.5)
    a("FOURCHE", p_fourche(), "COULISSE", "Collier et demi-fourche extérieure qui portent la roue", "[M] cotes de la fourche, AOPA de face, photo Daher b", (0, -13, 0), densite=1.05)
    a("ESSIEU", p_essieu(), "COULISSE", "Essieu creux et son bout fileté, côté fuselage", "[M] diamètres Parker 40-489 ; [E] bout et alésage", (-12, -13, 0), ME, densite=.5)
    a("JOINT_COLLIER", p_joint_collier(), "COULISSE", "Joint noir entre le tube chromé et le collier", "[P] photo Daher b", (0, -11, 0), ME)
    a("VALVE_BAS", p_valve_bas(), "COULISSE", "Valve de gonflage du collier, bouchon jaune", "[P] photo AVEX arrière", (-6, -13, -5), ME, niv=2)
    a("BOUCHONS_BAS", p_bouchons_bas(), "COULISSE", "Bouchons de caoutchouc du collier", "[P] photos Daher b, AVEX arrière", (0, -15, 5), ME, niv=1)
    a("AXE_COMPAS_BAS", p_axe_bas(), "COULISSE", "Axe creux du compas inférieur et ses rondelles", "[M] photo Daher b", (-7, -13, 6))
    a("BLOC_COMPAS_BAS", p_bloc_bas(), "COULISSE", "Bloc cadmié au bout de l'axe bas : il porte le collier du flexible", "[P] photos Daher b et e", (9, -13, 6))
    a("COLLIER_FLEXIBLE", p_pince(), "COULISSE", "Collier à patte du flexible de frein", "[P] photos Daher b et e", (11, -13, 9), ouvert=1)
    a("FLEXIBLE_FOURCHE", p_flexible_bas(), "COULISSE", "Flexible de frein devant la fourche et son embout serti", "[M] photo Daher b", (8, -14, 9))
    a("BAGUES_FLEXIBLE", p_bagues(), "COULISSE", "Bagues bleue et jaune du flexible et sa plaquette", "[M] photo Daher b", (8, -14, 9), niv=1, ouvert=1)
    a("COMPAS_HAUT", p_compas_h(), "COMPAS_H", "Compas supérieur forgé, avec l'anneau guide du flexible et le levier du contacteur", "[M] photo Daher b ; [P] levier : photo Daher e", (0, 0, 9), densite=1.25)
    a("COMPAS_BAS", p_compas_b(), "COMPAS_B", "Compas inférieur forgé : il empêche la roue de tourner autour du tube", "[M] photo Daher b", (0, -10, 9), densite=1.25)
    a("BAGUES_HAUT", p_bagues_h(), "COMPAS_H", "Bagues des pieds, vis et fil de masse du compas supérieur", "[P] photo Daher b", (0, 0, 9), I, niv=1)
    a("BAGUES_BAS", p_bagues_b(), "COMPAS_B", "Bagues des pieds et vis du compas inférieur", "[P] photo Daher b", (0, -10, 9), I, niv=1)
    a("SOMMET_COMPAS", p_sommet(), "COMPAS_B", "Boulon du sommet des compas : bagues d'acier et chapeau", "[M] photo Daher b", (4, -5, 14), I)
    a("VERIN_CORPS", p_verin_corps(), "VERIN_CORPS", "Corps du vérin de train : il rentre la jambe et la verrouille sortie", "[M] vue de profil AVEX", (0, 0, -12), I, ouvert=1)
    a("VERIN_TUBE", p_verin_tube(), "VERIN_CORPS", "Tube bronze du vérin de train", "[M] vue de profil AVEX", (0, 0, -12), I, ouvert=1)
    a("VERIN_BAGUES", p_verin_bagues(), "VERIN_CORPS", "Bride à six pans et bagues d'assemblage du vérin", "[M] vue de profil AVEX", (0, 0, -12), I, ouvert=1)
    a("VERIN_CONTACTS", p_verin_contacts(), "VERIN_CORPS", "Boîtiers des contacts : train verrouillé sorti, train rentré", "[P] AVEX, photo Daher e", (0, 4, -12), I)
    a("VERIN_BOUCHONS", p_verin_bouchons(), "VERIN_CORPS", "Orifices bouchonnés du vérin", "[P] AVEX", (0, 3, -12), I, niv=1)
    a("VERIN_VALVE", p_verin_valve(), "VERIN_CORPS", "Valve sélectrice et raccords hydrauliques du vérin", "[P] AVEX, N101NX ; [E] coudes", (0, 5, -15), I, ouvert=1)
    a("VERIN_FLEXIBLES", p_verin_flexibles(), "VERIN_CORPS", "Flexible hydraulique du vérin, de l'orifice avant à la valve", "[P] N101NX ; [E] trajet", (0, 7, -15), I, ouvert=1)
    a("FLEXIBLE_VERIN", p_flexible_verin(), "FLEXIBLE_VERIN", "Flexible hydraulique entre la valve du vérin, qui bascule, et la tuyauterie fixe", "[E] trajet ; [P] bagues : N101NX", (-3, 7, -15), I, ouvert=1)
    a("VERIN_FAISCEAU", p_verin_faisceau(), "VERIN_CORPS", "Faisceau électrique du vérin et son connecteur", "[P] AVEX, photo Daher e ; [E] trajet", (0, 6, -12), I, ouvert=1)
    a("VERIN_LIGATURES", p_verin_ligatures(), "VERIN_CORPS", "Ligatures blanches du faisceau", "[P] AVEX", (0, 0, -12), I, niv=1, ouvert=1)
    a("VERIN_ROTULE_FIXE", p_verin_rotule_fixe(), "VERIN_CORPS", "Rotule de l'œil fixe du vérin, sur le longeron arrière", "[M] AVEX", (0, 0, -8), I)
    a("VERIN_TIGE", p_verin_tige(), "VERIN_TIGE", "Tige chromée du vérin de train", "[M] AVEX", (0, 0, -12), I)
    a("VERIN_OEIL", p_verin_oeil_tige(), "VERIN_TIGE", "Œil de tige doré, contre-écrou et rondelle frein", "[M] AVEX", (0, 0, -12), I)
    a("VERIN_ROTULE_TIGE", p_verin_rotule_tige(), "VERIN_TIGE", "Rotule de l'œil de tige, sur le bossage du fût", "[M] AVEX", (0, 0, -15), I)
    return L_


# ================================================================== 9. etiquettes
def _d(nom, sur, o, n, x, l, h, libelle, ref, **k): return dict(nom=nom, sur=sur, o=tuple(float(v) for v in o), n=tuple(float(v) for v in n), x=tuple(float(v) for v in x), l=l, h=h, forme="rect", libelle=libelle, ref=ref, **k)


_np, _nc = P(-.9994, 0, .035), _az(AZ_PLAQUE); _nv = lambda v: MV_[:3, :3] @ norme(np.array(v, float))
DECORS = [
    _d("placard_pression", "JAMBE_FILM_PLACARD", BASE + P(0, .72, 0) + _np * 2.252, _np, np.cross(UY, _np), 2.05, .80, "Placard : pression des pneus du train principal", "[P] photo Daher b"),
    _d("plaque_verin", "JAMBE_VERIN_CORPS", tv([(-.4023, 1.0805, 2.92)])[0], _nv((-.35, .94, 0)), _nv((0, 0, 1)), 2.55, 1.32, "Plaque du vérin de train Hydro Leduc", "[P] AVEX"),
    _d("plaque_collier", "JAMBE_FOURCHE", G.ESSIEU + P(0, E_PLAQUE, 0) + _nc * 2.17, _nc, np.cross(UY, _nc), 1.26, .82, "Plaque du tube coulissant, à bord noir", "[P] photo AVEX arrière"),
    _d("plaque_bras", "JAMBE_PLAQUE_BRAS", BASE + PLAQUE + .047 * NBRAS, NBRAS, (0, 0, -1), 1.0, .54, "Plaque d'identification de la jambe", "[P] C-GOWX", plat="mediane"),
]

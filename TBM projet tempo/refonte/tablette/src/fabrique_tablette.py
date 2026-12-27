# -*- coding: utf-8 -*-
"""Fabrique TBM960_TABLETTE_LOD0..3 : support pose sur la glace du pilote, tablette mobile, logement de la planche.
python fabrique_tablette.py [dossier de sortie] [fichier de place .json] [niveaux]
Le depliage du niveau 0 est lu dans travail/uv_tablette.npz et les planches 2048 dans <sortie>/texture. Si la forme change (« planche a refaire »), dans l'ordre :
  python fabrique_tablette.py ... (ecrit travail/a_cuire.pkl) ; blender --background --python cuit_tablette.py -- <travail> ; python peint_tablette.py <sortie>/texture ; python fabrique_tablette.py ..."""
import json, os, pickle, subprocess, sys
import numpy as np
import geo as G, pose as P, pieces_tab as Q, leger as L, coque as CO
from gltf_ecrit import Doc
from gltf_np import Modele
ICI = os.path.dirname(os.path.abspath(__file__)); TRAV = os.path.join(ICI, "..", "travail"); DUREE = 100 / 30.; NOM = "TBM960_TABLETTE"; NIV = 4
gr = lambda p: np.round(np.asarray(p, float) * 4096) / 4096                       # translations des noeuds : multiples de 2^-12 m

# ------------------------------------------------------------------ logement de la planche (metres, repere des modeles)
FACE, FOND = -2.8956, -2.86639                                                    # face de la planche ; fond actuel du creux
PENTE = np.radians(5.); SORT = .013; XS = -.268; YF = .4733                       # inclinaison vers l'avant ; depassement ; milieu ; hauteur du plan moyen au fond du creux
rs, gs, us = np.array([0, -np.sin(PENTE), np.cos(PENTE)]), np.array([0, -np.cos(PENTE), -np.sin(PENTE)]), np.array([1., 0, 0])
AS = np.stack([rs, gs, us], 1); za = FACE - SORT; CS = np.array([XS, YF - (za - FOND) * np.tan(PENTE), za]) + rs * .130 - gs * -.0003
DL, HL, PL = .0945, .0075, .1345                                                  # demi-largeur, demi-hauteur, fond du fourreau depuis le centre de la tablette
FENTE = (XS - DL, XS + DL, YF - HL / np.cos(PENTE), YF + HL / np.cos(PENTE))      # trou a percer dans le fond du creux : x0, x1, y0, y1
# ------------------------------------------------------------------ porte pilote : la glace est dessus
def porte(f=None):
    """pivot et rotation de la porte pilote, lus dans le modele du fuselage"""
    m = Modele(f or os.path.join(G.MOD, "TBM960_FUSELAGE_LOD0.gltf")); L = [k for k, n in enumerate(m.N) if n["name"] == "PORTE_PILOTE"]
    if not L and not f: print("porte pilote absente du fuselage en cours : pivot et rotation lus dans reference_model"); return porte(os.path.join(G.RAC, "avion", "reference_model", "TBM960_FUSELAGE_LOD0.gltf"))
    i = L[0]; assert np.allclose(m.N[i].get("rotation", [0, 0, 0, 1]), [0, 0, 0, 1]) and "scale" not in m.N[i]; a = next(a for a in m.j["animations"] if a["name"] == "PORTE_PILOTE"); c = {c["target"]["path"]: a["samplers"][c["sampler"]] for c in a["channels"] if c["target"]["node"] == i}; piv = np.array(m.N[i]["translation"], float)
    assert set(c) <= {"rotation", "translation"} and np.ptp(np.asarray(m.lit(c["translation"]["output"])), axis=0).max() < 1e-6 and c["rotation"].get("interpolation", "LINEAR") == "LINEAR"; return piv, np.array(m.lit(c["rotation"]["input"]), np.float32).reshape(-1), np.array(m.lit(c["rotation"]["output"]), np.float32).reshape(-1, 4)


def rot(ax, a): ax = P.unit(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
def quat(R):
    t = np.trace(R)
    if t > 0: w = np.sqrt(1 + t) / 2; return np.array([(R[2, 1] - R[1, 2]) / (4 * w), (R[0, 2] - R[2, 0]) / (4 * w), (R[1, 0] - R[0, 1]) / (4 * w), w])
    i = int(np.argmax(np.diag(R))); k, l = (i + 1) % 3, (i + 2) % 3; r = np.sqrt(1 + R[i, i] - R[k, k] - R[l, l]) / 2; q = np.zeros(4); q[i] = r; q[k] = (R[k, i] + R[i, k]) / (4 * r); q[l] = (R[l, i] + R[i, l]) / (4 * r); q[3] = (R[l, k] - R[k, l]) / (4 * r); return q
doux = lambda a: a * a * (3 - 2 * a)                                              # depart et arrivee en douceur
seg = lambda p, a, b: doux(np.clip((p - a) / (b - a), 0, 1))


def griffes(p): return .015 * seg(100 - p, 0, 14)                                 # ouverture des griffes du haut (m), de 100 a 86
def corps(p, A, C):
    """place de la tablette pour TAB_POS = p : rotation relative a la pose sur la vitre, position du centre (repere de la porte fermee)"""
    if p > 50:
        q = 100 - p; R = rot([1, 0, 0], np.radians(6.5) * seg(q, 33, 47))                       # montee droite hors des griffes du bas (7 mm : sous celles du haut, ouvertes de 15 mm), recul vers le pilote, puis bascule
        c = np.array([0, 0, .007]) * seg(q, 12, 22) + np.array([0, -.055, 0]) * seg(q, 22, 50) + np.array([0, 0, .024]) * seg(q, 34, 50); return A @ R @ A.T, C + A @ c
    s = .125 * doux(p / 50.); return AS @ A.T, CS - rs * s


# ------------------------------------------------------------------ mailles
class Maille:
    def __init__(s): s.V, s.N, s.U, s.o = [], [], [], []
    def tri(s, X, N, U, o): s.V.append(X); s.N.append(N); s.U.append(U); s.o.append(np.full(len(X), o, int))      # (n,3,3), (n,3,3), (n,3,2), piece
    def fin(s): return [np.concatenate(k) for k in (s.V, s.N, s.U, s.o)]


def boite_mat(R, c, a, b, m, faces="xXyYzZ", dedans=False):
    """boite dans le repere R (colonnes) : bornes a..b, matiere de la palette ; faces choisies"""
    X, N = [], []
    for f in faces:
        i = "xyz".index(f.lower()); s = 1 if f.isupper() else -1; j, k = (i + 1) % 3, (i + 2) % 3; q = []
        for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)): p = np.zeros(3); p[i] = (a, b)[s > 0][i]; p[j] = (a, b)[u][j]; p[k] = (a, b)[v][k]; q.append(p)
        if s < 0: q = q[::-1]
        n = np.zeros(3); n[i] = s
        if dedans: q = q[::-1]; n = -n
        for t in ((0, 1, 2), (0, 2, 3)): X.append([c + R @ q[e] for e in t]); N.append([R @ n] * 3)
    X, N = np.array(X), np.array(N); return X, N, Q.uv_palette(X.reshape(-1, 3), m).reshape(-1, 3, 2)


def dalle(n=8, r=.0078, x=.122, z=.082, y=-.0052):
    """vitre de l'ecran : rectangle aux coins arrondis, UV 0-1 a l'endroit"""
    p = []
    for cx, cz, a0 in ((x - r, -z + r, -90), (x - r, z - r, 0), (-x + r, z - r, 90), (-x + r, -z + r, 180)):
        for i in range(n + 1): a = np.radians(a0 + 90 * i / n) if n else 0; p.append((cx + r * np.cos(a), y, cz + r * np.sin(a)) if n else (np.sign(cx) * x, y, np.sign(cz) * z))
    X = np.array(p); U = np.c_[(X[:, 0] + x) / (2 * x), (z - X[:, 2]) / (2 * z)]; m = 1.5 / np.array([1464, 984]); U = m + U * (1 - 2 * m); T = L.triangule(X, range(len(X))); return X, U, np.array(T)


def pieces_niveau(q, M):
    """pieces du support et de la tablette au niveau q, posees : {noeud: Maille}, noms"""
    noeud = {"V": "TAB_SUPPORT", "A": "TAB_SUPPORT", "E1": "TAB_SUPPORT", "E2": "TAB_SUPPORT", "C": "TAB_SUPPORT", "G": "TAB_GRIFFES", "T": "TAB_CORPS"}; D = {n: Maille() for n in ("TAB_SUPPORT", "TAB_GRIFFES", "TAB_CORPS")}; noms = []
    neuves = [(k, "T", X, F, m, L.normales(X, F)[0]) for k, (X, F, m) in [("coque", CO.coque(q))] + (CO.boutons() if q == 0 else [])]      # coque continue de la tablette
    for k, g, X, F, m, N in Q.pieces(q) + neuves:
        T = M[g]; X = X @ T[:3, :3].T + T[:3, 3]; W, Z, Y = [], [], []
        for f, ma, n in zip(F, m, N):
            u = Q.uv_palette(X[list(f)], ma); r = {v: (n[i], u[i]) for i, v in enumerate(f)}
            for t in L.triangule(X, f): W.append(X[list(t)]); Z.append([T[:3, :3] @ r[v][0] for v in t]); Y.append([r[v][1] for v in t])
        D[noeud[g]].tri(np.array(W), np.array(Z), np.array(Y), len(noms)); noms.append(k)
    return {n: m.fin() for n, m in D.items()}, noms


def haute(M):
    """pieces entieres du fichier de l'utilisateur, posees : elles donnent le relief et les couleurs de la planche. (nom, groupe, sommets, faces, matiere par face)"""
    T = M["T"]; X, F, m = CO.coque(0); R = [("coque", "T", X @ T[:3, :3].T + T[:3, 3], [tuple(f) for f in F], list(m))]
    for k, o in P.O.items():
        if k in ("Display | Black glass (off)", "Frame  •  260 × 180", "Back  •  satin panel", "Glass bezel"): continue      # le cadre, le dos et le tour du verre viennent de coque.py, ajoutee plus bas : meme forme que la maille du jeu, donc pas de tirets le long du filet
        T = M[P.GR[k]]; X = P.sommets(k) @ T[:3, :3].T + T[:3, 3]; F = [tuple(f) for f in o["normal"]["f"]]; F = [f[::-1] for f in F] if np.linalg.det(np.array(o["monde"])[:3, :3]) < 0 else F; R.append((k, P.GR[k], X, F, [Q.teinte(k, o["matieres"][m]) for m in o["normal"]["m"]]))
    return R


def planche(D, noms, M, A, C):
    """remplace les cases de couleur du niveau 0 par le depliage de la planche peinte ; ecrit de quoi le refaire quand la forme a change"""
    n3 = ("TAB_SUPPORT", "TAB_GRIFFES", "TAB_CORPS"); f = os.path.join(TRAV, "uv_tablette.npz"); ok = False; pickle.dump(dict(basse={n: D[n] for n in n3}, noms=noms, haute=haute(M), pal=Q.PAL, case=Q.CASE, planche=(Q.TX, Q.CP, Q.RANG), axes=(A, C)), open(os.path.join(TRAV, "a_cuire.pkl"), "wb"))
    if os.path.exists(f): Z = np.load(f); ok = all(Z[n + "_V"].shape == D[n][0].shape and np.abs(Z[n + "_V"] - D[n][0]).max() < 3e-6 for n in n3)
    if ok:
        for n in n3: D[n] = [D[n][0], D[n][1], Z[n + "_U"], D[n][3]]
    print("planche du niveau 0 :", "depliage relu" if ok else "A REFAIRE (cuit_tablette.py puis peint_tablette.py) ; cases de couleur en attendant"); return ok


def fuite(T, cibles, nom, n1=256, n2=2048):
    """rayons partant de chaque triangle : nombre de ceux qui sortent (0 : jamais vu)"""
    f = os.path.join(TRAV, "fuite_%s_%d" % (nom, os.getpid())); open(f + ".tri", "wb").write(np.int32(len(T)).tobytes() + T.astype(np.float32).tobytes()); np.where(cibles, 4, 0).astype(np.uint8).tofile(f + ".drap"); r = subprocess.run([os.path.join(ICI, "..", "..", "outils", "vus.exe"), "fuite", f + ".tri", f + ".drap", f + ".out", str(n1), str(n2), "4"], capture_output=True, text=True, encoding="cp850"); assert r.returncode == 0, r.stderr[-300:]; x = np.fromfile(f + ".out", np.uint16).reshape(-1, 2)
    for e in (".tri", ".drap", ".out"): os.remove(f + e)
    return x


def retire_caches(D, M, A, info):
    """triangles jamais visibles : ni support monte, ni support seul griffes ouvertes, ni tablette seule"""
    S, H, T = D["TAB_SUPPORT"], D["TAB_GRIFFES"], D["TAB_CORPS"]; hz = A[:, 2] * .015; X, U, I = dalle(); E = (X @ A.T + info["C"])[I]; vu = {}
    a = fuite(np.concatenate([S[0], H[0], T[0], E]), np.r_[np.ones(len(S[0]) + len(H[0]) + len(T[0]), bool), np.zeros(len(E), bool)], "monte"); b = fuite(np.concatenate([S[0], H[0] + hz]), np.ones(len(S[0]) + len(H[0]), bool), "seul"); c = fuite(np.concatenate([T[0], E]), np.r_[np.ones(len(T[0]), bool), np.zeros(len(E), bool)], "tablette"); s, h, t = len(S[0]), len(H[0]), len(T[0])
    n = 1      # une face vue depuis une seule direction sur 256 est au fond d'une fente d'un dixieme de millimetre : elle ne compte pas ; sur la coque, tout compte (la gorge du verre laissait un jour d'un pixel)
    vu["TAB_SUPPORT"] = (a[:s, 0] > n) | (b[:s, 0] > n); vu["TAB_GRIFFES"] = (a[s:s + h, 0] > n) | (b[s:s + h, 0] > n); vu["TAB_CORPS"] = (a[s + h:s + h + t, 0] > 0) | (c[:t, 0] > 0)
    return {n: [x[vu[n]] for x in D[n]] for n in D}, {n: int((~v).sum()) for n, v in vu.items()}


def sommets(D, t):
    """sommets communs reunis ; positions relatives au pivot t"""
    V, N, U = (D[0] - t).reshape(-1, 3).astype(np.float32), D[1].reshape(-1, 3), D[2].reshape(-1, 2).astype(np.float32); N = (N / np.linalg.norm(N, axis=1)[:, None]).astype(np.float32); c = np.c_[np.round(V / 1e-6), np.round(N * 500), np.round(U * 4096)].astype(np.int64); _, i, inv = np.unique(c, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); T = inv.reshape(-1, 3); T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; o = np.unique(T); r = np.zeros(len(i), int); r[o] = np.arange(len(o)); return V[i][o], N[i][o], U[i][o], r[T]


def loin(q, M, A, info):
    """niveaux 2 et 3 : volumes simples redessines"""
    D = {n: Maille() for n in ("TAB_SUPPORT", "TAB_GRIFFES", "TAB_CORPS")}; G_, N_, R_ = "Mount | Graphite polymer", "Mount | Jet black", "Trim • anodized red"; TA = M["T"]; r3 = lambda T: (T[:3, :3], T[:3, 3]); id3 = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1.]])
    D["TAB_CORPS"].tri(*boite_mat(TA[:3, :3], TA[:3, 3], np.array([-.130, -.005, -.090]), np.array([.130, .0058, .090]), "Aluminum • graphite" if False else "Aluminum • graphite"), 0)
    if q == 2: D["TAB_CORPS"].tri(*boite_mat(TA[:3, :3], TA[:3, 3], np.array([-.1286, -.00515, -.0886]), np.array([.1286, -.004, .0886]), "Glass • black bezel", "y"), 0)
    def cyl(T, a, b, ra, rb, n, m):
        """tronc de cone d'axe a -> b dans le repere du fichier"""
        a, b = np.array(a, float), np.array(b, float); d = P.unit(b - a); u = P.unit(np.cross(d, [.3, .5, .8])); v = np.cross(d, u); w = np.linspace(0, 2 * np.pi, n, endpoint=False); K = [a + ra * (np.cos(w)[:, None] * u + np.sin(w)[:, None] * v), b + rb * (np.cos(w)[:, None] * u + np.sin(w)[:, None] * v)]; F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]; X = np.concatenate(K); X = X @ T[:3, :3].T + T[:3, 3]; Nn, _, _ = L.normales(X, F); W, Z = [], []
        for f, c in zip(F, Nn):
            e = {x: c[i] for i, x in enumerate(f)}
            for t in L.triangule(X, f): W.append(X[list(t)]); Z.append([e[x] for x in t])
        W = np.array(W); return W, np.array(Z), Q.uv_palette(W.reshape(-1, 3), m).reshape(-1, 3, 2)
    Wp = P.W; n = {2: 10, 3: 6}[q]; pt = lambda x, y, z: Wp[:3, :3] @ np.array([x, y, z]) + Wp[:3, 3]
    for s in (-1, 1): D["TAB_SUPPORT"].tri(*cyl(M["V"], pt(0, 0, s * .046), pt(0, -.0185, s * .046), .038, .017, n, G_), 0)
    X = boite_mat(np.eye(3), np.zeros(3), np.array([-.012, -.037, -.058]), np.array([.012, -.018, .058]), G_, "xXyzZ"); T = M["V"] @ P.W; D["TAB_SUPPORT"].tri(X[0] @ T[:3, :3].T + T[:3, 3], X[1] @ T[:3, :3].T, X[2], 0)
    E = P.EXT; X = boite_mat(np.eye(3), np.zeros(3), np.array([-.067, -.0147, -.0128]), np.array([.067, .0147, .0128]), N_, "xXyYzZ" if q == 3 else "yYzZ"); T = M["A"] @ E; D["TAB_SUPPORT"].tri(X[0] @ T[:3, :3].T + T[:3, 3], X[1] @ T[:3, :3].T, X[2], 0)
    if q == 2:
        D["TAB_SUPPORT"].tri(*cyl(M["A"], (E @ np.array([0, 0, .0128, 1]))[:3], (E @ np.array([0, 0, .035, 1]))[:3], .0165, .0165, 8, G_), 0)
        for J, S in ((P.J1b, .067), (P.J2b, -.067)): D["TAB_SUPPORT"].tri(*cyl(M["A"], (E @ np.array([S * .82, 0, 0, 1]))[:3], (E @ np.array([S * 1.2, 0, 0, 1]))[:3], .0195, .0150, 8, G_), 0)
        D["TAB_SUPPORT"].tri(*cyl(M["V"], pt(0, -.037, 0), pt(0, -.058, 0), .012, .010, 8, N_), 0); D["TAB_SUPPORT"].tri(*cyl(M["C"], (0, .024, 0), (0, .044, 0), .013, .010, 8, N_), 0)
    def bt(n_, a, b, m, f="xXyYzZ"): D[n_].tri(*boite_mat(TA[:3, :3], TA[:3, 3], np.array(a), np.array(b), m, f), 0)
    bt("TAB_SUPPORT", (-.0625, .0062, -.0355), (.0625, .0255, .0355), G_, "xXYzZ" if q == 2 else "Y" "xXzZ")
    for s in (-1, 1):
        a, b = sorted((s * .0406, s * .0714))
        if q == 2:
            bt("TAB_SUPPORT", (a, -.0097, -.0953), (b, -.0066, -.0752), G_, "xXyZ"); bt("TAB_SUPPORT", (a, -.0097, -.0953), (b, .0177, -.0915), G_, "xXyYz"); bt("TAB_GRIFFES", (a, -.0097, .0752), (b, -.0066, .0953), G_, "xXyz"); bt("TAB_GRIFFES", (a, -.0097, .0915), (b, .0177, .0953), G_, "xXyYZ")
            c, d = sorted((s * .0471, s * .0649)); bt("TAB_SUPPORT", (c, .0060, -.0915), (d, .0159, .0), N_, "xXY"); bt("TAB_GRIFFES", (c, .0060, .0), (d, .0159, .0915), N_, "xXY")
    return {k: (m.fin() if m.V else None) for k, m in D.items()}


def logement(q):
    """fourreau derriere la planche : fond, cotes, dessus, dessous, deux glissieres, levre autour de la fente"""
    m = Maille(); av = (FOND - CS[2]) / np.cos(PENTE); a, b = np.array([av, -HL, -DL]), np.array([PL, HL, DL]); m.tri(*boite_mat(AS, CS, a, b, "LOGEMENT", "XyYzZ", dedans=True), 0)
    if q == 0:
        for s in (-1, 1):
            z0, z1 = sorted((s * .0830, s * .0935)); m.tri(*boite_mat(AS, CS, np.array([av - .0008, .0060, z0]), np.array([PL, HL, z1]), "GLISSIERE", "xyzZ"), 0)      # sous la tablette (Y vers le bas)
            z0, z1 = sorted((s * .0915, s * DL)); m.tri(*boite_mat(AS, CS, np.array([av - .0008, -HL, z0]), np.array([PL, .0060, z1]), "LOGEMENT", "x" + ("z" if s > 0 else "Z")), 0)      # joues de guidage
        x0, x1, y0, y1 = FENTE; l, e = .0022, .0009; I3 = np.eye(3); o = np.zeros(3)
        for a, b in (((x0 - l, y1, FOND - e), (x1 + l, y1 + l, FOND)), ((x0 - l, y0 - .0012, FOND - e), (x1 + l, y0, FOND)), ((x0 - l, y0, FOND - e), (x0, y1, FOND)), ((x1, y0, FOND - e), (x1 + l, y1, FOND))): m.tri(*boite_mat(I3, o, np.array(a), np.array(b), "Mount | Jet black", "xXyYz"), 0)
    return m.fin()


def reperes(D, lo, hi):
    """deux triangles de 0,5 mm aux coins de la boite du niveau 0 : le jeu mesure la taille d'un module sur son DERNIER niveau (vu dans le jeu le 24/12/2026, avion/src/plein_format.py)"""
    d = np.eye(3) * .0005; X = np.array([[lo, lo + d[0], lo + d[1]], [hi, hi - d[0], hi - d[1]]]); N = np.array([[np.cross(x[1] - x[0], x[2] - x[0])] * 3 for x in X]); N /= np.linalg.norm(N, axis=2)[..., None]; U = Q.uv_palette(X.reshape(-1, 3), "LOGEMENT").reshape(-1, 3, 2)
    return [np.concatenate(k) for k in zip(D, (X, N, U, np.zeros(2, int)))]


def boite_lod0(sortie):
    m = Modele(os.path.join(sortie, "model", NOM + "_LOD0.gltf")); X = np.concatenate([x[3] for x in m.morceaux(None)]); return X.min(0), X.max(0)


# zones de clic posees sur la tablette, dans son repere (x vers la droite de la page, z vers le haut, -y vers le pilote). Le jeu prend la BOITE du noeud, pas ses triangles (vu dans le jeu le 24/12/2026) : chaque zone est
# une petite boite, sur un noeud oriente comme la tablette, entierement hors de l'ecran (|z| < .082) pour que la page recoive les clics
ZONES_TAB = {"TAB_ZONE_BOUTON": ((-.1140, -.0078, .0850), (-.0802, .0080, .0975)), "TAB_ZONE_PINCE_H": ((.0406, -.0110, .0850), (.0714, .0180, .0975)), "TAB_ZONE_PINCE_B": ((.0406, -.0110, -.0975), (.0714, .0180, -.0850))}


def zones(A, C):
    """zones de clic invisibles (repere de la tablette, puis de la planche)"""
    Z = {}
    for n, (a, b) in ZONES_TAB.items(): m = Maille(); m.tri(*boite_mat(A, C, np.array(a), np.array(b), "LOGEMENT", "xXyYzZ"), 0); Z[n] = m.fin()
    m = Maille(); m.tri(*boite_mat(np.eye(3), np.zeros(3), np.array([XS - .100, .4640, FACE - SORT - .005]), np.array([XS + .100, .4900, FACE + .004]), "LOGEMENT", "xXyYz"), 0); Z["TAB_ZONE_LOGEMENT"] = m.fin(); return Z


MATIERE = {NOM: {"alphaMode": "OPAQUE", "doubleSided": False, "emissiveFactor": [0, 0, 0], "extras": {}, "normalTexture": {"index": 2}, "occlusionTexture": {"index": 1}, "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "baseColorTexture": {"index": 0}, "metallicFactor": 1, "metallicRoughnessTexture": {"index": 1}, "roughnessFactor": 1}},
           "TBM960_ECRAN_T": {"alphaMode": "OPAQUE", "doubleSided": False, "emissiveFactor": [20000, 20000, 20000], "extras": {}, "extensions": {"ASOBO_tags": {"tags": ["Collision"]}}, "pbrMetallicRoughness": {"baseColorFactor": [0, 0, 0, 1], "metallicFactor": .85, "roughnessFactor": .25}},
           "TBM960_TABLETTE_CLIC": {"alphaMode": "OPAQUE", "doubleSided": False, "emissiveFactor": [0, 0, 0], "extras": {}, "extensions": {"ASOBO_material_invisible": {"enabled": True}}, "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 1, "roughnessFactor": 1}}}
CLES = sorted({round(float(x), 4) for x in list(np.linspace(0, 100, 51)) + [49.9, 50.1]})


def fabrique(place, sortie, niveaux=range(NIV), caches=True, dit=print):
    M, info = P.pose(place["centre"], place["cap"], place["tangage"], place["contact"], place["normale"], place["ligne"]); A, C = info["A"], info["C"]; piv, tp, rp = porte(); os.makedirs(os.path.join(sortie, "model"), exist_ok=True); bilan = {}
    coins = None
    for q in niveaux:
        ret = {}
        if q <= 1:
            D, noms = pieces_niveau(q, M)
            if caches: D, ret = retire_caches(D, M, A, info)
            if q == 0: planche(D, noms, M, A, C)
        else: D = loin(q, M, A, info)
        X, U, I = dalle(8 if q == 0 else 2 if q == 1 else 0); D["TBM960_ECRAN_T"] = ((X @ A.T + C)[I], np.tile(-A[:, 1], (len(I), 3, 1)), U[I], None); D["TAB_LOGEMENT"] = logement(q); D.update(zones(A, C) if q == 0 else {})
        if q == 0: coins = np.concatenate([D[n][0].reshape(-1, 3) for n in D]); coins = coins.min(0), coins.max(0)
        if q == NIV - 1: D["TAB_LOGEMENT"] = reperes(D["TAB_LOGEMENT"], *(coins if coins is not None else boite_lod0(sortie)))
        t = {"TAB_PORTE": piv, "TAB_SUPPORT": gr(info["contact"]), "TAB_GRIFFES": gr(C), "TAB_CORPS": gr(C), "TBM960_ECRAN_T": gr(C), "TAB_LOGEMENT": gr((XS, YF, FOND)), "TAB_ZONE_LOGEMENT": gr((XS, YF, FACE))}; t.update({n: gr(C + A @ (np.array(a) + np.array(b)) / 2) for n, (a, b) in ZONES_TAB.items()}); par = {"TAB_SUPPORT": "TAB_PORTE", "TAB_GRIFFES": "TAB_PORTE", "TAB_CORPS": "TAB_PORTE", "TBM960_ECRAN_T": "TAB_CORPS", "TAB_ZONE_PINCE_H": "TAB_CORPS", "TAB_ZONE_PINCE_B": "TAB_CORPS", "TAB_ZONE_BOUTON": "TAB_CORPS"}
        d = Doc(); j = d.j; j["asset"]["generator"] = "Raystudio TBM 960, tablette"; j["samplers"] = [{"magFilter": 9729, "minFilter": 9987}]; j["images"] = [{"mimeType": "image/png", "name": "TBM960_TABLETTE_" + s, "uri": "../texture/TBM960_TABLETTE_%s.png" % s} for s in ("ALBD", "COMP", "NORM")]; j["textures"] = [{"sampler": 0, "source": i} for i in (0, 1, 2)]; ma = {}; ext = {"ASOBO_normal_map_convention", "ASOBO_unique_id"}; idx = {}; nt = {}
        def mat(n):
            if n not in ma: ma[n] = len(ma); j["materials"].append(dict(MATIERE[n], name=n)); ext.update(MATIERE[n].get("extensions", {}))
            return ma[n]
        for n in t:
            if n != "TAB_PORTE" and D.get(n) is None: continue
            tr = t[n] - (t[par[n]] if n in par else 0); e = {"name": n, "extensions": {"ASOBO_unique_id": {"id": n}}}
            if np.abs(tr).max() > 0: e["translation"] = [float(v) for v in tr]
            if n != "TAB_PORTE":
                if n in ZONES_TAB: e["rotation"] = [float(v) for v in quat(A)]; D[n] = [(D[n][0] - t[n]) @ A + t[n], D[n][1] @ A] + list(D[n][2:])      # sommets dans les axes de la tablette, noeud tourne
                V, No, Uv, T = sommets(D[n], t[n]); nt[n] = len(T); m = "TBM960_ECRAN_T" if n == "TBM960_ECRAN_T" else "TBM960_TABLETTE_CLIC" if "ZONE" in n else NOM; e["mesh"] = len(j["meshes"]); j["meshes"].append({"name": n, "primitives": [{"attributes": {"POSITION": d.ajoute(V, True, 34962), "NORMAL": d.ajoute(No, False, 34962), "TEXCOORD_0": d.ajoute(Uv, False, 34962)}, "indices": d.ajoute(T.reshape(-1).astype(np.uint16 if len(V) < 65535 else np.uint32), False, 34963), "material": mat(m)}]})
            idx[n] = len(j["nodes"]); j["nodes"].append(e)
        rac = len(j["nodes"]); j["nodes"].append({"name": NOM, "extensions": {"ASOBO_unique_id": {"id": NOM}}, "children": [idx[n] for n in idx if n not in par]})
        for n, p in par.items():
            if n in idx: j["nodes"][idx[p]].setdefault("children", []).append(idx[n])
        j["scenes"][0]["nodes"] = [rac]
        # animations : porte (copie), griffes, corps
        def anim(nom, L_):
            a = {"name": nom, "channels": [], "samplers": []}
            for n, ch, K, W in L_: a["channels"].append({"sampler": len(a["samplers"]), "target": {"node": idx[n], "path": ch}}); a["samplers"].append({"input": d.ajoute(np.asarray(K, np.float32), True), "interpolation": "LINEAR", "output": d.ajoute(np.asarray(W, np.float32))})
            j["animations"].append(a)
        K = np.array(CLES) / 100 * DUREE; R, T = [], []; dq = None
        for p in CLES: r, c = corps(p, A, C); q_ = quat(r); q_ = -q_ if dq is not None and q_ @ dq < 0 else q_; dq = q_; R.append(q_); T.append(c + r @ (t["TAB_CORPS"] - C) - piv)
        anim("TAB_CORPS", [("TAB_CORPS", "rotation", K, R), ("TAB_CORPS", "translation", K, T)])
        if "TAB_GRIFFES" in idx: anim("TAB_GRIFFES", [("TAB_GRIFFES", "translation", K, [t["TAB_GRIFFES"] - piv + A[:, 2] * griffes(p) for p in CLES])])
        anim("TAB_PORTE", [("TAB_PORTE", "rotation", tp, rp)])
        j["extensionsUsed"] = sorted(ext); d.ecrit(os.path.join(sortie, "model", "%s_LOD%d.gltf" % (NOM, q))); vis = sum(v for k, v in nt.items() if "ZONE" not in k); bilan[q] = (vis, nt, ret)
        if dit: dit("LOD%d : %d triangles visibles %s ; faces cachees retirees %s ; sommets %d" % (q, vis, nt, ret, sum(len(d.D[p["attributes"]["POSITION"]]) for m in j["meshes"] for p in m["primitives"])))
    return M, info, bilan


if __name__ == "__main__":
    import comportement as K
    S = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, "..", "sortie"); pl = json.load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(ICI, "place.json"), encoding="utf-8")); M, info, _ = fabrique(pl, S, [int(c) for c in sys.argv[3]] if len(sys.argv) > 3 else range(NIV)); K.ecrit(S)
    v = K.camera(S, info["C"], info["A"][:, 1], pl["cap"], pl["tangage"]); json.dump({"fente": [round(float(x), 6) for x in FENTE], "fond": FOND, "oeil": K.OEIL_CFG, "centre": [round(float(x), 5) for x in info["C"]], "cap": round(pl["cap"], 2), "tangage": round(pl["tangage"], 2), "camera": [round(x, 3) for x in v]}, open(os.path.join(S, "config", "logement.json"), "w", encoding="utf-8"), indent=1)

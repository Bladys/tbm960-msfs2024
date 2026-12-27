# -*- coding: utf-8 -*-
"""lu.py : relit le poste exporte (glTF) dans le Python de l'atelier, sans Blender, pour les controles qui n'en ont pas besoin.

P = lu.charge()                    # dernier export complet : socle/jeu s'il est plus recent, sinon integration/travail/jeu ; charge(dossier, niveau)
P.V, P.N, P.U, P.T                 # sommets dans le monde (metres, repere du jeu), normales, textures, triangles (monde au repos)
P.noeud, P.mat                     # par triangle : numero du noeud et de la matiere ; noms dans P.noeuds, P.mats ; P.zone(i) donne la zone d'un noeud
f = lu.fragments(P, oeil, n=1024)  # ce que voit un oeil dans toutes les directions : liste triee (pixel, profondeur, triangle) sur les six faces d'un cube, faces de dos absentes comme dans le jeu
"""
import glob, json, os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(ICI); K = .0254; CT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
ZONE_DE = {"CKP_COQUE": "coque", "CKP_PLANCHE_A": "planche_centre", "CKP_PLANCHE_B": "planche_cotes", "CKP_CONSOLE": "console", "CKP_VOLANTS": "volants", "CKP_PLAFOND": "plafond", "CKP_SIEGES": "sieges"}
OEIL = np.array([11.4, 25.2, -135.0]); OEIL_JEU = np.array([12.6, 22.3, -142.5]); OEIL_DROIT = np.array([-11.4, 25.2, -135.0])


class Poste: pass


def dossier():
    L = [d for d in (os.path.join(D, "integration", "travail", "jeu"), os.path.join(ICI, "jeu")) if os.path.exists(os.path.join(d, "model", "TBM960_COCKPIT_LOD0.gltf"))]; return max(L, key=lambda d: os.path.getmtime(os.path.join(d, "model", "TBM960_COCKPIT_LOD0.gltf")))


def charge(d=None, q=0, sans=("CKP_COLLISION", "CKP_OCCULTEUR", "CKP_PRISE")):
    d = d or dossier(); f = os.path.join(d, "model", "TBM960_COCKPIT_LOD%d.gltf" % q); j = json.load(open(f, encoding="utf-8")); b = open(os.path.join(os.path.dirname(f), j["buffers"][0]["uri"]), "rb").read(); N = j["nodes"]; pere = {c: i for i, n in enumerate(N) for c in n.get("children", [])}; P = Poste(); P.dossier, P.j = d, j; P.mats = [m["name"] for m in j["materials"]]; P.noeuds = [n["name"] for n in N]; P.parent = [pere.get(i) for i in range(len(N))]

    def lit(i): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; k = NC[a["type"]]; x = np.frombuffer(b, CT[a["componentType"]], a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)); return x.reshape(-1, k) if k > 1 else x

    def place(i):
        t = np.zeros(3)
        while i is not None: t = t + np.array(N[i].get("translation", (0, 0, 0)), float); i = pere.get(i)
        return t
    P.pivot = np.array([place(i) for i in range(len(N))]); VV, NN, UU, TT, no, ma, k = [], [], [], [], [], [], 0
    for i, n in enumerate(N):
        if "mesh" not in n: continue
        for p in j["meshes"][n["mesh"]]["primitives"]:
            if P.mats[p["material"]].startswith(sans): continue
            a = p["attributes"]; v = lit(a["POSITION"]).astype(np.float64) + P.pivot[i]; t = lit(p["indices"]).astype(np.int64).reshape(-1, 3); VV.append(v); NN.append(lit(a["NORMAL"]).astype(np.float32)); UU.append(lit(a["TEXCOORD_0"]).astype(np.float32)); TT.append(t + k); no.append(np.full(len(t), i, np.int32)); ma.append(np.full(len(t), p["material"], np.int32)); k += len(v)
    P.V, P.N, P.U, P.T, P.noeud, P.mat = np.vstack(VV), np.vstack(NN), np.vstack(UU), np.vstack(TT), np.concatenate(no), np.concatenate(ma); P._z = {}
    for i in np.unique(P.noeud):
        c = np.bincount(P.mat[P.noeud == i], minlength=len(P.mats)); z = [(c[m], ZONE_DE[P.mats[m]]) for m in np.flatnonzero(c) if P.mats[m] in ZONE_DE]; P._z[int(i)] = max(z)[1] if z else None
    for i in list(P._z):                                     # voyant, vitre ou ecran seul : la zone de son pere, sinon celle des noeuds de meme code
        if P._z[i] is None:
            h, r = P.parent[i], None
            while h is not None and r is None: r = P._z.get(h); h = P.parent[h]
            P._z[i] = r or next((P._z[k] for k in P._z if P._z[k] and P.noeuds[k][:7] == P.noeuds[i][:7]), None) or next((P._z[k] for k in P._z if P._z[k] and P.noeuds[k][:4] == P.noeuds[i][:4]), "?")
    P.zone = lambda i: P._z.get(int(i), "?"); P.no = {n: i for i, n in enumerate(P.noeuds)}; return P


FACES = [np.array(m, float) for m in ([[-1, 0, 0], [0, 1, 0], [0, 0, 1]], [[1, 0, 0], [0, 1, 0], [0, 0, -1]], [[0, 0, 1], [0, 1, 0], [1, 0, 0]], [[0, 0, -1], [0, 1, 0], [-1, 0, 0]], [[-1, 0, 0], [0, 0, -1], [0, 1, 0]], [[-1, 0, 0], [0, 0, 1], [0, -1, 0]])]      # lignes : droite de l'image, haut, avant (nez, queue, gauche, droite, haut, bas) dans le repere du jeu (x gauche, y haut, z nez)


def _coupe(A, pres):
    """Triangles (n, 3, 3) coupes par le plan avant z = pres : rend (triangles, numero d'origine)."""
    z = A[:, :, 2]; d = z >= pres; k = d.sum(1); S, I = [A[k == 3]], [np.flatnonzero(k == 3)]
    for c in (1, 2):
        i = np.flatnonzero(k == c)
        if not len(i): continue
        s = np.argmax(d[i] if c == 1 else ~d[i], 1); B = np.stack([A[i, (s + h) % 3] for h in range(3)], 1); t1 = (pres - B[:, 0, 2]) / (B[:, 1, 2] - B[:, 0, 2]); t2 = (pres - B[:, 0, 2]) / (B[:, 2, 2] - B[:, 0, 2]); p1 = B[:, 0] + (B[:, 1] - B[:, 0]) * t1[:, None]; p2 = B[:, 0] + (B[:, 2] - B[:, 0]) * t2[:, None]
        if c == 1: S.append(np.stack([B[:, 0], p1, p2], 1)); I.append(i)
        else: S += [np.stack([p1, B[:, 1], B[:, 2]], 1), np.stack([p1, B[:, 2], p2], 1)]; I += [i, i]
    return np.concatenate(S), np.concatenate(I)


def trame(X, Y, W, n, m=None, lot=6_000_000):
    """Triangles projetes (pixels X, Y ; W = 1 / profondeur, lineaire a l'ecran) -> (pixel, W, triangle), centres de pixels. n largeur, m hauteur."""
    m = m or n; x0, x1 = np.floor(X.min(1)).clip(0, n).astype(int), np.ceil(X.max(1)).clip(0, n).astype(int); y0, y1 = np.floor(Y.min(1)).clip(0, m).astype(int), np.ceil(Y.max(1)).clip(0, m).astype(int); A = (X[:, 1] - X[:, 0]) * (Y[:, 2] - Y[:, 0]) - (X[:, 2] - X[:, 0]) * (Y[:, 1] - Y[:, 0]); l, h = x1 - x0, y1 - y0; ok = (l > 0) & (h > 0) & (np.abs(A) > 1e-9); c = np.maximum(l, h); R = []; bas = 0
    for cote in (2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096, 8192):
        I = np.flatnonzero(ok & (c > bas) & (c <= cote)); bas = cote
        if not len(I): continue
        cx, cy = int(min(cote, l[I].max())), int(min(cote, h[I].max())); gx, gy = np.meshgrid(np.arange(cx), np.arange(cy)); gx, gy = gx.ravel(), gy.ravel(); pas = max(1, lot // len(gx))
        for s in range(0, len(I), pas):
            i = I[s:s + pas]; px, py = x0[i, None] + gx, y0[i, None] + gy; q = (gx < l[i, None]) & (gy < h[i, None]); e, p = np.nonzero(q); i = i[e]; px, py = px[q], py[q]; u, v = px + .5, py + .5; a = 1 / A[i]; w1 = ((u - X[i, 0]) * (Y[i, 2] - Y[i, 0]) - (X[i, 2] - X[i, 0]) * (v - Y[i, 0])) * a; w2 = ((X[i, 1] - X[i, 0]) * (v - Y[i, 0]) - (u - X[i, 0]) * (Y[i, 1] - Y[i, 0])) * a; w0 = 1 - w1 - w2; g = (w0 >= 0) & (w1 >= 0) & (w2 >= 0); i = i[g]
            if len(i): R.append(((py[g] * n + px[g]).astype(np.int32), (w0[g] * W[i, 0] + w1[g] * W[i, 1] + w2[g] * W[i, 2]).astype(np.float32), i.astype(np.int32)))
    return [np.concatenate(x) for x in zip(*R)] if R else [np.zeros(0, np.int32), np.zeros(0, np.float32), np.zeros(0, np.int32)]


def fragments(P, oeil, n=1024, garde=None, pres=.03, dos=False):
    """Par face du cube : (pixel, profondeur le long de l'axe, triangle), tries par pixel puis du plus proche au plus loin. garde : masque de triangles. oeil en pouces H."""
    o = np.asarray(oeil, float) * K; I = np.arange(len(P.T)) if garde is None else np.flatnonzero(garde); A = P.V[P.T[I]] - o; g = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); dv = -(g * A.mean(1)).sum(1)
    if not dos: q = dv > 0; I, A = I[q], A[q]
    for F in FACES:
        B, r = _coupe(A @ F.T, pres); z = B[:, :, 2]; X, Y = (B[:, :, 0] / z + 1) * n / 2, (1 - B[:, :, 1] / z) * n / 2; v = (X.max(1) > 0) & (X.min(1) < n) & (Y.max(1) > 0) & (Y.min(1) < n); B, r, X, Y, z = B[v], r[v], X[v], Y[v], z[v]; p, w, t = trame(X, Y, 1 / z, n); s = np.lexsort((-w, p)); yield p[s], 1 / w[s], I[r[t[s]]]


def normales(V, T, seuil=62.0, pas=4e-5):
    """Normales de coin (n, 3, 3) : moyenne, ponderee par l'angle et la racine de l'aire, des faces qui touchent le meme point et dont la normale est a moins de seuil degres (nombre ou tableau par triangle)."""
    X = V[T]; G = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); ar = np.linalg.norm(G, axis=1); U = G / np.maximum(ar, 1e-18)[:, None]; a = np.roll(X, -1, 1) - X; b = np.roll(X, 1, 1) - X; an = np.arccos(np.clip((a * b).sum(2) / np.maximum(np.linalg.norm(a, axis=2) * np.linalg.norm(b, axis=2), 1e-18), -1, 1)).ravel(); w = np.sqrt(np.repeat(ar, 3)) * an; f = np.repeat(np.arange(len(T)), 3); co = np.cos(np.radians(np.broadcast_to(np.asarray(seuil, float), (len(T),))))
    _, r = np.unique(np.round(X.reshape(-1, 3) / pas).astype(np.int64), axis=0, return_inverse=True); r = r.ravel(); o = np.argsort(r, kind="stable"); q = r[o]; d = np.flatnonzero(np.r_[True, q[1:] != q[:-1]]); n = np.diff(np.r_[d, len(q)]); C = np.zeros((len(f), 3))
    for k in np.unique(n):
        e = d[n == k]
        for s in range(0, len(e), max(1, 2_000_000 // (k * k))):
            I = o[e[s:s + max(1, 2_000_000 // (k * k)), None] + np.arange(k)]; u = U[f[I]]; ok = np.einsum("aik,ajk->aij", u, u) >= np.maximum(co[f[I]][:, :, None], co[f[I]][:, None, :]); C[I] = np.einsum("aij,aj,ajk->aik", ok.astype(float), w[I], u)
    l = np.linalg.norm(C, axis=1); return np.where((l > 1e-15)[:, None], C / np.maximum(l, 1e-15)[:, None], U[f]).reshape(-1, 3, 3)


GARNITURE = ("COQ_PAROI", "COQ_PLAFOND", "COQ_PIEDS", "COQ_PLANCHER", "COQ_CLOISON", "COQ_CASQUETTE", "COQ_CAPOT", "COQ_ARRIERE")


def avec_coque(P, f=None):
    """Le poste exporte, mais avec la coque en cours de travail (zones/coque/travail/nappes.npz) a la place de celle de l'export : pour la juger sans attendre un depot."""
    f = f or os.path.join(D, "zones", "coque", "travail", "nappes.npz"); z = np.load(f); I = json.loads(bytes(z["info"]).decode()); VV, TT, no, se, k = [], [], [], [], 0; c = P.mats.index("CKP_COQUE"); Q = Poste(); Q.__dict__.update(P.__dict__); Q.noeuds = list(P.noeuds); Q.parent = list(P.parent); num = {}
    for i, n in enumerate(I):
        if "%d_b_v" % i not in z.files or n["noeud"] == "COQ_ARRIERE_PROVISOIRE": continue
        v, q = z["%d_b_v" % i] * K, z["%d_b_q" % i].astype(np.int64); t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); p = v[t]; t = t[np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 1e-12]
        if n["noeud"] not in num: num[n["noeud"]] = len(Q.noeuds); Q.noeuds.append(n["noeud"]); Q.parent.append(None)
        VV.append(v); TT.append(t + k); no.append(np.full(len(t), num[n["noeud"]], np.int32)); se.append(np.full(len(t), 62.0 if n["noeud"].startswith(GARNITURE) else 35.0)); k += len(v)
    V, T, no, se = np.concatenate(VV), np.concatenate(TT), np.concatenate(no), np.concatenate(se); N = normales(V, T, se).reshape(-1, 3); g = P.mat != c; W = V[T].reshape(-1, 3); n0 = len(P.V)
    Q.V, Q.N, Q.U = np.vstack([P.V, W]), np.vstack([P.N, N.astype(np.float32)]), np.vstack([P.U, np.zeros((len(W), 2), np.float32)]); Q.T = np.vstack([P.T[g], np.arange(len(W)).reshape(-1, 3) + n0]); Q.noeud = np.concatenate([P.noeud[g], no]); Q.mat = np.concatenate([P.mat[g], np.full(len(T), c, np.int32)]); z_ = dict(P._z); z_.update({i: "coque" for i in num.values()}); Q._z = z_; Q.zone = lambda i: z_.get(int(i), "?"); Q.no = {n: i for i, n in enumerate(Q.noeuds)}; return Q

# -*- coding: utf-8 -*-
"""construit un module sans Blender et verifie sa forme.  python sans_blender.py <module> <sortie.npz> [nom,nom : seulement ces pieces dans le detail]
Controle : aretes ouvertes ou multiples, faces nulles, normales a l'envers, triangles en aiguille ; ecrit le fichier que lit rayures.py."""
import sys, os, time, math, traceback
sys.dont_write_bytecode = True; ICI = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(ICI, "..", "src", "fuselage")
for p in (C, os.path.join(ICI, "factice")): sys.path.insert(0, p)
import numpy as np, bpy, geo
IN = .0254; T0 = time.time()


def objet(p, nom, coll=None, angle=None, **k):
    """Piece -> maillage : sommets soudes a 1e-5 po, sens des faces remis si la coque est fermee, normales lissees jusqu'a l'angle donne."""
    V = np.asarray(p.v, float); q = np.round(V / 1e-5).astype(np.int64); _, i0, u = np.unique(q, axis=0, return_index=True, return_inverse=True); u = u.reshape(-1); F = [tuple(int(u[i]) for i in f) for f in p.f]; U = [list(x) for x in p.uv]; M = list(p.m); W = V[i0]
    g = [i for i, f in enumerate(F) if len(set(f)) >= 3]; F, U, M = [F[i] for i in g], [U[i] for i in g], [M[i] for i in g]
    if not getattr(p, "sens", False): F, U = remet(W, F, U)
    X = np.c_[W[:, 0], -W[:, 2], W[:, 1]] * IN; me = bpy.data.meshes.new(nom); me.from_pydata(X, [], F); noms = list(dict.fromkeys(M)); me.materials += [geo.matiere(x) for x in noms]; me.polygons.foreach_set("material_index", [noms.index(x) for x in M]); c = me.uv_layers.new(name="UVMap"); c.data.foreach_set("uv", np.array([x for f in U for x in f], float)); me.normals_split_custom_set(lisse(X, F, 35.0 if angle is None else angle)); return bpy.data.objects.new(nom, me)


def remet(W, F, U):
    """oriente chaque coque vers l'exterieur (volume positif) apres avoir accorde les faces voisines."""
    A = {}
    for i, f in enumerate(F):
        for a, b in zip(f, f[1:] + f[:1]): A.setdefault((min(a, b), max(a, b)), []).append((i, a < b))
    s = np.zeros(len(F), int); F2, U2 = list(F), list(U)
    for d in range(len(F)):
        if s[d]: continue
        s[d] = 1; pile = [d]; G = [d]
        while pile:
            i = pile.pop(); f = F[i]
            for a, b in zip(f, f[1:] + f[:1]):
                L = A[(min(a, b), max(a, b))]
                if len(L) != 2: continue
                j, sj = L[0] if L[1][0] == i else L[1]
                if s[j] or j == i: continue
                s[j] = s[i] * (1 if sj != (a < b) else -1); pile.append(j); G.append(j)
        c = W[list({v for i in G for v in F[i]})].mean(0); vol = sum(s[i] * float(np.cross(W[F[i][k]] - c, W[F[i][k + 1]] - c) @ (W[F[i][0]] - c)) for i in G for k in range(1, len(F[i]) - 1))
        if vol < 0:
            for i in G: s[i] = -s[i]
    for i in range(len(F)):
        if s[i] < 0: F2[i], U2[i] = F[i][::-1], U[i][::-1]
    return F2, U2


def normale(P): n = np.zeros(3); m = len(P); [n.__iadd__(np.cross(P[k] - P[0], P[k + 1] - P[0])) for k in range(1, m - 1)]; return n


def lisse(X, F, angle):
    N = np.array([normale(X[list(f)]) for f in F]); A = np.linalg.norm(N, axis=1); H = N / np.maximum(A, 1e-30)[:, None]; v = {}; c = math.cos(math.radians(angle)); R = []
    for i, f in enumerate(F):
        for a in f: v.setdefault(a, []).append(i)
    for i, f in enumerate(F):
        for a in f: g = [j for j in v[a] if H[j] @ H[i] >= c]; n = N[g].sum(0); R.append(n / max(np.linalg.norm(n), 1e-30))
    return np.array(R)


geo.objet = objet; import tolerie as T, importlib, atlas; atlas.normales_ponderees = lambda *a, **k: None
T.Vector = __import__("mathutils").Vector
try: M = importlib.import_module("pieces_fus_" + sys.argv[1]); M.objet = objet; L = M.pieces()
except Exception: traceback.print_exc(); sys.exit(1)
print("pieces() en %.0f s, %d pieces" % (time.time() - T0, len(L))); seul = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None; P_, N_, K_, F_, noms = [], [], [], [], []; tot = {}; mal = 0
for d in L:
    p = d["p"]; o = p if hasattr(p, "data") else objet(p, d["nom"], angle=getattr(p, "angle", 35.0)); me = o.data; nv = len(me.vertices); X = me.vertices.c["co"].reshape(-1, 3); H = np.c_[X[:, 0], X[:, 2], -X[:, 1]] / IN; N = me.corner_normals.c["vector"].reshape(-1, 3); N = np.c_[N[:, 0], N[:, 2], -N[:, 1]]; F = me.f; A = {}; dit = []
    for i, f in enumerate(F):
        for a, b in zip(f, f[1:] + f[:1]): A.setdefault((min(a, b), max(a, b)), []).append(a < b)
    ouv = [e for e, l in A.items() if len(l) == 1]; mul = [e for e, l in A.items() if len(l) > 2]; tort = [e for e, l in A.items() if len(l) == 2 and l[0] == l[1]]; seuls = nv - len({a for f in F for a in f}); k = 0; nt = 0; env = nul = aig = 0; pire = 0.0; tr, tn = [], []
    for i, f in enumerate(F):
        q = H[list(f)]; n = normale(q); a = np.linalg.norm(n); nn = N[k:k + len(f)]; nul += a < 2e-6; ca = (nn @ n) / max(a, 1e-30); env += bool(a > 2e-6 and ca.min() < 0); pire = max(pire, math.degrees(math.acos(max(-1, min(1, ca.min())))) if a > 2e-6 else 0)
        for j in range(1, len(f) - 1): t = q[[0, j, j + 1]]; tr.append(t); tn.append(nn[[0, j, j + 1]]); F_.append(i); l = max(np.linalg.norm(t[u] - t[u - 1]) for u in range(3)); aig += np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) / max(l, 1e-9) ** 2 < .012 and l > .15
        nt += len(f) - 2; k += len(f)
    P_ += tr; N_ += tn; K_ += [len(noms)] * nt; noms.append("%s|%s|%s" % (d["nom"], d.get("atlas", "D"), d["os_"])); tot[d["nom"]] = nt
    if ouv and not d.get("ouvert"): dit.append("%d aretes ouvertes" % len(ouv))
    if mul: dit.append("%d aretes multiples pres de %s" % (len(mul), np.round(H[mul[0][0]], 2)))
    if tort: dit.append("%d aretes de sens contraire pres de %s" % (len(tort), np.round(H[tort[0][0]], 2)))
    if seuls: dit.append("%d sommets seuls" % seuls)
    if nul: dit.append("%d faces nulles" % nul)
    if env: dit.append("%d faces a normale contraire" % env)
    if aig: dit.append("%d aiguilles" % aig)
    print("%-26s %5d tri  %s %s" % (d["nom"], nt, "ouvert" if ouv else "ferme ", " ; ".join(dit) + ("  ecart de normale %.0f" % pire if pire > 50 else ""))); mal += bool(dit)
print("total", sum(tot.values()), {l: sum(v for (a, v), n in zip(tot.items(), noms) if n.split("|")[1] == l) for l in "QHNUE"}, "%d pieces a revoir" % mal); np.savez(sys.argv[2], P=np.array(P_, np.float32), N=np.array(N_, np.float32), K=np.array(K_, np.int32), F=np.array(F_, np.int32), noms=np.array(noms)); print("%.0f s" % (time.time() - T0))

# -*- coding: utf-8 -*-
"""premiere passe sur pieces_fus_escalier.py : remplacements exacts, chacun verifie (un seul endroit)."""
import sys
F = sys.argv[1]; t = open(F, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:110]); t = t.replace(a, b)


# ------------------------------------------------ en-tete
rem("""import cotes_fuselage as F
import mouv_fus_escalier as K""", """import cotes_fuselage as F
import rubans as RB
import mouv_fus_escalier as K""")
rem("""MIR = np.diag([1.0, 1.0, -1.0, 1.0])
""", """CAOUT, CHAMP = "caoutchouc_noir", "nickel"                       # tapis des marches ; tetes de goupille champagne pale du 960
MIR = np.diag([1.0, 1.0, -1.0, 1.0])
""")
rem("""def direct(C): C = [tuple(map(float, q)) for q in C]; return C if aire(C) > 0 else C[::-1]
""", '''def manteau(N, fin, du):
    """parois d'une plaque : boucles [(contour, z), ...] de meme taille, de bas en haut, dans une seule bande de texture (les anneaux voisins partagent leurs sommets)."""
    m = len(N[0][0]); L_ = [max(math.dist(C[i], C[(i + 1) % m]) for C, _ in N) for i in range(m)]; Fa, U = [], []; v = [0.0]
    for (A, za), (B, zb) in zip(N[:-1], N[1:]): v.append(v[-1] + max(math.hypot(zb - za, *(np.subtract(A[i], B[i]))) for i in range(m)))
    arc_ = 0.0; dec = du
    for i in range(m):
        if arc_ > 9.0: arc_ = 0.0; dec += 14.0
        j = (i + 1) % m
        for k in range(len(N) - 1): Fa.append((k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i)); U.append([(dec + arc_, v[k]), (dec + arc_ + L_[i], v[k]), (dec + arc_ + L_[i], v[k + 1]), (dec + arc_, v[k + 1])])
        arc_ += L_[i]
    return Piece().ajoute([(x, y, z) for C, z in N for x, y in C], Fa, U, fin)


def recarte(p, seuil=52.0, haut=.30):
    """Rattache a la carte de chaque face plane les chanfreins, conges et petits rebords qui la touchent sous moins de `seuil` degres : la matiere passe l'arete sans couture et le fichier du jeu perd un quart de ses sommets. La forme ne change pas."""
    n = len(p.f)
    if n < 5: return p
    v = np.asarray(p.v, float); ids = np.unique(np.round(v * 1e4 + .137).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); N = np.zeros((n, 3)); E = {}
    for i, f in enumerate(p.f):
        q = v[list(f)]; N[i] = np.cross(q[1:-1] - q[0], q[2:] - q[0]).sum(0) / 2
        for k in range(len(f)):
            a, b = int(ids[f[k]]), int(ids[f[(k + 1) % len(f)]])
            if a != b: E.setdefault((min(a, b), max(a, b)), []).append((i, k, a < b))
    A = np.linalg.norm(N, axis=1); U = N / np.maximum(A, 1e-12)[:, None]; vois = [[] for _ in range(n)]; pere = list(range(n))
    def racine(i):
        while pere[i] != i: pere[i] = pere[pere[i]]; i = pere[i]
        return i
    for q in E.values():
        if len(q) != 2: continue
        (i, k, s), (j, l, t) = q
        if i == j or s == t or p.m[i] != p.m[j]: continue
        vois[i].append(j); vois[j].append(i); a, b, c, d = p.uv[i][k], p.uv[i][(k + 1) % len(p.f[i])], p.uv[j][l], p.uv[j][(l + 1) % len(p.f[j])]
        if max(abs(a[0] - d[0]), abs(a[1] - d[1]), abs(b[0] - c[0]), abs(b[1] - c[1])) < 2e-4: pere[racine(i)] = racine(j)
    G = {}; bases = []
    for i in range(n): G.setdefault(racine(i), []).append(i)
    for g in G.values():      # ilots plans dont la carte est a l'echelle : les bases
        s, a = N[g].sum(0), A[g].sum()
        if a < 1e-5 or np.linalg.norm(s) < .9999 * a: continue
        z = s / np.linalg.norm(s); x = np.eye(3)[int(np.argmin(np.abs(z)))]; x = x - (x @ z) * z; x /= np.linalg.norm(x); y = np.cross(z, x); q = np.concatenate([v[list(p.f[i])] for i in g]); u = np.concatenate([np.asarray(p.uv[i], float) for i in g]); o = q[0]; B = np.c_[(q - o) @ x, (q - o) @ y, np.ones(len(q))]; X = np.linalg.lstsq(B, u, rcond=None)[0]
        if np.abs(B @ X - u).max() < 2e-3 and .6 < abs(np.linalg.det(X[:2])) < 1.6: bases.append((a, g, z, o, x, y, X))
    bases.sort(key=lambda b: -b[0]); pris = np.zeros(n, bool); aire_ = {i: b[0] for b in bases for i in b[1]}; c = math.cos(math.radians(seuil)); uv = list(p.uv)
    for a, g, z, o, x, y, X in bases:
        file = [i for i in g if not pris[i]]; pris[file] = True
        while file:
            for j in vois[file.pop()]:
                if pris[j] or aire_.get(j, 0) > .5 * a or U[j] @ z < c: continue
                q = v[list(p.f[j])] - o
                if np.abs(q @ z).max() > haut: continue
                pris[j] = True; uv[j] = [tuple(w) for w in np.c_[q @ x, q @ y, np.ones(len(q))] @ X]; file.append(j)
    p.uv = uv
    if not hasattr(p, "angle"): p.angle = 50.0
    return p


def tetes(poses, d, bande="vis_inox"):
    """tetes de vis affleurantes, en decalcomanie : [(point, normale[, tour]), ...] au diametre d (pouces) ; dans l'image, la tete fait 6,5 mm."""
    p = RB.pastille(poses, bande); k = d * 25.4 / (6.5 if bande != "rivets" else 4.3); q = p.v.reshape(-1, 4, 3); c = q.mean(1, keepdims=True); p.v = (c + (q - c) * k).reshape(-1, 3); return p


def direct(C): C = [tuple(map(float, q)) for q in C]; return C if aire(C) > 0 else C[::-1]
''')
rem("""    for i in range(len(N) - 1): R = R + _mur(N[i][1], N[i + 1][1], N[i][0], N[i + 1][0], fc, 2000 + 60 * i)
    for k, (h, zf, ch, ff) in enumerate(H):""", """    R = R + manteau([(C_, z) for z, C_ in N], fc, 2000)
    for k, (h, zf, ch, ff) in enumerate(H):""")
rem("""        if ch: R = R + _mur(g, t, z1 - ch, z1, fin, du)
        if zf is None:
            if ch: R = R + _mur(t, g, z0, z0 + ch, fin, du + 20)
            R = R + _mur(g, g, z0 + ch, z1 - ch, fin, du + 40)
        elif cg[k]:      # conge arrondi au pied des parois
            r = cg[k]; N = [(zf + r, g)] + [(zf + r * (1 - math.sin(t)), rentre(h, r * (1 - math.cos(t)))[::-1]) for t in (math.pi / 6, math.pi / 3)] + [(zf, rentre(h, r)[::-1])]
            R = R + _mur(g, g, zf + r, z1 - ch, fin, du + 40) + _tri([rentre(h, r)], zf, True, ff or fin, du + 80)
            for i in range(3): R = R + _mur(N[i + 1][1], N[i][1], N[i + 1][0], N[i][0], fin, du + 90 + i)
        else: R = R + _mur(g, g, zf, z1 - ch, fin, du + 40) + _tri([h], zf, True, ff or fin, du + 80)""", """        haut_ = [(g, z1 - ch), (t, z1)] if ch else [(g, z1)]
        if zf is None: R = R + manteau(([(t, z0), (g, z0 + ch)] if ch else [(g, z0)]) + haut_, fin, du)
        elif cg[k]:      # conge arrondi au pied des parois
            r = cg[k]; b_ = [math.pi / 2 * i / 3 for i in range(1, 3)] if r < .16 else [math.pi / 2 * i / 4 for i in range(1, 4)]
            R = R + manteau([(rentre(h, r)[::-1], zf)] + [(rentre(h, r * (1 - math.sin(a_)))[::-1], zf + r * (1 - math.cos(a_))) for a_ in b_] + [(g, zf + r)] + haut_, fin, du) + _tri([rentre(h, r)], zf, True, ff or fin, du + 80)
        else: R = R + manteau([(g, zf)] + haut_, fin, du) + _tri([h], zf, True, ff or fin, du + 80)""")
# ------------------------------------------------ rangement
rem("""    if hasattr(p, "angle"): p2.angle = p.angle
    L.append(dict(p=p2, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=eclate, atlas="D", **k))""", """    for a in ("angle", "sens"):
        if hasattr(p, a): setattr(p2, a, getattr(p, a))
    d = dict(p=p2, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=eclate, atlas="T"); d.update(k)      # planche T : escalier et coffre, jamais repeinte par une livree
    if d["atlas"] == "T": recarte(p2)
    elif d["atlas"] == "U": d.setdefault("niv", 2)
    L.append(d)""")
open(F, "w", encoding="utf-8", newline="\n").write(t); print("ok", len(t))

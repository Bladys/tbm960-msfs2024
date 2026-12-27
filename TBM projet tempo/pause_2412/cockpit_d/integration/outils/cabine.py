# -*- coding: utf-8 -*-
"""cabine.py : retire du fuselage les pieces du poste et de la cabine simples que le poste detaille remplace, aux cinq niveaux. La peau, les vitres et la cabine arriere ne changent pas.

Ce qui part :
  CABINE_MESH        tout ce qui est devant la jonction (a > -152,4), et au plafond jusqu'a a = -168,4 (y > 27,6) : le plafond neuf va jusque-la. Les nappes qui continuent vers l'arriere sont coupees net, avec un petit retour vers la peau : sans lui on verrait dehors par la marche entre l'ancienne paroi et la neuve.
                     Partent aussi en entier les morceaux de l'equipage qui depassent derriere la jonction : dossiers, harnais, masques.
  CABINE_PLAFONNIERS les quatre lampes de devant ; les deux du fond restent, et le noeud reste (cite par les feux du fuselage).
  PORTE_PILOTE_MESH  la garniture (matiere TBM960_CABINE) : la neuve est POR_013, qui tourne avec la porte.
  PP_BOUTON_MESH, PP_LEVIER_INT_MESH   bouton et levier interieurs de la porte : POR_010 et POR_011 les remplacent.
  deux anneaux ronds de la serrure (matiere TBM960_OUVRANTS), signales par la zone coque : ils sortiraient de 20 mm de la garniture neuve.
  inscriptions       (matiere TBM960_ETIQUETTES de FUSELAGE_MESH et PORTE_PILOTE_MESH) tournees vers l'interieur, devant la jonction : celles de l'ancienne planche, de la console, du plafond et de la porte. Celles de la peau, tournees vers dehors, restent toutes.
  encadrement de vitre de la porte pilote : pousse juste derriere la garniture neuve la ou il passait devant (1 a 14 mm).

python cabine.py essai     fait les modeles dans travail/cabine et imprime le bilan, sans toucher a la copie."""
import json, os, shutil, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); MOI = os.path.dirname(ICI); sys.path[:0] = [ICI, MOI + "/../socle"]
import gltf_ecrit, morceaux as MO
from morceaux import groupes
SRC = MO.MODELES + "../"; FAIT = MOI + "/travail/cabine"
A1, A2, Y1 = -152.4, -168.4, 27.6                              # jonction des parois et du plancher ; du plafond ; bas du plafond neuf
RAILS = -160.0                                                 # bout arriere des rails neufs
LEVRE = 1.3                                                    # retour vers la peau, pouces
ANNEAUX = (((21.2, -4.3, -140.2), (24.1, -1.6, -138.7)), ((21.5, -5.0, -140.6), (24.4, -2.9, -138.3)))
MODELE = "TBM960_FUSELAGE"


def noms():
    """(milieux de triangle au niveau 0, nom d'origine de la piece) : l'inventaire du fuselage fait par la zone coque ; sert seulement a la liste imprimee"""
    d = MOI + "/../zones/coque/travail/"
    try: I = json.load(open(d + "ext_info.json", encoding="utf-8")); Z = np.load(d + "ext_mesh.npz")
    except OSError: return None
    from scipy.spatial import cKDTree
    C, N = [], []
    for n in I:
        c = Z[n + "|v"][Z[n + "|t"]].mean(1); C.append(c); N += [n] * len(c)
    return cKDTree(np.vstack(C)), np.array(N, object)


def coupe(X, T, k, v):
    """Coupe les triangles par le plan X[...,k] = v. X : colonnes = position (3) puis le reste (normale, texture). Rend X agrandi, triangles au-dessus, triangles au-dessous, aretes de coupe (paires de sommets)."""
    s = X[:, k] - v; s = np.where(np.abs(s) < 1e-4, 0, s); S = s[T]; haut = (S >= 0).all(1); bas = (S <= 0).all(1) & ~haut; H, B, E, N = [T[haut]], [T[bas]], [], [X]; n = len(X); memo = {}
    def milieu(i, j):
        nonlocal n
        c = (min(i, j), max(i, j))
        if c not in memo:
            i, j = c; t = s[i] / (s[i] - s[j]); y = X[i] + t * (X[j] - X[i]); y[k] = v; q = np.linalg.norm(y[3:6]); y[3:6] /= q if q > 1e-9 else 1; N.append(y[None]); memo[c] = n; n += 1
        return memo[c]
    for t in T[~haut & ~bas]:
        q = s[t]; z = np.nonzero(q == 0)[0]
        if len(z): a, b, c = np.roll(t, -z[0]); e = milieu(b, c); E.append((a, e)); (H if s[b] > 0 else B).append(np.array([(a, b, e)])); (H if s[c] > 0 else B).append(np.array([(a, e, c)]))      # le plan passe par un sommet
        else: r = next(i for i in range(3) if q[i] * q[i - 1] < 0 and q[i] * q[i - 2] < 0); a, b, c = np.roll(t, -r); e, f = milieu(a, b), milieu(a, c); E.append((e, f)); (H if s[a] > 0 else B).append(np.array([(a, e, f)])); (B if s[a] > 0 else H).append(np.array([(e, b, c), (e, c, f)]))      # a : sommet seul de son cote
    return np.vstack(N), np.vstack(H).astype(np.int64), np.vstack(B).astype(np.int64), np.array(E, np.int64).reshape(-1, 2)


def retour(X, E, peau):
    """Petit retour vers la peau le long d'une coupe, tourne vers le nez."""
    if not len(E): return X, np.zeros((0, 3), np.int64)
    u, inv = np.unique(E, return_inverse=True); P = X[u].copy(); d = P[:, :2] - (0, 8); r = np.linalg.norm(d, axis=1); w = np.clip(np.minimum(LEVRE, peau(np.arctan2(d[:, 1], d[:, 0])) - r - .35), 0, LEVRE); a = P.copy(); b = P.copy(); b[:, :2] += d / r[:, None] * w[:, None]
    for q in (a, b): q[:, 3:6] = (0, 0, 1)
    n = len(X); m = len(u); inv = inv.reshape(-1, 2); i, j = inv[:, 0], inv[:, 1]; x = np.vstack([X, a, b]); T = np.vstack([np.c_[n + i, n + j, n + m + j], np.c_[n + i, n + m + j, n + m + i]]); V = x[T]; z = np.cross(V[:, 1, :3] - V[:, 0, :3], V[:, 2, :3] - V[:, 0, :3])
    f = z[:, 2] < 0; T[f] = T[f][:, ::-1]; return x, T[np.linalg.norm(z, axis=1) > 1e-6]


def peau(d, t, a):
    """rayon interieur de la peau autour de (0, 8) a la station a, en fonction de l'angle"""
    n = next(n for n in d.j["nodes"] if n["name"] == "FUSELAGE_MESH"); A = np.full(361, 99.0)
    for p in d.j["meshes"][n["mesh"]]["primitives"]:
        X = np.asarray(d.D[p["attributes"]["POSITION"]], float) / .0254 + t["FUSELAGE_MESH"]; T = np.asarray(d.D[p["indices"]]).reshape(-1, 3).astype(int); V = X[T]; g = (V[..., 2].min(1) < a + 1.5) & (V[..., 2].max(1) > a - 1.5)
        for w in np.linspace(0, 1, 4)[:, None, None] * 1.0:
            for i in range(3):
                q = (V[g][:, i] * (1 - w[0]) + V[g][:, (i + 1) % 3] * w[0]); q = q[np.abs(q[:, 2] - a) < 3]; h = np.degrees(np.arctan2(q[:, 1] - 8, q[:, 0])).round().astype(int) + 180; np.minimum.at(A, h, np.hypot(q[:, 0], q[:, 1] - 8))
    ok = A < 99
    if ok.sum() < 8: return lambda w: np.full(np.shape(w), 26.5)
    x = np.arange(361) - 180.0; return lambda w: np.interp(np.degrees(w), x[ok], A[ok])


def tri(d, p): return len(d.D[p["indices"]]) // 3


def prend(d, p, t):
    """tableau (position en pouces H, normale, texture...) et triangles d'une primitive"""
    A = p["attributes"]; K = ["POSITION", "NORMAL"] + sorted(k for k in A if k not in ("POSITION", "NORMAL")); L = [np.asarray(d.D[A[k]], float).reshape(len(d.D[A["POSITION"]]), -1) for k in K]; L[0] = L[0] / .0254 + t; return np.hstack(L), np.asarray(d.D[p["indices"]]).reshape(-1, 3).astype(np.int64), [(k, x.shape[1]) for k, x in zip(K, L)]


def remet(d, p, t, X, T, K):
    u, inv = np.unique(T, return_inverse=True); X = X[u].copy(); X[:, :3] = (X[:, :3] - t) * .0254; o = 0
    for k, n in K: x = X[:, o:o + n]; d.remplace(p["attributes"][k], (x if n > 1 else x[:, 0]).astype(np.float32)); o += n
    i = inv.reshape(-1); A = d.j["accessors"][p["indices"]]
    if len(u) < 65536 and A["componentType"] == 5125: A["componentType"] = 5123
    d.remplace(p["indices"], i)


def cabine(d, t, bilan, q, N):
    """CABINE_MESH : region coupee, morceaux de l'equipage retires"""
    n = next(n for n in d.j["nodes"] if n["name"] == "CABINE_MESH"); P = d.j["meshes"][n["mesh"]]["primitives"]; assert len(P) == 1; p = P[0]; X, T, K = prend(d, p, t["CABINE_MESH"]); avant = len(T); g = groupes(X[:, :3], T); V = X[T][:, :, :3]; m = g.max() + 1; lo, hi = np.full((m, 3), 1e9), np.full((m, 3), -1e9); np.minimum.at(lo, g, V.min(1)); np.maximum.at(hi, g, V.max(1)); xa = np.maximum(np.abs(lo[:, 0]), np.abs(hi[:, 0]))
    part = (lo[:, 2] >= -154.0) | ((lo[:, 2] > -161.5) & (lo[:, 1] > 23.8) & (xa < 18.2)) | ((lo[:, 2] > A2) & (lo[:, 1] > Y1))                     # tout devant ; masques et lampes ; plafond
    c = V.mean(1); region = (c[:, 2] > A1) | ((c[:, 2] > A2) & (c[:, 1] > Y1)); ote = part[g]
    if N is not None:                                          # compte par nom d'origine, au niveau 0
        k, nm = N; e, i = k.query(c, distance_upper_bound=.02); nom = np.where(np.isfinite(e), nm[np.minimum(i, len(nm) - 1)], "(cabine arriere)"); r = ote | region
        for x in np.unique(nom.astype(str)): z = nom == x; bilan.append((x, int((z & r).sum()), int((z & ~r).sum())))
    rail = (hi[:, 1] < -15.2) & (lo[:, 1] > -16.1) & (xa < 16.6) & (np.minimum(np.abs(lo[:, 0]), np.abs(hi[:, 0])) > 3.4) & (hi[:, 0] - lo[:, 0] < 2.8) & (hi[:, 2] > A1) & (lo[:, 2] < RAILS); r = rail[g] & ~ote; TR = T[r]; T = T[~ote & ~r]      # rails des sieges : les neufs vont jusqu'a -160, les anciens reprennent la
    if len(TR): X, _, TR = coupe(X, TR, 2, RAILS)[:3]
    X, dev, der = coupe(X, T, 2, A1)[:3]; X, mil, fond = coupe(X, der, 2, A2)[:3]
    X, haut, bas = coupe(X, mil, 1, Y1)[:3]; T = np.vstack([fond, bas]); s1, s2 = peau(d, t, A1), peau(d, t, A2)
    def bord(T, k, v, libre):                                  # aretes du bord neuf : dans le plan de coupe, a un seul triangle
        a = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); a = a[(np.abs(X[a][:, :, k] - v) < 2e-4).all(1)]; h = np.sort(a, axis=1); u, i, n = np.unique(h, axis=0, return_index=True, return_counts=True); a = a[i[n == 1]]; return a[libre(X[a][:, :, :3].mean(1))]
    dans = lambda P: np.hypot(P[:, 0], P[:, 1] - 8) > 19        # le retour ne se fait que sur les parois, pas sur les objets
    e1 = bord(T, 2, A1, lambda P: dans(P) & (P[:, 1] <= Y1 + .01)); e2 = bord(T, 2, A2, lambda P: dans(P) & (P[:, 1] >= Y1 - .01)); X, r1 = retour(X, e1, s1); X, r2 = retour(X, e2, s2); T = np.vstack([T, r1, r2] + ([TR] if len(TR) else [])); remet(d, p, t["CABINE_MESH"], X, T, K); return avant, len(T), len(r1) + len(r2)


def dedans(X, T):
    """triangles d'inscription du poste : morceaux tournes vers l'interieur de la cabine, devant la jonction. Une inscription de la peau est tournee vers dehors : elle reste (verifie : aucune des inscriptions retirees n'est a moins de 0,7 pouce de la peau)."""
    g = groupes(X[:, :3], T); V = X[T][:, :, :3]; m = g.max() + 1; nn = np.zeros((m, 3)); np.add.at(nn, g, np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0])); c = np.zeros((m, 3)); np.add.at(c, g, V.mean(1)); c /= np.bincount(g, minlength=m)[:, None]; nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-12
    r = c[:, :2] - (0, 8); l = np.linalg.norm(r, axis=1); vers = (nn[:, :2] * r).sum(1) / (l + 1e-9); face = -nn[:, 2]                 # vers < 0 : tournee vers l'axe ; face > 0 : tournee vers le pilote
    k = (c[:, 2] > -157.5) & (c[:, 2] < -108) & ((l < 25.2) & (vers < -.05) | (l < 26.5) & (face > .5) | (l < 19)); return k[g]


def derriere(d, p, t, q):
    """Pousse derriere la garniture neuve (POR_013 et COCKPIT_COQUE) les sommets de l'encadrement de vitre de la porte qui passaient devant. Un triangle entierement double par elle est retire. Rend les triangles retires, les sommets pousses et la plus grande course (mm)."""
    from scipy.spatial import cKDTree
    f = MOI + "/travail/jeu/model/TBM960_COCKPIT_LOD%d.gltf" % q
    if not os.path.exists(f): return 0, 0, 0
    e = gltf_ecrit.Doc(f); pos = MO.positions(e); P, N = [], []; rng = np.random.default_rng(1)
    for n in e.j["nodes"]:
        if n["name"] not in ("POR_013", "COCKPIT_COQUE") or "mesh" not in n: continue
        for r in e.j["meshes"][n["mesh"]]["primitives"]:
            V = (np.asarray(e.D[r["attributes"]["POSITION"]], float) / .0254 + pos[n["name"]])[np.asarray(e.D[r["indices"]]).reshape(-1, 3).astype(int)]; V = V[(V[..., 0].min(1) > 15) & (V[..., 1].max(1) > 9)]; w = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); a = np.linalg.norm(w, axis=1) / 2; k = np.repeat(np.arange(len(V)), np.maximum(1, (a / .01).astype(int))); s, u = np.sqrt(rng.random(len(k)))[:, None], rng.random(len(k))[:, None]; P.append((1 - s) * V[k, 0] + s * (1 - u) * V[k, 1] + s * u * V[k, 2]); N.append((w / (2 * a[:, None] + 1e-12))[k])
    if not P: return 0, 0, 0
    P, N = np.vstack(P), np.vstack(N); A = p["attributes"]["POSITION"]; X = np.asarray(d.D[A], float) / .0254 + t; z = np.nonzero((X[:, 1] > 9.0) & (X[:, 1] < 28.5) & (X[:, 0] > 17) & (X[:, 2] > -148) & (X[:, 2] < -112) & ((np.asarray(d.D[p["attributes"]["NORMAL"]], float)[:, :2] * (X[:, :2] - (0, 8))).sum(1) < .25 * np.hypot(X[:, 0], X[:, 1] - 8)))[0]; arbre = cKDTree(P); Y = X.copy()
    T = np.asarray(d.D[p["indices"]]).reshape(-1, 3).astype(np.int64); W = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); W /= np.linalg.norm(W, axis=1)[:, None] + 1e-12; dz = np.zeros(len(X), bool); dz[z] = True; q3 = np.nonzero(dz[T].all(1))[0]; B = np.array([(1, 0, 0), (0, 1, 0), (0, 0, 1), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.334, .333, .333)]); C = np.einsum("bi,tic->tbc", B, X[T[q3]]); e_, i = arbre.query(C); v = C - P[i]; h = (v * N[i]).sum(-1); lat = np.sqrt(np.maximum(e_ ** 2 - h ** 2, 0))
    couvert = ((h > -1.0) & (h < .75) & (lat < .40)).all(1) & ((N[i] * W[q3][:, None]).sum(-1).mean(1) > .45); ote = np.zeros(len(T), bool); ote[q3[couvert]] = True       # triangle entierement double par la garniture, tourne comme elle : il part
    for _ in range(3):                                         # les autres : leurs sommets passent derriere
        e_, i = arbre.query(Y[z]); v = Y[z] - P[i]; h = (v * N[i]).sum(1); lat = np.sqrt(np.maximum(e_ ** 2 - h ** 2, 0)); g = (h > -.11) & (h < .75) & (lat < .12); Y[z[g]] -= (h[g] + .14)[:, None] * N[i[g]]
    v = Y - X; k = np.linalg.norm(v, axis=1); gr = groupes(X, T); vg = np.full(len(X), -1); vg[T.reshape(-1)] = np.repeat(gr, 3); nb = np.bincount(vg[vg >= 0], minlength=gr.max() + 1)
    for c in np.unique(vg[(k > 1e-6) & (vg >= 0)]):            # petites pieces (charnieres, vis, gaches) : deplacees d'un bloc, jamais deformees ; plus de 14 mm : laissees ou elles sont
        if nb[c] < 260: m = vg == c; q = np.nonzero(m)[0]; w = v[q[k[q].argmax()]]; Y[m] = X[m] + (w if np.linalg.norm(w) < .55 else 0); ote[gr == c] = False
    e_, i = arbre.query(Y[z]); h = ((Y[z] - P[i]) * N[i]).sum(1); lat = np.sqrt(np.maximum(e_ ** 2 - h ** 2, 0)); perce = np.zeros(gr.max() + 1, bool); perce[vg[z[(h > .02) & (h < 3) & (lat < .45) & (vg[z] >= 0)]]] = True      # celles qui percent encore la garniture (gaches et vis de l'ancien encadrement, laiton et metal vus du pilote) : retirees en entier, la garniture couvre leur place
    lo, hi = np.full((len(perce), 3), 1e9), np.full((len(perce), 3), -1e9); s = vg >= 0; np.minimum.at(lo, vg[s], X[s]); np.maximum.at(hi, vg[s], X[s]); perce &= (nb < 260) & (np.linalg.norm(hi - lo, axis=1) < 5); lies = np.nonzero(perce)[0]
    for c in range(len(perce)):                                # et leurs voisines posees dessus : vis et axes entierement dans la boite d'une piece retiree
        if nb[c] and nb[c] < 260 and not perce[c] and len(lies) and ((lo[c] > lo[lies] - .12) & (hi[c] < hi[lies] + .12)).all(1).any(): perce[c] = True
    ote |= perce[gr]
    k = np.linalg.norm(Y - X, axis=1); u = np.zeros(len(X), bool); u[T[~ote]] = True; k[~u] = 0; assert k.max() < 1.5, k.max(); d.remplace(A, ((Y - t) * .0254).astype(np.float32)); d.remplace(p["indices"], T[~ote].reshape(-1)); return int(ote.sum()), int((k > 1e-6).sum()), int(round(k.max() * 25.4))


def tout(q, dossier, sortie, N=None):
    """Un niveau : lit <dossier>/TBM960_FUSELAGE_LODq.gltf, ecrit dans <sortie>. Rend le bilan."""
    d = gltf_ecrit.Doc("%s/%s_LOD%d.gltf" % (dossier, MODELE, q)); j = d.j; t = MO.positions(d); M = [m["name"] for m in j["materials"]]; bilan = []; R = {}; n0 = sum(tri(d, p) for n in j["nodes"] if "mesh" in n for p in j["meshes"][n["mesh"]]["primitives"]); mes = {n["name"]: j["meshes"][n["mesh"]] for n in j["nodes"] if "mesh" in n}
    us = {}
    for m in j["meshes"]:
        for p in m["primitives"]:
            for a in {*p["attributes"].values(), p["indices"]}: us[a] = us.get(a, 0) + 1
    def seul(p): assert all(us[a] == 1 for a in p["attributes"].values()), "tableau partage"; return p
    seul(mes["CABINE_MESH"]["primitives"][0]); R["CABINE_MESH"] = cabine(d, t, bilan, q, N)
    if "CABINE_PLAFONNIERS" in mes:
        p = seul(mes["CABINE_PLAFONNIERS"]["primitives"][0]); X, T, K = prend(d, p, t["CABINE_PLAFONNIERS"]); a = X[T][:, :, 2].mean(1); g = a < A2
        if g.any(): R["CABINE_PLAFONNIERS"] = (len(T), int(g.sum()), 0); remet(d, p, t["CABINE_PLAFONNIERS"], X, T[g], K)
    for n in ("PORTE_PILOTE_MESH",):
        if n in mes:
            P = mes[n]["primitives"]; c = [p for p in P if M[p["material"]] == "TBM960_CABINE"]
            if c and len(c) < len(P): R[n] = (sum(tri(d, p) for p in c), 0, 0); mes[n]["primitives"] = [p for p in P if p not in c]
    for n in ("PORTE_PILOTE_MESH", "FUSELAGE_MESH"):
        for p in mes.get(n, {"primitives": []})["primitives"]:
            if M[p["material"]] != "TBM960_OUVRANTS": continue
            X, T, K = prend(d, p, t[n]); V = X[T][:, :, :3]; g = np.zeros(len(T), bool)
            for a, b in ANNEAUX: g |= ((V > np.array(a)) & (V < np.array(b))).all((1, 2))
            if g.any() and not g.all(): seul(p); R[n + " (anneaux)"] = (int(g.sum()), 0, 0); remet(d, p, t[n], X, T[~g], K)
    for n in ("PORTE_PILOTE_MESH", "FUSELAGE_MESH"):           # inscriptions de l'ancien poste
        for p in mes.get(n, {"primitives": []})["primitives"]:
            if M[p["material"]] != "TBM960_ETIQUETTES": continue
            X, T, K = prend(d, p, t[n]); g = dedans(X, T)
            if g.any(): seul(p); assert not g.all(), n; R[n + " (inscriptions)"] = (len(T), int((~g).sum()), 0); remet(d, p, t[n], X, T[~g], K)
    for n in ("PORTE_PILOTE_MESH", "FUSELAGE_MESH"):
        for p in mes.get(n, {"primitives": []})["primitives"] if q <= 1 else []:
            if M[p["material"]] == "TBM960_OUVRANTS": o, k, l = derriere(d, seul(p), t[n], q); R[n + " (encadrement de la porte : triangles retires, sommets pousses, course en mm)"] = (o, k, l)
    vides = [n for n in ("PP_BOUTON_MESH", "PP_LEVIER_INT_MESH") if n in mes]
    for n in vides: R[n] = (sum(tri(d, p) for p in mes[n]["primitives"]), 0, 0)
    if vides: d.retire_noeuds(vides)
    else: d.purge()
    os.makedirs(sortie, exist_ok=True); d.ecrit("%s/%s_LOD%d.gltf" % (sortie, MODELE, q)); n1 = sum(tri(d, p) for n in j["nodes"] if "mesh" in n for p in j["meshes"][n["mesh"]]["primitives"]); return dict(niveau=q, avant=n0, apres=n1, noeuds={k: list(v) for k, v in R.items()}, pieces=bilan)


def verifie(q, a, b):
    """La peau et tout le reste : identiques au bit pres. Rend la liste des ecarts non voulus."""
    import hashlib
    def lire(f):
        d = gltf_ecrit.Doc("%s/%s_LOD%d.gltf" % (f, MODELE, q)); j = d.j; M = [m["name"] for m in j["materials"]]; R = {}
        for n in j["nodes"]:
            R[n["name"]] = json.dumps({k: v for k, v in n.items() if k not in ("mesh", "children")}, sort_keys=True) + str(sorted(j["nodes"][c]["name"] for c in n.get("children", [])))
            if "mesh" in n:
                for p in j["meshes"][n["mesh"]]["primitives"]: R[n["name"] + " | " + M[p["material"]]] = hashlib.md5(b"".join(d.D[p["attributes"][k]].tobytes() for k in sorted(p["attributes"])) + d.D[p["indices"]].astype(np.uint32).tobytes()).hexdigest()
        for x in j.get("animations", []):
            for c in x["channels"]: s = x["samplers"][c["sampler"]]; R["%s > %s %s" % (x["name"], j["nodes"][c["target"]["node"]]["name"], c["target"]["path"])] = hashlib.md5(d.D[s["input"]].tobytes() + d.D[s["output"]].tobytes()).hexdigest()
        R["(matieres, images)"] = json.dumps([j["materials"], j.get("textures"), j.get("images")], sort_keys=True); return R
    x, y = lire(a), lire(b); permis = {"CABINE_MESH | TBM960_CABINE", "CABINE_PLAFONNIERS | TBM960_LAMPE_CABINE", "PORTE_PILOTE_MESH | TBM960_CABINE", "PORTE_PILOTE_MESH | TBM960_OUVRANTS", "FUSELAGE_MESH | TBM960_OUVRANTS", "PORTE_PILOTE_MESH | TBM960_ETIQUETTES", "FUSELAGE_MESH | TBM960_ETIQUETTES", "PP_BOUTON_MESH", "PP_LEVIER_INT_MESH", "PP_BOUTON_MESH | TBM960_CABINE", "PP_LEVIER_INT_MESH | TBM960_CABINE", "PP_BOUTON", "PP_LEVIER_INT"}          # les deux derniers : le noeud qui bouge reste, sans sa piece
    return [k for k in sorted(set(x) | set(y)) if x.get(k) != y.get(k) and k not in permis]


def fais():
    """Les cinq niveaux, sans et avec volumes de collision, dans travail/cabine."""
    N = noms(); B = []
    for q in range(5): B.append(tout(q, SRC + "model", FAIT + "/model", N if q == 0 else None)); tout(q, SRC + "model_jeu", FAIT + "/model_jeu"); e = verifie(q, SRC + "model", FAIT + "/model") + verifie(q, SRC + "model_jeu", FAIT + "/model_jeu"); B[-1]["ecarts"] = e; assert not e, (q, e[:5])
    open(FAIT + "/bilan.json.neuf", "w", encoding="utf-8", newline="\n").write(json.dumps(B, ensure_ascii=False, indent=1)); os.replace(FAIT + "/bilan.json.neuf", FAIT + "/bilan.json"); return B


def applique(DST, pose, dit, alerte):
    B = fais(); obj = "paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/TBM960_Fuselage/model/"
    for q in range(5):
        for x in ("gltf", "bin"):
            f = "%s_LOD%d.%s" % (MODELE, q, x)
            for s, r in (("model", "model/" + f), ("model_jeu", "model_jeu/" + f), ("model_jeu", obj + f)):
                b = pose(r); shutil.copyfile("%s/%s/%s" % (FAIT, s, f), b + ".neuf"); os.replace(b + ".neuf", b)
    sys.path.insert(0, SRC + "../src"); import modeles_jeu; b = pose("model_jeu/empreinte.txt"); open(b + ".neuf", "w").write(modeles_jeu.empreinte(DST)); os.replace(b + ".neuf", b)
    dit("cabine simple : pieces du poste retirees du fuselage, triangles par niveau : " + ", ".join("%d -> %d" % (b["avant"], b["apres"]) for b in B) + " ; peau, vitres et cabine arriere identiques au bit pres")


if __name__ == "__main__":
    for b in fais():
        print("niveau %d : %d -> %d triangles" % (b["niveau"], b["avant"], b["apres"]))
        for k, v in b["noeuds"].items(): print("   %-32s %6d -> %6d (retours %d)" % (k, *v))
        for x in b["pieces"]: print("      %-34s retires %6d   gardes %6d" % x)

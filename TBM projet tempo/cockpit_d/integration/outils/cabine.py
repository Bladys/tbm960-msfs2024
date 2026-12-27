# -*- coding: utf-8 -*-
"""cabine.py : retire de l'avion les pieces du poste et de la cabine simples que le poste detaille remplace, aux cinq niveaux. La peau, les vitres, la porte pilote, son cadre et la cabine arriere ne changent pas.
L'avion est la 0.7.0 (un seul modele TBM960_FUSELAGE) ou la refonte (quatre modeles : l'interieur est dans TBM960_CABINE, les tours de vitres dans TBM960_FUSELAGE, la porte pilote et son cadre dans TBM960_PORTES) : voir lieux.py.

Ce qui part :
  CABINE_MESH        tout ce qui est devant la jonction (a > -152,4), et au plafond jusqu'a a = -168,4 (y > 27,6). Les nappes qui continuent vers l'arriere sont coupees net, avec un petit retour vers la peau : sans lui on verrait dehors par la marche entre l'ancienne paroi et la neuve.
                     Partent aussi en entier les morceaux de l'equipage qui depassent derriere la jonction : dossiers, harnais, masques. Fait matiere par matiere.
  tours de vitres    VITRE_PB_CADRE_INT, VITRE_PB_MONTANT_INT, VITRE_DROITE_CADRE_INT, VITRE_DROITE_AERATEUR : la coque a les siens
  CABINE_PLAFONNIERS les quatre lampes de devant ; les deux du fond restent, et le noeud reste (cite par les feux).
  inscriptions       (matiere TBM960_ETIQUETTES) tournees vers l'interieur, devant la jonction : ancienne planche, console, plafond. Celles de la peau restent toutes.
Ce qui reste devant la jonction :
  VITRE_PB_DEGIVRAGE bornes et barres du degivrage, collees au pare-brise ; vraies sur F-HAHF, personne ne les refait
  PP_HABILLAGE_CLAIR, PP_HABILLAGE_GRIS   joues du cadre de la porte pilote : la coque s'arrete dessous

PORTE = "fuselage" (depuis le 25/12) : porte pilote et cadre de l'avion, identiques au bit pres. PORTE = "poste" : ancien essai, garniture POR_013 du poste ; la garniture de l'avion, son bouton, son levier et ses anneaux partent, l'encadrement passe derriere.

python cabine.py [q]     fait les modeles dans <travail>/cabine et imprime le bilan, sans toucher a la copie ; q : ce niveau seulement."""
import json, os, shutil, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); MOI = os.path.dirname(ICI); sys.path[:0] = [ICI, MOI + "/../socle"]
import lieux as LX
import gltf_ecrit, morceaux as MO
from morceaux import groupes
SRC = LX.AVION + "/"; FAIT = LX.TRAVAIL + "/cabine"
PORTE = "fuselage"
BOUCHE = ()         # niveaux ou GAU_034 existe : la buse figee de la bouche d'air de l'accoudoir quitte la porte de l'avion, GAU_034 du poste prend sa place dans la bague
A1, A2, Y1 = -152.4, -168.4, 27.6                              # jonction des parois et du plancher ; du plafond ; bas du plafond neuf
RAILS = -160.0                                                 # bout arriere des rails neufs
LEVRE = 1.3                                                    # retour vers la peau, pouces
ANNEAUX = (((21.2, -4.3, -140.2), (24.1, -1.6, -138.7)), ((21.5, -5.0, -140.6), (24.4, -2.9, -138.3)))
FILMS = ("ETIQUETTES", "BANDES", "COUTURES")                    # decalcomanies : coupees sans retour vers la peau
TOURS = ("VITRE_PB_CADRE_INT", "VITRE_PB_MONTANT_INT", "VITRE_DROITE_CADRE_INT", "VITRE_DROITE_AERATEUR")
COLLES, CADRE = ("VITRE_PB_DEGIVRAGE",), ("PP_HABILLAGE_CLAIR", "PP_HABILLAGE_GRIS")
CONCERNES = tuple(m for m in LX.MODELES if m != "TBM960_EMPENNAGE")
SEMIS6 = MOI + "/../../refonte/porte6/montage/semis6"           # interieur refait le 26/12 : inventaire tire de fus1.blend (refonte/porte6/montage/semis6.py). Ses pieces s'arretent deja sur la courbe du poste : gardees entieres, jamais coupees
NEUF = LX.COUPE and os.path.exists(SEMIS6 + ".npz") and os.environ.get("TBM_INTERIEUR6", "1") != "0"
ENTIERES = tuple(json.load(open(SEMIS6 + "_entieres.json", encoding="utf-8"))) if NEUF else ()
SOL6, A6 = ("CABINE_PLANCHER_POSTE", "CABINE_MOQUETTE_BORDS_POSTE"), -151.62
SOUS6, PENTE6 = -151.3, .09                                      # la bande passe SOUS le plancher du poste, qui finit a -151,6 : elle plonge de 0,7 mm entre A6 et SOUS6. Arretee a A6 elle laissait une fente de 0,5 mm sur toute la largeur, ou le ciel se voyait en trait clair pointille (27/12)
garde_devant = lambda: COLLES + (CADRE if PORTE == "fuselage" else ()) + ENTIERES
interieure = lambda m: m.startswith("TBM960_CABINE")


_S = []


def semis():
    """points semes tous les quarts de pouce sur les pieces fixes de l'interieur (inventaire de la zone coque) et nom de la piece de chacun"""
    if not _S:
        from scipy.spatial import cKDTree
        d = MOI + "/../zones/coque/travail/"; I = json.load(open(d + "ext_info.json", encoding="utf-8")); Z = np.load(d + "ext_mesh.npz"); P, N = [], []; g = np.random.default_rng(1)
        if NEUF: Z = np.load(SEMIS6 + ".npz"); I = {k[:-2]: None for k in Z.files if k.endswith("|v")}
        for n, x in I.items():
            if x and (x["mat"] != ["TBM960_CABINE"] or x["parent"]): continue
            V = Z[n + "|v"].astype(float)[Z[n + "|t"]]; a = np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1) / 2; k = np.repeat(np.arange(len(V)), (a / .0625).astype(int)); s, u = np.sqrt(g.random(len(k)))[:, None], g.random(len(k))[:, None]; q = np.vstack([V.mean(1), (1 - s) * V[k, 0] + s * (1 - u) * V[k, 1] + s * u * V[k, 2]]); P.append(q); N += [n] * len(q)
        _S.extend([cKDTree(np.vstack(P)), np.array(N)])
    return _S


def pieces(X, T):
    """nom d'origine de chaque triangle : piece la plus proche, puis vote par morceau d'un seul tenant, pese par la surface ; "(neuve)" si le morceau est a plus d'un demi-pouce de tout"""
    if not len(T): return np.zeros(0, "U40")      # matiere entierement devant la coupe : plus rien a nommer
    A, nm = semis(); V = X[T][:, :, :3]; e, i = A.query(V.mean(1)); n = nm[i].astype("U40"); a = np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1) + 1e-9; g = groupes(X[:, :3], T); u, k = np.unique(n, return_inverse=True); W = np.zeros((g.max() + 1, len(u))); np.add.at(W, (g, k), a); s = np.maximum(W.sum(1), 1e-12); m = W.max(1) / s; r = np.where(m[g] > .7, u[W.argmax(1)][g], n); d = np.zeros(g.max() + 1); np.add.at(d, g, a * e); return np.where((d / s)[g] > .5, "(neuve)", r)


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


def arriere(X, T):
    """triangles entierement derriere les deux jonctions, dans un ordre fixe, au millieme de pouce"""
    V = np.round(X[T][:, :, :3].reshape(-1, 9) / .001); V = V[(V[:, 2::3] < (A2 - .05) / .001).all(1)]; return V[np.lexsort(V.T)]


def mesure(d, p):
    """les deux triangles d'un demi-millimetre qui donnent sa taille au dernier niveau (plein_format.py) : a ne jamais retirer"""
    P = np.asarray(d.D[p["attributes"]["POSITION"]], float); I = np.asarray(d.D[p["indices"]]).reshape(-1, 3).astype(int); return len(I) <= 4 and np.ptp(P[I], axis=1).max() < .002


def elague(d):
    """matieres et images que plus aucune piece ne cite"""
    j = d.j; us = sorted({p["material"] for m in j["meshes"] for p in m["primitives"]}); partis = [m["name"] for i, m in enumerate(j["materials"]) if i not in us]
    if not partis: return []
    nv = {a: b for b, a in enumerate(us)}; j["materials"] = [j["materials"][i] for i in us]
    for m in j["meshes"]:
        for p in m["primitives"]: p["material"] = nv[p["material"]]
    L = []
    def va(x):
        if isinstance(x, dict): L.append(x) if isinstance(x.get("index"), int) else None; [va(v) for v in x.values()]
        elif isinstance(x, list): [va(v) for v in x]
    va(j["materials"]); us = sorted({x["index"] for x in L}); nv = {a: b for b, a in enumerate(us)}; j["textures"] = [j["textures"][i] for i in us]
    for x in L: x["index"] = nv[x["index"]]
    S = [s for x in j["textures"] for s in [x, *x.get("extensions", {}).values()] if "source" in s]; us = sorted({s["source"] for s in S}); nv = {a: b for b, a in enumerate(us)}; j["images"] = [j["images"][i] for i in us]
    for s in S: s["source"] = nv[s["source"]]
    return partis


def cabine(d, t, bilan, dp, tp, p, film):
    """une matiere de CABINE_MESH : region coupee, morceaux de l'equipage retires. dp, tp : le modele qui porte la peau. Rend (avant, apres, retours) ; 0 apres : la primitive n'a plus rien, elle est laissee telle quelle et l'appelant la retire."""
    X, T, K = prend(d, p, t["CABINE_MESH"]); avant = len(T); X0, T0 = X, T; nom = pieces(X, T); z = np.isin(nom, garde_devant()); TG, T, nom = T[z], T[~z], nom[~z]
    if NEUF and np.isin(nom, SOL6).any():                          # le plancher neuf du poste s'arrete a A6 : la moquette de la cabine simple finit la bande de 20 mm jusqu'au plancher de cabine
        z = np.isin(nom, SOL6); X, _, der = coupe(X, T[z], 2, SOUS6)[:3]; X, dessous, der = coupe(X, der, 2, A6)[:3]
        if len(dessous): u, i = np.unique(dessous, return_inverse=True); Y = X[u].copy(); Y[:, 1] -= PENTE6 * np.maximum(Y[:, 2] - A6, 0); dessous = i.reshape(-1, 3) + len(X); X = np.vstack([X, Y])
        TG = np.vstack([TG, der, dessous]).astype(np.int64); T, nom = T[~z], nom[~z]
    if not len(T): return avant, avant, 0
    g = groupes(X[:, :3], T); V = X[T][:, :, :3]; m = g.max() + 1; lo, hi = np.full((m, 3), 1e9), np.full((m, 3), -1e9); np.minimum.at(lo, g, V.min(1)); np.maximum.at(hi, g, V.max(1)); xa = np.maximum(np.abs(lo[:, 0]), np.abs(hi[:, 0]))
    part = (lo[:, 2] >= -154.0) | ((lo[:, 2] > -161.5) & (lo[:, 1] > 23.8) & (xa < 18.2)) | ((lo[:, 2] > A2) & (lo[:, 1] > Y1))                     # tout devant ; masques et lampes ; plafond
    c = V.mean(1); region = (c[:, 2] > A1) | ((c[:, 2] > A2) & (c[:, 1] > Y1)); ote = part[g]
    if bilan is not None: r = ote | region; [bilan.append((x, int((r & (nom == x)).sum()), int((~r & (nom == x)).sum()))) for x in np.unique(nom)]; bilan += [(x, 0, int(n_)) for x, n_ in zip(*np.unique(pieces(X, TG), return_counts=True))] if len(TG) else []
    rail = (hi[:, 1] < -15.2) & (lo[:, 1] > -16.1) & (xa < 16.6) & (np.minimum(np.abs(lo[:, 0]), np.abs(hi[:, 0])) > 3.4) & (hi[:, 0] - lo[:, 0] < 2.8) & (hi[:, 2] > A1) & (lo[:, 2] < RAILS); r = rail[g] & ~ote; TR = T[r]; T = T[~ote & ~r]      # rails des sieges : les neufs vont jusqu'a -160, les anciens reprennent la
    if len(TR): X, _, TR = coupe(X, TR, 2, RAILS)[:3]
    X, dev, der = coupe(X, T, 2, A1)[:3]; X, mil, fond = coupe(X, der, 2, A2)[:3]
    X, haut, bas = coupe(X, mil, 1, Y1)[:3]; T = np.vstack([fond, bas]); s1, s2 = peau(dp, tp, A1), peau(dp, tp, A2)
    def bord(T, k, v, libre):                                  # aretes du bord neuf : dans le plan de coupe, a un seul triangle
        a = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); a = a[(np.abs(X[a][:, :, k] - v) < 2e-4).all(1)]; h = np.sort(a, axis=1); u, i, n = np.unique(h, axis=0, return_index=True, return_counts=True); a = a[i[n == 1]]; return a[libre(X[a][:, :, :3].mean(1))]
    dans = lambda P: np.hypot(P[:, 0], P[:, 1] - 8) > 19        # le retour ne se fait que sur les parois, pas sur les objets
    e1 = bord(T, 2, A1, lambda P: dans(P) & (P[:, 1] <= Y1 + .01)); e2 = bord(T, 2, A2, lambda P: dans(P) & (P[:, 1] >= Y1 - .01)); e1, e2 = (e1[:0], e2[:0]) if film else (e1, e2); X, r1 = retour(X, e1, s1); X, r2 = retour(X, e2, s2); T = np.vstack([T, r1, r2, TG] + ([TR] if len(TR) else []))
    assert np.array_equal(arriere(X0, T0), arriere(X, T)), "la cabine arriere a bouge"; c = X[T][:, :, :3].mean(1); z = ((c[:, 2] > A1 + LEVRE) | (c[:, 2] > A2 + LEVRE) & (c[:, 1] > Y1 + LEVRE)) & ~np.isin(pieces(X, T), garde_devant()); assert not z.any(), "%d triangles restent devant la jonction : %s %s" % (z.sum(), np.unique(pieces(X, T)[z]), c[z][:6].round(1).tolist())
    if len(T): remet(d, p, t["CABINE_MESH"], X, T, K)
    return avant, len(T), len(r1) + len(r2)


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


def tout(q, dossier, sortie, compte=False):
    """Un niveau de chaque modele concerne : lit <dossier>, ecrit dans <sortie>. Rend le bilan ; les modeles sans changement ne sont pas ecrits."""
    os.makedirs(sortie, exist_ok=True); D_ = {m: gltf_ecrit.Doc("%s/%s_LOD%d.gltf" % (dossier, m, q)) for m in CONCERNES if os.path.exists("%s/%s_LOD%d.gltf" % (dossier, m, q))}; R, bilan, change = {}, [], {}; f = "TBM960_FUSELAGE"
    if f not in D_: D_[f] = gltf_ecrit.Doc("%smodel/%s_LOD%d.gltf" % (SRC, f, q)); D_[f].lu = True
    dp = D_[f]; tp = MO.positions(dp); poids = lambda d: sum(tri(d, p) for n in d.j["nodes"] if "mesh" in n for p in d.j["meshes"][n["mesh"]]["primitives"]); n0 = sum(poids(d) for d in D_.values())
    for modele, d in D_.items():
        if hasattr(d, "lu"): continue
        j = d.j; t = MO.positions(d); M = [m["name"] for m in j["materials"]]; mes = {n["name"]: j["meshes"][n["mesh"]] for n in j["nodes"] if "mesh" in n}; us = {}; fait = len(R)
        for m in j["meshes"]:
            for p in m["primitives"]:
                for a in {*p["attributes"].values(), p["indices"]}: us[a] = us.get(a, 0) + 1
        def seul(p): assert all(us[a] == 1 for a in p["attributes"].values()), "tableau partage"; return p
        def note(k, *v): R[k + (" | " + modele if LX.COUPE else "")] = tuple(int(x) for x in v)
        if "CABINE_MESH" in mes:
            L = []
            for p in mes["CABINE_MESH"]["primitives"]:
                m = M[p["material"]]
                if mesure(d, p): L.append(p); continue
                if m.endswith("ETIQUETTES"):
                    X, T, K = prend(d, p, t["CABINE_MESH"]); g = dedans(X, T); n = int((~g).sum()); note("CABINE_MESH " + m, len(T), n, 0)
                    if g.any() and n: remet(d, seul(p), t["CABINE_MESH"], X, T[~g], K)
                else: r = cabine(d, t, bilan if compte else None, dp, tp, seul(p), any(m.endswith(x) for x in FILMS)); n = r[1]; note("CABINE_MESH " + m, *r)
                if n: L.append(p)
            vifs = [p["material"] for p in L if not mesure(d, p)]
            for p in L:
                if mesure(d, p) and vifs and p["material"] not in vifs: p["material"] = vifs[0]
            assert L; mes["CABINE_MESH"]["primitives"] = L
        if "CABINE_PLAFONNIERS" in mes and "CABINE_PLAFONNIERS" not in ENTIERES:
            p = seul(mes["CABINE_PLAFONNIERS"]["primitives"][0]); X, T, K = prend(d, p, t["CABINE_PLAFONNIERS"]); a = X[T][:, :, 2].mean(1); g = a < A2
            if g.any() and not g.all(): note("CABINE_PLAFONNIERS", len(T), g.sum(), 0); remet(d, p, t["CABINE_PLAFONNIERS"], X, T[g], K)
        if modele == f:
            for p in list(mes["FUSELAGE_MESH"]["primitives"]):
                m = M[p["material"]]
                if interieure(m) and not mesure(d, p):       # refonte : tours de vitres et degivrage sont ranges ici
                    X, T, K = prend(d, p, t["FUSELAGE_MESH"]); nom = pieces(X, T); g = np.isin(nom, TOURS)
                    if compte: bilan += [(x, int((g & (nom == x)).sum()), int((~g & (nom == x)).sum())) for x in np.unique(nom)]
                    if g.any(): note("FUSELAGE_MESH " + m + " (tours de vitres)", len(T), (~g).sum(), 0); assert not g.all(); remet(d, seul(p), t["FUSELAGE_MESH"], X, T[~g], K)
        ou = ("FUSELAGE_MESH", "PORTE_PILOTE_MESH") if PORTE == "poste" else ("FUSELAGE_MESH",)
        for n in ou:                                           # inscriptions de l'ancien poste
            for p in mes.get(n, {"primitives": []})["primitives"]:
                if M[p["material"]] != "TBM960_ETIQUETTES": continue
                X, T, K = prend(d, p, t[n]); g = dedans(X, T)
                if g.any(): seul(p); assert not g.all(), n; note(n + " (inscriptions)", len(T), (~g).sum(), 0); remet(d, p, t[n], X, T[~g], K)
        if q in BOUCHE and "PORTE_PILOTE_MESH" in mes:
            import porte
            for p in mes["PORTE_PILOTE_MESH"]["primitives"]:
                X, T, K = prend(d, p, t["PORTE_PILOTE_MESH"]); g = porte.buse(X, T)
                if g.any(): assert not g.all() and g.sum() < 700, g.sum(); note("PORTE_PILOTE_MESH " + M[p["material"]] + " (buse de la bouche d'air)", len(T), (~g).sum(), 0); remet(d, seul(p), t["PORTE_PILOTE_MESH"], X, T[~g], K)
        if PORTE == "poste":
            assert not LX.COUPE, "PORTE = poste : seulement sur la 0.7.0"; n = "PORTE_PILOTE_MESH"
            if n in mes:
                P = mes[n]["primitives"]; c = [p for p in P if M[p["material"]] == "TBM960_CABINE"]
                if c and len(c) < len(P): note(n, sum(tri(d, p) for p in c), 0, 0); mes[n]["primitives"] = [p for p in P if p not in c]
            for n in ("PORTE_PILOTE_MESH", "FUSELAGE_MESH"):
                for p in mes.get(n, {"primitives": []})["primitives"]:
                    if M[p["material"]] != "TBM960_OUVRANTS": continue
                    X, T, K = prend(d, p, t[n]); V = X[T][:, :, :3]; g = np.zeros(len(T), bool)
                    for a, b in ANNEAUX: g |= ((V > np.array(a)) & (V < np.array(b))).all((1, 2))
                    if g.any() and not g.all(): seul(p); note(n + " (anneaux)", g.sum(), 0, 0); remet(d, p, t[n], X, T[~g], K)
                    if q <= 1: note(n + " (encadrement de la porte : triangles retires, sommets pousses, course en mm)", *derriere(d, seul(p), t[n], q))
            vides = [n for n in ("PP_BOUTON_MESH", "PP_LEVIER_INT_MESH") if n in mes]
            for n in vides: note(n, sum(tri(d, p) for p in mes[n]["primitives"]), 0, 0)
            if vides: d.retire_noeuds(vides)
        b = "%s/%s_LOD%d.gltf" % (sortie, modele, q)
        if len(R) > fait: d.purge(); change[modele] = elague(d); d.ecrit(b)
        else: [os.remove(x) for x in (b, b[:-5] + ".bin") if os.path.exists(x)]
    return dict(niveau=q, avant=n0, apres=sum(poids(d) for d in D_.values()), noeuds={k: list(v) for k, v in R.items()}, pieces=bilan, modeles=change)


def verifie(q, a, b, modele):
    """Tout ce qui ne devait pas changer dans un modele : identique au bit pres. Rend la liste des ecarts non voulus."""
    import hashlib
    def lire(f):
        d = gltf_ecrit.Doc("%s/%s_LOD%d.gltf" % (f, modele, q)); j = d.j; M = [m["name"] for m in j["materials"]]; R = {}
        def nomme(x):                                          # numero d'image -> nom de fichier : les numeros changent quand une matiere part
            if isinstance(x, dict): return {k: (json.dumps([(s if "source" not in s else j["images"][s["source"]]["uri"]) for s in [j["textures"][v], *j["textures"][v].get("extensions", {}).values()] if "source" in s]) if k == "index" else nomme(v)) for k, v in x.items()}
            return [nomme(v) for v in x] if isinstance(x, list) else x
        for n in j["nodes"]:
            R[n["name"]] = json.dumps({k: v for k, v in n.items() if k not in ("mesh", "children")}, sort_keys=True) + str(sorted(j["nodes"][c]["name"] for c in n.get("children", [])))
            if "mesh" in n:
                for p in j["meshes"][n["mesh"]]["primitives"]: R[n["name"] + " | " + M[p["material"]]] = hashlib.md5(b"".join(d.D[p["attributes"][k]].tobytes() for k in sorted(p["attributes"])) + d.D[p["indices"]].astype(np.uint32).tobytes()).hexdigest()
        for x in j.get("animations", []):
            for c in x["channels"]: s = x["samplers"][c["sampler"]]; R["%s > %s %s" % (x["name"], j["nodes"][c["target"]["node"]]["name"], c["target"]["path"])] = hashlib.md5(d.D[s["input"]].tobytes() + d.D[s["output"]].tobytes()).hexdigest()
        for m in j["materials"]: R["matiere " + m["name"]] = json.dumps(nomme(m), sort_keys=True)
        return R
    x, y = lire(a), lire(b); permis = {"CABINE_PLAFONNIERS | TBM960_LAMPE_CABINE", "FUSELAGE_MESH | TBM960_ETIQUETTES"}
    if PORTE == "poste": permis |= {"PORTE_PILOTE_MESH | TBM960_CABINE", "PORTE_PILOTE_MESH | TBM960_OUVRANTS", "FUSELAGE_MESH | TBM960_OUVRANTS", "PORTE_PILOTE_MESH | TBM960_ETIQUETTES", "PP_BOUTON_MESH", "PP_LEVIER_INT_MESH", "PP_BOUTON_MESH | TBM960_CABINE", "PP_LEVIER_INT_MESH | TBM960_CABINE", "PP_BOUTON", "PP_LEVIER_INT"}
    if q in BOUCHE: permis |= {k for k in x if k.startswith(("PORTE_PILOTE_MESH | TBM960_CABINE", "PORTE_PILOTE_MESH | TBM960_PORTES_INT"))}      # porte finale (25/12) : la buse figee y est en PORTES_INT
    return [k for k in sorted(set(x) | set(y)) if x.get(k) != y.get(k) and k not in permis and not k.startswith("CABINE_MESH | ") and not k.startswith("FUSELAGE_MESH | TBM960_CABINE") and not (k.startswith("matiere ") and k not in y)]


def fais(niveaux=range(5)):
    """Les cinq niveaux, sans et avec volumes de collision, dans <travail>/cabine."""
    B = []
    for q in niveaux:
        for s in ("model", "model_jeu"):
            if not os.path.isdir(SRC + s): continue
            b = tout(q, SRC + s, FAIT + "/" + s, q == 0 and s == "model"); e = [(m, x) for m in b["modeles"] for x in verifie(q, SRC + s, FAIT + "/" + s, m)]; assert not e, (q, s, e[:5])
            if s == "model": B.append(b)
    os.makedirs(FAIT, exist_ok=True); open(FAIT + "/bilan.json.neuf", "w", encoding="utf-8", newline="\n").write(json.dumps(B, ensure_ascii=False, indent=1)); os.replace(FAIT + "/bilan.json.neuf", FAIT + "/bilan.json"); return B


def applique(DST, pose, dit, alerte):
    B = fais(); obj = "paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/%s/model/"; touches = sorted({m for b in B for m in b["modeles"]})
    if NEUF:                                                   # fond noir derriere la tole (outils/doublure.py), niveaux vus du dedans
        import doublure
        for q in (0, 1):
            n = [doublure.ajoute(f, DST + "/model/TBM960_FUSELAGE_LOD1.gltf") for f in ("%s/%s/TBM960_CABINE_LOD%d.gltf" % (FAIT, s, q) for s in ("model", "model_jeu")) if os.path.exists(f)]; assert n, "doublure : modele de cabine absent"
        dit("doublure noire derriere la tole : %d triangles" % n[0])
    for b in B:
        for m in b["modeles"]:
            for x in ("gltf", "bin"):
                f = "%s_LOD%d.%s" % (m, b["niveau"], x); jeu = "model_jeu" if os.path.exists("%s/model_jeu/%s" % (FAIT, f)) else "model"
                for s, r in (("model", "model/" + f), ("model_jeu", "model_jeu/" + f), (jeu, obj % LX.DOSSIER[m] + f)):
                    if not os.path.exists("%s/%s/%s" % (FAIT, s, f)): continue
                    p = pose(r); shutil.copyfile("%s/%s/%s" % (FAIT, s, f), p + ".neuf"); os.replace(p + ".neuf", p)
    sys.path.insert(0, LX.SRC_AVION); import modeles_jeu
    if LX.COUPE:                                               # moins de sommets : les seuils d'affichage de la refonte redescendent d'autant
        import seuils
        for m in touches:
            R = seuils.ecrit(DST + "/model", m); L = {f: s for f, _, _, s in R}
            for r in ("model_jeu/%s.xml" % m, obj % LX.DOSSIER[m] + m + ".xml"):
                if not os.path.exists(DST + "/" + r): continue
                p = pose(r); assert os.stat(p).st_nlink == 1, p; x = y = open(p, encoding="utf-8").read()
                import re
                for f, s in L.items(): y = re.sub(r'minSize="[\d.]+" ModelFile="%s"' % re.escape(f), 'minSize="%g" ModelFile="%s"' % (s, f), y)
                if y != x: open(p + ".neuf", "w", encoding="utf-8", newline="\n").write(y); os.replace(p + ".neuf", p)
            dit("seuils d'affichage de %s : %s" % (m, ", ".join("%g %%" % s for _, _, _, s in R)))
    b = pose("model_jeu/empreinte.txt"); open(b + ".neuf", "w").write(modeles_jeu.empreinte(DST)); os.replace(b + ".neuf", b)
    dit("cabine simple : pieces du poste retirees de %s, triangles par niveau : " % ", ".join(touches) + ", ".join("%d -> %d" % (b["avant"], b["apres"]) for b in B) + " ; peau, vitres, porte pilote et cabine arriere identiques" if PORTE == "fuselage" else "cabine simple : pieces du poste et garniture de la porte pilote retirees")
    p = sorted({x for b in B for L in b["modeles"].values() for x in L})
    if p: dit("matieres que plus aucune piece ne cite, retirees des modeles : " + ", ".join(p))


if __name__ == "__main__":
    for b in fais([int(x) for x in sys.argv[1:]] or range(5)):
        print("niveau %d : %d -> %d triangles ; %s" % (b["niveau"], b["avant"], b["apres"], b["modeles"]))
        for k, v in b["noeuds"].items(): print("   %-60s %6d -> %6d (retours %d)" % (k, *v))
        for x in b["pieces"]: print("      %-34s retires %6d   gardes %6d" % tuple(x))

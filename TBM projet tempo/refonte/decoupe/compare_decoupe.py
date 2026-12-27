# -*- coding: utf-8 -*-
"""Compare l'ancien module TBM960_FUSELAGE aux quatre modules qui le remplacent, reunis. Variante de refonte/outils/compare_modeles.py.
    python compare_decoupe.py <dossier de l'ancien modele> <dossier des quatre modeles> [json=tableau.json] [tol=0.5] [refait=1]
refait=1 : le fichier maitre a ete refait depuis. Restent obligatoires : un noeud et une animation dans un seul module, memes animations, memes cibles, memes durees. Le reste (noeuds fixes, peres, poses, matieres, images) a le droit de changer : les ecarts sont ecrits « a voir », sans echec, et les triangles ne sont pas cherches un a un.
Par niveau : memes noeuds, memes animations (cibles, durees, poses a 0, 1/4, 1/2, 3/4, 1), memes matieres et images, triangles ; un noeud ou une animation n'est que dans un seul module.
Au niveau 0, chaque triangle est retrouve un a un : meme place (0,05 mm), meme cote, meme matiere, meme image ; ceux de l'ancien modele qui manquent doivent etre des faces cachees.
Puis le tableau par module et par niveau : triangles, sommets, matieres, lots, seuil ecrit, plancher du jeu, distance jusqu'ou le niveau 0 s'affiche aux reglages Ultra, High, Medium (ecran du joueur). Code de sortie 1 au premier ECHEC."""
import json, os, re, sys
import numpy as np
from scipy.spatial import cKDTree
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, "..", "avion", "src"))
from gltf_np import Modele
import decoupe as DC, plein_format as PF
A = [a for a in sys.argv[1:] if "=" not in a]; O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); REF, NEUF = A[:2]; TOL = float(O.get("tol", .5)); REFAIT = O.get("refait") == "1"; ECHECS = 0; ANCIEN = "TBM960_FUSELAGE"; F, ECRAN = 1834.0, 1440.0
RACINES = set(DC.MODELES[1:]) | {DC.FIXES[m] for m in DC.MODELES}                # noeuds que la coupe ajoute : trois racines, un maillage fixe par module


def dit(ok, t, libre=False):
    """libre : a le droit de changer quand le fichier maitre a ete refait"""
    global ECHECS
    if not ok and libre and REFAIT: print("a voir " + t, flush=True); return
    ECHECS += not ok; print(("ok    " if ok else "ECHEC ") + t, flush=True)


def court(L, n=14): L = sorted(L); return ", ".join(map(str, L[:n])) + (" ... (%d en tout)" % len(L) if len(L) > n else "")
def noms(m): return {n["name"] for n in m.N}
def prims(m): return [p for n in m.N if "mesh" in n for p in m.j["meshes"][n["mesh"]]["primitives"]]
def compte(m): L = prims(m); a = m.j["accessors"]; return sum(a[p["indices"]]["count"] for p in L) // 3, sum(a[p["attributes"]["POSITION"]]["count"] for p in L), len(L), len({p["material"] for p in L})


def images(m): return {os.path.basename(i["uri"]) for i in m.j.get("images", [])}


def anims(m):
    d = {}
    for a in m.j.get("animations", []): d[a["name"]] = (max(float(m.lit(s["input"]).astype(float)[-1]) for s in a["samplers"]), {m.N[c["target"]["node"]]["name"] for c in a["channels"]})
    return d


def chemin(m, n):
    """ancetres d'un noeud, sans la racine"""
    return tuple(x for x in m.ancetres([y["name"] for y in m.N].index(n)) if x not in DC.MODELES)


def distance(R, pour): return R / np.sin(np.arctan(pour / 100 * ECRAN / 2 / F))
def seuils(d, m): return [(float(a), b) for a, b in re.findall(r'<LOD minSize="([\d.]+)" ModelFile="([^"]+)"', open(os.path.join(d, m + ".xml"), encoding="utf-8").read())]


def soupe(L):
    """tous les triangles visibles : places, images, numero de matiere, noeud"""
    X, U, M, N = [], [], [], []
    for m in L:
        for n, (i, k), mt, P, I in m.morceaux():
            if "ASOBO_material_invisible" in mt.get("extensions", {}): continue
            p = m.j["meshes"][m.N[i]["mesh"]]["primitives"][k]; u = m.lit(p["attributes"]["TEXCOORD_0"]).astype(float); X.append(P[I]); U.append(u[I]); M += [mt["name"]] * len(I); N += [n] * len(I)
    X, U, M, N = np.concatenate(X), np.concatenate(U), np.array(M), np.array(N); u, v = X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]; aide = (np.abs(np.linalg.norm(u, axis=1) - .0005) < 4e-6) & (np.abs(np.linalg.norm(v, axis=1) - .0005) < 4e-6) & (np.abs((u * v).sum(1)) < 3e-9)      # triangles d'aide d'un demi-millimetre (champ_peaux.py, plein_format.py) : ils marquent une boite, on ne les compare pas
    return X[~aide], U[~aide], M[~aide], N[~aide]


def un_a_un(a, b):
    """retrouve chaque triangle de b dans a. Rend le masque des triangles de a retrouves, et les fautes de b"""
    Xa, Ua, Ma, Na = a[:4]; Xb, Ub, Mb, Nb = b[:4]; na, nb = (np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]) for X in (Xa, Xb)); aire = lambda n: np.linalg.norm(n, axis=1) / 2; T = cKDTree(Xa.mean(1)); d, k = T.query(Xb.mean(1), k=8, distance_upper_bound=2e-4); trouve = np.zeros(len(Xb), bool); image = np.zeros(len(Xb)); qui = np.full(len(Xb), -1)
    for c, serre in [(c, s) for s in (True, False) for c in range(8)]:              # d'abord meme place et meme image (deux triangles jumeaux se confondent sur le plan de symetrie), puis meme place seulement
        i = np.nonzero(~trouve & np.isfinite(d[:, c]))[0]
        if not len(i): continue
        j = k[i, c]; meilleur = np.full(len(i), np.inf); im = np.zeros(len(i))
        for t in range(3):                                                        # meme triangle, premier sommet different
            e = np.linalg.norm(Xb[i] - Xa[j][:, np.roll(np.arange(3), t)], axis=2).max(1); v = np.abs(Ub[i] - Ua[j][:, np.roll(np.arange(3), t)]).max((1, 2)); z = e < meilleur; meilleur = np.where(z, e, meilleur); im = np.where(z, v, im)
        ok = (meilleur < 5e-5) & (Ma[j] == Mb[i]) & (~np.array(serre) | (im < 1e-4)); trouve[i[ok]] = True; qui[i[ok]] = j[ok]; image[i[ok]] = im[ok]
    r = np.zeros(len(Xa), bool); r[qui[trouve]] = True; return r, trouve, image, aire(na), aire(nb)


def diagonales(Xb, Xa):
    """les triangles Xb sont-ils dans la surface des triangles Xa ? Une face a plusieurs cotes peut etre coupee autrement : memes points, autres diagonales. Rend l'ecart au plus, en mm"""
    if not len(Xb) or not len(Xa): return 0.0 if not len(Xb) else 1e9
    p = np.array([(i, j, 8 - i - j) for i in range(9) for j in range(9 - i)], float) / 8; P = np.einsum("kj,tjc->tkc", p, Xb).reshape(-1, 3); m = np.full(len(P), 1e9)
    for A in Xa:
        u, v = A[1] - A[0], A[2] - A[0]; n = np.cross(u, v); l = np.linalg.norm(n)
        if l < 1e-12: continue
        n /= l; w = P - A[0]; h = w @ n; uu, uv, vv = u @ u, u @ v, v @ v; de = uu * vv - uv * uv; s, t = (vv * (w @ u) - uv * (w @ v)) / de, (uu * (w @ v) - uv * (w @ u)) / de; m = np.minimum(m, np.where((s > -1e-3) & (t > -1e-3) & (s + t < 1.001), np.abs(h), 1e9))
    return float(m.max() * 1000)


TAB = []
for q in range(5):
    a = Modele(os.path.join(REF, "%s_LOD%d.gltf" % (ANCIEN, q))); B = {m: Modele(os.path.join(NEUF, "%s_LOD%d.gltf" % (m, q))) for m in DC.MODELES}; na = noms(a); nb = {m: noms(b) for m, b in B.items()}; tous = set().union(*nb.values())
    print("== niveau %d : %s -> %s" % (q, compte(a), " + ".join(str(compte(b)[0]) for b in B.values())))
    double = {n for n in tous if sum(n in s for s in nb.values()) > 1}; dit(not double, "aucun noeud dans deux modules %s" % (court(double) if double else "")); manque = na - tous
    dit(not manque or q > 1, "noeuds de l'ancien modele absents : %s" % (court(manque) or "aucun"), True); neufs = tous - na - RACINES
    if neufs: print("      noeuds nouveaux : " + court(neufs))
    aa = anims(a); ab = {m: anims(b) for m, b in B.items()}; ou = {n: [m for m in ab if n in ab[m]] for n in set(aa).union(*ab.values())}; dit(set(ou) == set(aa) and all(len(v) == 1 for v in ou.values()), "%d animations, chacune dans un seul module%s" % (len(aa), "" if set(ou) == set(aa) else " ; manquent ou en trop : " + court(set(ou) ^ set(aa))))
    if q < 2: dit(all(chemin(a, n) == chemin(B[m], n) for m in B for n in na & nb[m]), "memes parents pour chaque noeud", True)
    pire = (0, 0, "", "", 0); W0 = a.mondes(); ia = {x["name"]: i for i, x in enumerate(a.N)}
    for n, L in ou.items():
        if n not in aa or not L: continue
        b = B[L[0]]; (da, va), (db, vb) = aa[n], ab[L[0]][n]
        if va != vb: (dit(q > 1, "animation %s : noeuds vises differents %s" % (n, court(va ^ vb))) if q < 2 else print("      animation %s : noeuds vises differents a ce niveau %s" % (n, court(va ^ vb))))
        if abs(da - db) > .002: dit(False, "animation %s : duree %.3f -> %.3f s" % (n, da, db))
        ib = {x["name"]: i for i, x in enumerate(b.N)}
        for f in (0, .25, .5, .75, 1):
            Wa, Wb = a.mondes({n: da * f}), b.mondes({n: db * f})
            for x in na & nb[L[0]]:
                Ma, Mb = Wa[ia[x]], Wb[ib[x]]; e = float(np.linalg.norm(Ma[:3, 3] - Mb[:3, 3])) * 1000; g = float(np.degrees(np.arccos(np.clip((np.trace(Ma[:3, :3].T @ Mb[:3, :3]) - 1) / 2, -1, 1))))
                if max(e / TOL, g / .2) > max(pire[0] / TOL, pire[1] / .2): pire = (e, g, x, n, f)
    dit(pire[0] <= TOL and pire[1] <= .2, "poses a 0, 1/4, 1/2, 3/4, 1 : ecart au plus %.3f mm et %.3f degre (%s, %s a %.2f)" % pire, True)
    ma, mb = ({x["name"] for x in m.j.get("materials", [])} for m in (a,)).__next__(), set().union(*({x["name"] for x in b.j.get("materials", [])} for b in B.values())); dit(q > 0 or ma == mb, "matieres : %d -> %d ; perdues : %s ; nouvelles : %s" % (len(ma), len(mb), court(ma - mb) or "aucune", court(mb - ma) or "aucune"), True)
    i1, i2 = images(a), set().union(*(images(b) for b in B.values())); dit(q > 0 or i1 == i2, "images : %d -> %d ; perdues : %s ; nouvelles : %s" % (len(i1), len(i2), court(i1 - i2) or "aucune", court(i2 - i1) or "aucune"), True)
    if q == 0 and not REFAIT:
        sa, sb = soupe([a]), soupe(list(B.values())); r, t, im, Aa, Ab = un_a_un(sa, sb); gros = Ab > 1e-9; avec_image = {x["name"] for b in B.values() for x in b.j["materials"] if '"index"' in json.dumps(x)}
        autres = [(n, diagonales(sb[0][~t & gros & (sb[3] == n)], sa[0][~r & (sa[3] == n)])) for n in sorted(set(sb[3][~t & gros].tolist()))]; pire_ = max([e for _, e in autres], default=0.0)
        dit(pire_ < .05, "niveau 0 : %d triangles sur %d retrouves un a un dans l'ancien modele (meme place, meme cote, meme matiere)%s" % (t.sum(), len(t), "" if t.all() else " ; %d autres sont dans la meme surface a %.3f mm pres, coupee par d'autres diagonales : %s" % ((~t).sum(), pire_, court({n for n, _ in autres}))))
        im = np.where(np.isin(sb[2], list(avec_image)), im, 0); dit((im[t] > 1e-4).sum() <= 2, "niveau 0 : meme place dans l'image pour les matieres qui en ont une, %d triangles a plus de 1/10000 (au plus %.5f)" % ((im[t] > 1e-4).sum(), im[t].max())); print("      faces de l'ancien modele laissees : %d triangles, %.2f m2 ; par noeud : %s" % ((~r).sum(), Aa[~r].sum(), ", ".join("%s %d" % (n, k) for n, k in sorted(((n, int((~r & (sa[3] == n)).sum())) for n in set(sa[3].tolist())), key=lambda x: -x[1])[:12])))
        np.savez_compressed(os.path.join(ICI, "travail", "laissees.npz"), X=sa[0][~r].astype(np.float32), noeud=sa[3][~r])
RAY = {}
for qui, d, M in (("avant", REF, (ANCIEN,)), ("apres", NEUF, DC.MODELES)):
    for m in M:
        S = seuils(d, m); lo, hi = PF.boite(Modele(os.path.join(d, S[-1][1]))); R = float(np.linalg.norm(hi - lo) / 2); lo, hi = PF.boite(Modele(os.path.join(d, S[0][1]))); SEUL = float(np.linalg.norm(hi - lo) / 2)      # sphere mesuree par le jeu ; celle de la seule boite du module
        for q, (s, f) in enumerate(S): t, v, l, k = compte(Modele(os.path.join(d, f))); TAB.append(dict(quand=qui, module=m, niveau=q, triangles=t, sommets=v, lots=l, matieres=k, seuil=s, rayon=R, rayon_seul=SEUL, plancher={x: DC.plancher(v, x) for x in DC.REGLAGES_JEU}, jusqua={x: (None if q == len(S) - 1 else float(distance(R, max(s, DC.plancher(v, x))))) for x in DC.REGLAGES_JEU}))
print("\n%-6s %-19s %s %9s %8s %5s %5s %7s   plancher U / H / M (%%)     affiche jusqu'a (m) U / H / M   sphere" % ("", "module", "n", "triangles", "sommets", "lots", "mat.", "seuil"))
for x in TAB: print("%-6s %-19s %d %9d %8d %5d %5d %7.1f   %6.1f %6.1f %6.1f        %s   %.2f m" % (x["quand"], x["module"], x["niveau"], x["triangles"], x["sommets"], x["lots"], x["matieres"], x["seuil"], *x["plancher"].values(), " ".join("     -" if v is None else "%6.1f" % v for v in x["jusqua"].values()), x["rayon"]))
if O.get("json"): json.dump(TAB, open(O["json"], "w"), indent=1)
print("RESULTAT : %d echec(s)" % ECHECS); sys.exit(1 if ECHECS else 0)

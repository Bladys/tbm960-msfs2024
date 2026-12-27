# -*- coding: utf-8 -*-
"""Controle de la place retenue avec les vrais maillages (tablette LOD0 contre le poste et le fuselage du projet).
 1. ce que la tablette cache, vue par vue : compte de pixels par piece, avec et sans la tablette
 2. lisibilite : angle entre l'ecran et le regard, distance, taille apparente
 3. distances : volant dans toute sa course, corps du pilote, parois, glace sous les ventouses
 4. porte pilote qui s'ouvre : distance entre le support + la tablette et tout ce qui est fixe
python controle_place.py [dossier model]"""
import json, os, sys
import numpy as np
from collections import Counter
from scipy.spatial import cKDTree
import geo as G, rend as R, place as P, pose as S, vue as V
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(G.ICI, "..", "sortie", "model"); pl = json.load(open(os.path.join(G.ICI, "place.json"))); M, info = S.pose(pl["centre"], pl["cap"], pl["tangage"], pl["contact"], pl["normale"], pl["ligne"]); A, C = info["A"], info["C"]; O = G.OEIL
np.set_printoptions(precision=3, suppress=True)


def seme(T, pas):
    """points sur les triangles, un tous les pas metres environ"""
    L = [T.reshape(-1, 3)]; e = np.linalg.norm(T - np.roll(T, 1, 1), axis=2).max(1); n = np.ceil(e / pas).astype(int)
    for k in np.unique(n[n > 1]):
        q = T[n == k]; i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); g = (i + j) <= k; u, v = i[g] / k, j[g] / k; w = np.stack([1 - u - v, u, v], 1); L.append(np.einsum("pw,twc->tpc", w, q).reshape(-1, 3))
    return np.unique(np.round(np.concatenate(L), 5), axis=0)


m = G.Modele(os.path.join(MOD, "TBM960_TABLETTE_LOD0.gltf")); N = {}
for nom, cle, mat, X, I in m.morceaux({"TAB_CORPS": 10 / 3., "TAB_GRIFFES": 10 / 3., "TAB_PORTE": 0.}): N[m.N[cle[0]]["name"]] = X[I]
TAB = np.concatenate([N["TAB_CORPS"], N["TBM960_ECRAN_T"]]); SUP = np.concatenate([N["TAB_SUPPORT"], N["TAB_GRIFFES"]]); PT, PS = seme(TAB, .004), seme(SUP, .004); PM = np.r_[PT, PS]; PMF = np.unique(np.round(PM / .003).astype(int), axis=0) * .003
# ---------------------------------------------------------------- 2
E = np.array([[x, -.0052, z] for x in np.linspace(-.122, .122, 25) for z in np.linspace(-.082, .082, 17)]) @ A.T + C; g = A[:, 1]; d = C - O; dist = np.linalg.norm(d); co = np.array([[x, -.0052, z] for x, z in ((-.122, -.082), (.122, -.082), (.122, .082), (-.122, .082))]) @ A.T + C - O; u = co / np.linalg.norm(co, axis=1)[:, None]; ang = lambda a, b: np.degrees(np.arccos(np.clip(a @ b, -1, 1)))
print("centre %s ; cap %.1f, site %.1f depuis l'oeil ; distance %.3f m ; angle ecran / regard %.1f deg ; aux coins %s" % (C, np.degrees(np.arctan2(-d[0], d[2])), np.degrees(np.arcsin(d[1] / dist)), dist, ang(d / dist, g), [round(float(ang(x, g)), 1) for x in u])); print("taille apparente : %.1f x %.1f deg ; le PFD : %.1f x %.1f deg" % (ang(u[0], u[1]), ang(u[1], u[2]), *(lambda c: (ang(c[0], c[1]), ang(c[1], c[2])))([v / np.linalg.norm(v) for v in np.array([(.456, .264, -2.876), (.194, .264, -2.876), (.194, .427, -2.876)]) - O])))
print("part de l'ecran dans la vue PILOTE_VFR : %.0f %%" % (100 * P.cone(E - O).mean()))
# ---------------------------------------------------------------- 1
SANS, AVEC = R.avion(), R.avion(MOD); nt = len(np.concatenate(SANS.M))
def table(D):
    n = np.empty(len(np.concatenate(D.M)), object)
    for deb, k, mod, nd, (i, pr), nom, mat in D.T: n[deb:deb + k] = "%s | %s" % (nd if isinstance(nd, str) else nom, mat if isinstance(mat, str) else mat.get("name", ""))
    return n
ta, tb = table(SANS), table(AVEC); print("exemple de noms :", ta[0], "/", tb[-1])
for cam in ("PILOTE_VFR", "PILOTE_IFR", "PILOTE_ATTERRISSAGE", "REGARD_GAUCHE_AVANT", "REGARD_GAUCHE", "COPILOTE"):
    Ia, Xa = R.image(SANS, cam, None, 1600, 900); Ib, Xb = R.image(AVEC, cam, None, 1600, 900); a, b = Xa[..., 0].astype(int), Xb[..., 0].astype(int); tab = (b >= nt); av = Counter(ta[a[(a >= 0)]]); ca = Counter(ta[a[tab & (a >= 0)]]); ciel = tab & (a < 0)
    print("%s : la tablette couvre %.1f %% de l'image, dont dehors %.1f %% ; pieces cachees (pixels, part de la piece) : %s" % (cam, 100 * tab.mean(), 100 * ciel.mean(), ", ".join("%s %d (%.0f %%)" % (k, n, 100 * n / av[k]) for k, n in ca.most_common(14))))
    if ciel.any(): y = np.nonzero(ciel.any(1))[0][0]; print("      dehors cache : plus haut pixel a la ligne %d sur 900" % y)
# ---------------------------------------------------------------- 3
dv, iv = P.AY.query(PM); print("volant, toute sa course : %.1f mm (point %s)" % (dv.min() * 1000, PM[dv.argmin()])); print("corps du pilote (mm) :", {k: round(v * 1000) for k, v in P.dist_corps(PM).items()})
bas = PS[np.linalg.norm(np.cross(PS - info["contact"], info["n"]), axis=1) < .09]; h = (bas - info["contact"]) @ info["n"]; b = bas[h < .0035]; t, i = P.touche(b + .05 * info["n"], np.tile(-info["n"], (len(b), 1))); e = (t - .05) * 1000; e = e[np.isfinite(e)]; print("dessous des ventouses : %d points, distance au verre %.1f a %.1f mm (negatif : dans le verre)" % (len(e), e.min(), e.max()))
# ---------------------------------------------------------------- 4
def scene(f, temps, garde):
    q = G.Modele(os.path.join(G.MOD, f)); L = []
    for nom, cle, mat, X, I in q.morceaux(temps):
        an = q.ancetres(cle[0])
        if garde(an) and not mat.get("name", "").startswith("TBM960_COL") and "ZONE" not in mat.get("name", ""): L.append(X[I])
    return np.concatenate(L)
piv = np.array(m.N[[n["name"] for n in m.N].index("TAB_PORTE")]["translation"]); a = next(a for a in m.j["animations"] if a["name"] == "TAB_PORTE"); tp, rp = m.lit(a["samplers"][0]["input"]), m.lit(a["samplers"][0]["output"])
FIX = np.concatenate([scene("TBM960_FUSELAGE_LOD0.gltf", None, lambda an: "PORTE_PILOTE" not in an and "ISSUE_BAIE_MESH" not in an), scene("TBM960_POSTE_LOD0.gltf", None, lambda an: "PANEL_COLLISION" not in an and not any("MASQUE" in x for x in an))]); TOUR = []
for f in np.linspace(0, 1, 21):
    t = f * tp[-1]; k = int(np.clip(np.searchsorted(tp, t, "right") - 1, 0, len(tp) - 2)); h = (t - tp[k]) / (tp[k + 1] - tp[k]); q = rp[k] * (1 - h) + rp[k + 1] * h; TOUR.append(piv + (PM[::7] - piv) @ G.quat(q / np.linalg.norm(q)).T)
TOUR = np.concatenate(TOUR); lo, hi = TOUR.min(0) - .06, TOUR.max(0) + .06; k = ((FIX.min(1) < hi) & (FIX.max(1) > lo)).all(1); FIX = FIX[k]; QF = seme(FIX, .008); QF = QF[((QF > lo) & (QF < hi)).all(1)]; QF = np.unique(np.round(QF / .003).astype(int), axis=0) * .003; print("parties fixes autour de la porte : %d triangles, %d points" % (len(FIX), len(QF))); AF = cKDTree(QF); pire = []
POR = scene("TBM960_FUSELAGE_LOD0.gltf", None, lambda an: "PORTE_PILOTE" in an); AP = cKDTree(seme(POR, .004)); dp = AP.query(PM)[0]; pt = AP.query(PT)[0]; print("distance a la porte elle-meme : tablette %.1f mm ; support (ventouses posees) %.1f mm" % (pt.min() * 1000, dp.min() * 1000))
for f in np.linspace(0, 1, 41):
    t = f * tp[-1]; k = int(np.clip(np.searchsorted(tp, t, "right") - 1, 0, len(tp) - 2)); h = (t - tp[k]) / (tp[k + 1] - tp[k]); q = rp[k] * (1 - h) + rp[k + 1] * h; q = q / np.linalg.norm(q); W = piv + (PMF - piv) @ G.quat(q).T; r = AF.query(W)[0]; i = r.argmin(); pire.append((r[i], f, W[i], np.degrees(2 * np.arccos(min(1, abs(q[3]))))))
print("porte pilote de fermee a ouverte (%.0f deg) : distance la plus courte aux parties fixes" % pire[-1][3]); [print("   ouverture %3.0f %% (%.0f deg) : %.1f mm en %s" % (100 * p[1], p[3], p[0] * 1000, p[2])) for p in pire[::4]]; p = min(pire, key=lambda p: p[0]); print("   minimum : %.1f mm a %.0f %% d'ouverture, en %s" % (p[0] * 1000, 100 * p[1], p[2]))

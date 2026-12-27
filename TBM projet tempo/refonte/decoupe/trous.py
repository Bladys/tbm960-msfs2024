# -*- coding: utf-8 -*-
"""Trous des niveaux de detail : pixels ou un niveau montre le ciel, ou une surface decalee, la ou l'ancien modele complet (niveau 0, d'un bloc, toutes ses faces) montre l'avion. Une face vue de dos ne compte pas, comme dans le jeu.
    python trous.py <dossier des modeles juges> <niveau, ou niveaux par module : 1 ou 1,1,2,1> [etat=ouvert|ferme] [n=vues par zone] [temoin=<dossier de l'ancien modele>] [graine=5] [dist=8,10,13 : distances imposees, en metres, au lieu du hasard] [limite=<% de pixels faux, contours compris : code de sortie 1 au-dela>]
Niveau 0 : 220 appareils autour de l'avion (0,6 a 7 m), dans la cabine et dans les embrasures, tires avec d'autres graines que l'exporteur. Autres niveaux : l'oeil de la photo du joueur (13 m) tourne vers cinq zones, puis des vues au hasard
aux distances ou le niveau se montre (capot, ailes et train poses autour, au niveau 0, dans les deux scenes), a une fois et demie la finesse de l'ecran. Un pixel est faux si l'ecart, mesure en travers de la surface, depasse la tolerance ; `au milieu` : ses huit voisins sont sur la meme surface, ce n'est pas un contour
decale d'un pixel. Image des pires vues dans travail/."""
import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); T = os.path.normpath(os.path.join(ICI, "..", "..")); sys.path.insert(0, ICI)
from rapide import SC, VU
import numpy as np, collections, time, subprocess
import decoupe as DC, reduction as RD
from gltf_np import Modele
from PIL import Image
D, quel = sys.argv[1], sys.argv[2]; opt = dict(a.split("=", 1) for a in sys.argv[3:]); NB = int(opt.get("n", 8)); ETAT = opt.get("etat", "ouvert"); TEMOIN = opt.get("temoin", os.path.join(T, "refonte", "avion", "reference_model")); GRAINE = int(opt.get("graine", 5))
mods = lambda d: [m[7:] for m in DC.MODELES] if os.path.exists(os.path.join(d, "TBM960_PORTES_LOD0.gltf")) else ["FUSELAGE"]; NIV = [int(x) for x in quel.split(",")]; NIV = NIV * len(mods(D)) if len(NIV) == 1 else NIV; F = 1834.0; ZOOM = 1.5; PIRE = max(NIV); ANCIEN = mods(D) == ["FUSELAGE"]
OUV = dict(PORTE_CABINE=6.67, PORTE_PILOTE=5.33, PORTE_COFFRE=5.0) if ETAT == "ouvert" else {}; SAUTE = ("IMMAT", "GPU_CABLE", "CABLE_")
TOL = (.0015, .010, .015, .040, .25)[PIRE]                                        # ecart admis en travers de la surface (metres)
Z = dict(porte_cabine=(.8, .30, -5.15), porte_pilote=(.75, .25, -2.75), queue=(.0, .8, -9.0), nez=(.6, .0, -2.1), milieu=(.7, .2, -6.6), carenage=(.65, -.45, -5.4)); DIST = [float(x) for x in opt["dist"].split(",")] if "dist" in opt else None; Z.pop("carenage" if not DIST else None, None); OEIL = np.load(os.path.join(T, "pause_2412", "retour_2512", "cam1.npy"))[:3]; LOIN = {0: (.6, 7), 1: (7, 20), 2: (14, 40), 3: (35, 100), 4: (100, 250)}[PIRE]
AUTRES = [m for m in ("CAPOT", "AILE_GAUCHE", "AILE_DROITE", "TRAIN", "POSTE")]; CP = os.path.join(T, "refonte", "avion", "projet", "model")
OUTIL = os.path.join(ICI, "images.exe"); TMP = os.path.join(ICI, "travail", "tmp_images"); os.makedirs(TMP, exist_ok=True)
if not os.path.exists(OUTIL) or os.path.getmtime(OUTIL) < os.path.getmtime(OUTIL[:-3] + "cs"): r = subprocess.run([RD.CSC, "/nologo", "/o+", "/platform:x64", "/out:" + OUTIL, OUTIL[:-3] + "cs"], capture_output=True, text=True); assert r.returncode == 0, r.stdout


def scene(d, niveaux):
    S = []
    for m, n in zip(mods(d), niveaux):
        L = {a["name"]: max(float(M.lit(s["input"])[-1]) for s in a["samplers"]) for M in [Modele(os.path.join(d, "TBM960_%s_LOD0.gltf" % m))] for a in M.j.get("animations", [])}; S += SC.charge([m], {m: {k: min(v, L[k]) for k, v in OUV.items() if k in L}}, niveau=n, dossier=d)
    return [s for s in S if not s["noeud"].startswith(SAUTE)]


def images(X, C, L, H):
    """(appareils, H, L, 4) : triangle, place dans le triangle, distance"""
    f = [os.path.join(TMP, "i%d.%s" % (os.getpid(), e)) for e in ("tri", "drap", "sortie", "cam")]; open(f[0], "wb").write(np.array([len(X)], "<i4").tobytes() + np.ascontiguousarray(X, "<f4").tobytes()); np.zeros(len(X), np.uint8).tofile(f[1]); open(f[3], "wb").write(np.array([len(C)], "<i4").tobytes() + np.ascontiguousarray(C, "<f4").tobytes()); FA = VU._attente(); place = FA.prend("rayon", 2, 300) if FA else None
    try: r = subprocess.run([OUTIL, "image"] + f + ["%dx%d" % (L, H), "6", "0"], capture_output=True, text=True); assert r.returncode == 0, r.stdout + r.stderr; return np.fromfile(f[2], "<f4").reshape(len(C), H, L, 4)
    finally:
        if FA: FA.rend(place)
        for x in f:
            if os.path.exists(x): os.remove(x)


def appareils(X):
    """(nom, appareil) ; X : triangles du temoin"""
    r = np.random.default_rng(GRAINE); L = []
    if PIRE == 0:
        n = np.zeros(len(X), np.uint8); C = VU.autour(X, 400, *LOIN, 1.0, 900 + GRAINE, -.9); C[:, 9] = .55; C = C[VU.dehors(X, n, C[:, :3], dossier=TMP)][:160]; L += [("autour", c) for c in C]
        p = r.uniform((-.33, .10, -6.5), (.33, .66, -3.1), (500, 3))      # la ou un oeil peut aller : ni au-dessus du plafond, ni derriere la planche de bord
        if ETAT == "ouvert": p = np.vstack([p, r.uniform((.45, -.15, -5.45), (1.2, .7, -4.95), (150, 3)), r.uniform((.45, -.1, -3.25), (1.2, .55, -2.95), (100, 3))])
        d = r.normal(size=p.shape); d[:, 1] *= .7; c = VU.camera(p, p + d / np.linalg.norm(d, axis=1, keepdims=True), 1.0); bon = np.nonzero(VU.possibles(X, n, c, dossier=TMP))[0]; r.shuffle(bon); return L + [("cabine", c[k]) for k in bon[:120]]
    c = lambda o, z: VU.camera(np.array([o], float), np.array([Z[z]], float), 400 / (F * ZOOM * (1 if PIRE < 2 else max(1, np.linalg.norm(np.array(o) - Z[z]) / 13))))[0]
    if PIRE < 2 and not DIST: L += [(z, c(OEIL, z)) for z in Z]
    for z in Z:
        for k_ in range(NB): ph = r.uniform(-.2, np.pi + .2) if z != "queue" else r.uniform(0, 2 * np.pi); y = r.uniform(-.12, .6); d = DIST[k_ % len(DIST)] if DIST else np.exp(r.uniform(*np.log(LOIN))); L.append((z, c(np.array(Z[z]) + d * np.array([np.cos(y) * np.sin(ph), np.sin(y), np.cos(y) * np.cos(ph)]), z)))
    return L


t0 = time.time(); AU = [s for s in SC.charge(AUTRES, {}, niveau=0, dossier=CP) if not s["noeud"].startswith(SAUTE)]; S0, S1 = scene(TEMOIN, [0] * 4) + AU, scene(D, NIV) + AU; MOI = np.array([s["module"] not in AUTRES for s in S0]); V0, V1 = [np.concatenate([s["V"] for s in S]) for S in (S0, S1)]; pc0 = np.concatenate([np.full(len(s["V"]), k) for k, s in enumerate(S0)]); nom0 = np.array([s["noeud"] for s in S0]); G = np.cross(V0[:, 1] - V0[:, 0], V0[:, 2] - V0[:, 0]); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-20)
AP = appareils(V0[MOI[pc0]]); K = np.array([c for _, c in AP]); LL, HH = (480, 480) if PIRE == 0 else (800, 800); A, B = images(V0, K, LL, HH), images(V1, K, LL, HH); BIL = []; NO = collections.Counter(); TR = collections.Counter()
for i, (z, c) in enumerate(AP):
    ta, tb = A[i, ..., 0].astype(int), B[i, ..., 0].astype(int); da, db = np.where(ta >= 0, A[i, ..., 3], 1e6), np.where(tb >= 0, B[i, ..., 3], 1e6); y, x = np.mgrid[:HH, :LL]; u, v = ((x + .5) / LL * 2 - 1) * c[9] * LL / HH, (1 - (y + .5) / HH * 2) * c[9]; h = np.cross(c[6:9], c[3:6]); w = c[3:6] + u[..., None] * c[6:9] + v[..., None] * h; w /= np.linalg.norm(w, axis=2, keepdims=True); co = np.abs((w * G[np.maximum(ta, 0)]).sum(2)); av = (ta >= 0) & MOI[pc0[np.maximum(ta, 0)]]
    e = (db - da) * co; ciel = av & (tb < 0); creux = av & ~ciel & (e > TOL); devant = av & ~ciel & (e < -TOL); neuf = (ta < 0) & (tb >= 0); lisse = av.copy(); n0 = G[np.maximum(ta, 0)]
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): lisse &= (np.abs((np.roll(da, (dy, dx), (0, 1)) - da)) * co < max(.004, TOL)) & np.roll(av, (dy, dx), (0, 1)) & np.roll(tb >= 0, (dy, dx), (0, 1)) | (np.abs((np.roll(da, (dy, dx), (0, 1)) - da)) * co < max(.004, TOL)) & ciel & np.roll(av, (dy, dx), (0, 1))
    f = ciel | creux | devant; g = f & lisse; BIL.append((g.sum(), f.sum(), av.sum(), ciel.sum(), creux.sum(), devant.sum(), neuf.sum())); NO.update({nom0[j]: int(n) for j, n in zip(*np.unique(pc0[ta[g]], return_counts=True))}); TR.update({int(j): int(n) for j, n in zip(*np.unique(ta[g], return_counts=True))})
B_ = np.array(BIL); av = B_[:, 2].sum(); qui = "ANCIEN" if ANCIEN else "NEUF"
for z in dict.fromkeys(z for z, _ in AP): w = np.array([a == z for a, _ in AP]); s = B_[w].sum(0); print("   %-13s %3d vues, %5.1f a %5.1f m : %.4f %% de pixels faux au milieu d'une surface ; contours compris %.3f %% (ciel %.3f, creux %.3f, devant %.3f, en trop %.3f)" % ((z, w.sum()) + ((min(np.linalg.norm(c[:3] - Z[z]) for a, c in AP if a == z), max(np.linalg.norm(c[:3] - Z[z]) for a, c in AP if a == z)) if z in Z else LOIN) + (100 * s[0] / s[2], 100 * s[1] / s[2], 100 * s[3] / s[2], 100 * s[4] / s[2], 100 * s[5] / s[2], 100 * s[6] / s[2])))
print("TOTAL %s niveaux %s%s, portes %s : %.4f %% de pixels faux au milieu d'une surface, %.3f %% contours compris, sur %d pixels ; tolerance %.1f mm (%.0f s)" % (qui, quel, " a %s m" % opt["dist"] if DIST else "", ETAT, 100 * B_[:, 0].sum() / av, 100 * B_[:, 1].sum() / av, av, TOL * 1000, time.time() - t0)); print("   noeuds :", dict(NO.most_common(12)))
if PIRE == 0: print("   triangles de l'ancien modele les plus vus et absents :", [(nom0[pc0[t]], S0[pc0[t]]["mat"], n, V0[t].mean(0).round(3).tolist(), "%.1f cm2" % (np.linalg.norm(np.cross(V0[t][1] - V0[t][0], V0[t][2] - V0[t][0])) * 5e3)) for t, n in TR.most_common(12)])
o = np.argsort(-B_[:, 0] / np.maximum(B_[:, 2], 1))[:3]; R = []
for i in o:
    (a, _, xa), (b, qb, xb) = SC.rend(S0, K[i], LL, HH), SC.rend(S1, K[i], LL, HH); a, b = np.asarray(a), np.asarray(b); ta, da, db = A[i, ..., 0].astype(int), A[i, ..., 3], np.where(B[i, ..., 0] >= 0, B[i, ..., 3], 1e6); ta = np.where(MOI[pc0[np.maximum(ta, 0)]], ta, -1); g = (b.astype(float) * .5 + 118).clip(0, 255).astype(np.uint8); g[(ta >= 0) & (db > 1e5)] = (255, 0, 0); g[(ta >= 0) & (db < 1e5) & (db > da + TOL)] = (255, 140, 0); g[(ta >= 0) & (db < da - TOL)] = (0, 110, 255); R.append(np.concatenate([a, b, g], 1))
im = Image.fromarray(np.concatenate(R).astype(np.uint8)); im.thumbnail((1500, 1500)); n = os.path.join(ICI, "travail", "trous_%s_%s%s%s.png" % (quel.replace(",", ""), ETAT, "_" + opt["dist"].replace(",", "_") + "m" if DIST else "", "_ancien" if ANCIEN else "")); im.save(n); print("   pires vues %s : %s" % ([AP[i][0] for i in o], n))
if "limite" in opt: bon = 100 * B_[:, 1].sum() / av < float(opt["limite"]); print(("ok     " if bon else "ECHEC  ") + "moins de %s %% de pixels faux, contours compris" % opt["limite"]); sys.exit(0 if bon else 1)

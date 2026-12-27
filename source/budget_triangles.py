# -*- coding: utf-8 -*-
"""Combien de triangles et de sommets le simulateur affiche-t-il au plus, d'un meme point de vue ?
Regle du SDK (page LOD Selection System) : taille = sphere du modele / hauteur d'ecran ; seuil reel = max(minSize, courbe du nombre de sommets, reglage High) ; dernier niveau a 0,1 %.
python budget_triangles.py <dossier model>[;<autre dossier model>...] [champ=50] [pas=20] [json=<fichier>]   (le fichier sert au mode d'emploi)
On promene une camera autour de l'avion (pouces, repere H), hors du fuselage, et on la tourne dans toutes les directions ; seuls comptent les modeles dont la sphere entre dans l'image."""
import sys, os, re, json, itertools
import numpy as np

A = [a for a in sys.argv[1:] if "=" not in a]; O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); DOS = A[0].split(";"); CHAMP, PAS = float(O.get("champ", 50)), float(O.get("pas", 20)); IN = .0254
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
COURBE = np.array([(0, 0), (2500, 1), (5000, 2), (30000, 12), (60000, 24), (150000, 60), (250000, 100), (500000, 141.4), (1000000, 199.7), (2000000, 282.2)], float)
DEMANDE = ("TBM960_GROUPE_PARC", "TBM960_CALES")                                  # seulement quand on les appelle
CACHE = {"TBM960_MOTEUR": {"ferme": ("COMPARTIMENT_MOTEUR",), "ouvert": ("MOTEUR_PUITS",)}, "TBM960_HELICE": {"ferme": ("PROP_ROTATION",), "ouvert": ("PROP_ROTATION",)}}      # noeuds que les comportements cachent


def qmat(q): x, y, z, w = np.asarray(q, float) / np.linalg.norm(q); return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def lit(f, boite=False):
    j = json.load(open(f, encoding="utf-8")); N = j["nodes"]; T = {}; som = sum(j["accessors"][a]["count"] for a in {p["attributes"]["POSITION"] for m in j.get("meshes", []) for p in m["primitives"]}); C = []

    def va(i, M):
        n = N[i]; L = np.eye(4); L[:3, :3] = qmat(n.get("rotation", (0, 0, 0, 1))) * np.array(n.get("scale", (1, 1, 1)), float); L[:3, 3] = n.get("translation", (0, 0, 0)); M = M @ L; t = 0
        if "mesh" in n:
            for p in j["meshes"][n["mesh"]]["primitives"]:
                t += j["accessors"][p["indices"]]["count"] // 3; a = j["accessors"][p["attributes"]["POSITION"]]
                if boite: C.append(np.array(list(itertools.product(*zip(a["min"], a["max"])))) * 1.0 @ M[:3, :3].T + M[:3, 3])
        t += sum(va(c, M) for c in n.get("children", [])); T[n["name"]] = t; return t
    tot = sum(va(r, np.eye(4)) for r in j["scenes"][0]["nodes"]); return tot, som, T, (np.vstack(C) / IN if C else np.zeros((1, 3)))


MOD = {}
for d in DOS:
    for f in sorted(os.listdir(d)):
        if not re.fullmatch(r"TBM960_[A-Z_]+\.xml", f) or f[:-4] in ("TBM960_HELICE_INTERNE", "TBM960_ORIGINE"): continue
        x = open(os.path.join(d, f), encoding="utf-8").read(); L = []
        for k, l in enumerate(re.findall(r"<LOD\s+([^>]*?)/?>", x)):
            g = re.search(r'ModelFile="([^"]+)"', l).group(1); s = float(re.search(r'minSize="([^"]+)"', l, re.I).group(1)); t, v, T, P = lit(os.path.join(d, g), k == 0)
            if k == 0: c = (P.min(0) + P.max(0)) / 2; r = float(np.linalg.norm(P.max(0) - P.min(0)) / 2)
            L.append(dict(t=t, v=v, T=T, s=max(s, float(np.interp(v, COURBE[:, 0], COURBE[:, 1])))))
        L[-1]["s"] = .1; MOD[f[:-4]] = dict(L=L, c=c, r=r)
gauche = {"TBM960_CALES_AVANT": (0, -54, -46.3), "TBM960_CALES_GAUCHE": (76.26, -53.4, -161.08), "TBM960_CALES_DROITE": (-76.26, -53.4, -161.08)}
for m, p in gauche.items():
    if m in MOD: MOD[m]["c"] = np.array(p, float) + (0, 3, 0)
for m, q in MOD.items(): print("%-22s sphere %.2f m  " % (m, q["r"] * IN) + "  ".join("%d (%.3g)" % (l["t"], l["s"]) for l in q["L"]))
gx, gy, ga = np.meshgrid(np.arange(-320, 321, PAS), np.arange(-44, 240, PAS), np.arange(-500, 121, PAS), indexing="ij"); CAM = np.stack([gx, gy, ga], -1).reshape(-1, 3); dedans = (abs(CAM[:, 0]) < 36) & (CAM[:, 1] > -34) & (CAM[:, 1] < 40) & (CAM[:, 2] < 5) & (CAM[:, 2] > -400); CAM = CAM[~dedans]
az, el = np.meshgrid(np.radians(np.arange(0, 360, 20)), np.radians((-60, -35, -15, 0, 15, 35)), indexing="ij"); DIR = np.stack([np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)], -1).reshape(-1, 3); dem = np.radians(CHAMP) / 2; coin = np.arctan(np.tan(dem) * np.hypot(1, 16 / 9))


def pire(noms, etat):
    n = len(CAM); D = np.zeros((n, len(DIR))); S = D.copy(); detail = {}
    for m in noms:
        q = MOD[m]; v = q["c"] - CAM; d = np.linalg.norm(v, axis=1); taille = np.where(d > q["r"], 100 * q["r"] / np.maximum(d, 1e-6) / np.tan(dem), 1e4); niv = np.full(n, len(q["L"]) - 1)
        for k in reversed(range(len(q["L"]))): niv[taille >= q["L"][k]["s"]] = k
        t = np.array([l["t"] - sum(l["T"].get(h, 0) for h in CACHE.get(m, {}).get(etat, ())) for l in q["L"]], float); part = t / np.maximum(1, [l["t"] for l in q["L"]]); so = np.array([l["v"] for l in q["L"]]) * part
        ang = np.arccos(np.clip(v @ DIR.T / np.maximum(d, 1e-6)[:, None], -1, 1)); vu = (ang < coin + np.arcsin(np.clip(q["r"] / np.maximum(d, q["r"]), 0, 1))[:, None]) | (d < q["r"])[:, None]; D += vu * t[niv][:, None]; S += vu * so[niv][:, None]; detail[m] = (t, niv, vu)
    i, k = np.unravel_index(D.argmax(), D.shape); print("  au plus %d triangles et %d sommets, camera (%.0f, %.0f, %.0f) : %s" % (D[i, k], S[i, k], *CAM[i], ", ".join("%s %d" % (m[7:], detail[m][1][i]) for m in noms if detail[m][2][i, k]))); L = np.sort(D.max(1)); global BILAN; BILAN = dict(plus=int(D[i, k]), sommets=int(S[i, k]), camera=[float(q) for q in CAM[i]], moitie=int(L[len(L) // 2]), p95=int(L[int(.95 * len(L))]), places=len(L)); print("  selon la place de la camera : moitie des places sous %d, 95 %% sous %d" % (L[len(L) // 2], L[int(.95 * len(L))])); return D.max(1)


fixes = [m for m in MOD if not m.startswith(DEMANDE)]; tout = list(MOD); RES = {}; BILAN = None
for etat in ("ferme", "ouvert"):
    print("capot", etat, ": tout au plus fin = %d triangles" % sum(MOD[m]["L"][0]["t"] - sum(MOD[m]["L"][0]["T"].get(h, 0) for h in CACHE.get(m, {}).get(etat, ())) for m in fixes)); pire(fixes, etat); RES[etat] = BILAN
if len(tout) > len(fixes): print("avec le groupe de parc et les cales, capot ouvert"); pire(tout, "ouvert"); RES["parc"] = BILAN
for d in (400, 800, 1600, 3200, 6400, 20000):                                     # de loin : totaux par niveau, camera de cote
    CAM = np.array([[d, 40.0, -190.0]]); t = s = 0
    for m in fixes:
        q = MOD[m]; e = np.linalg.norm(q["c"] - CAM[0]); ta = 100 * q["r"] / e / np.tan(dem) if e > q["r"] else 1e4; k = next((k for k, l in enumerate(q["L"]) if ta >= l["s"]), None)
        if k is not None: t += q["L"][k]["t"] - sum(q["L"][k]["T"].get(h, 0) for h in CACHE.get(m, {}).get("ferme", ())); s += q["L"][k]["v"]
    print("a %4.0f m : %7d triangles, %7d sommets" % (d * IN, t, s)); RES.setdefault("loin", {})[str(round(d * IN))] = [int(t), int(s)]
if O.get("json"): json.dump(RES, open(O["json"], "w", encoding="utf-8"), indent=1)

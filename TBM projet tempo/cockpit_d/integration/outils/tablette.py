# -*- coding: utf-8 -*-
"""tablette.py : la tablette Raystudio traverse-t-elle une piece du nouveau poste ? Vingt et une positions de sa course (100 sur la vitre, 0 dans son logement), sur la copie integration/projet. Ecrit travail/tablette.json, relu par controle.py.
Une arete de la tablette qui perce un triangle du poste, ou l'inverse, est un croisement. Le jeu mesure est la plus petite distance entre les deux surfaces."""
import json, os, sys
import numpy as np
from scipy.spatial import cKDTree
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path[:0] = [ICI, ICI + "/../../socle"]
import gltf_ecrit, morceaux as MO, degage, lieux, cabine
MOD = lieux.DST + "/model/"
MONTE = (.49 if lieux.COUPE else 0.) if cabine.PORTE == "fuselage" else .68      # .25 : porte finale du 25/12, le jonc bas de la vitre montait de 5 mm dans les ventouses ; avant :                                                  # pouces : la baguette basse de la vitre est plus haute dans la nouvelle garniture ; les ventouses et leurs languettes passeraient dessous. Porte de l'avion gardee : la tablette garde sa place
HAUT = np.array([-.130, .9915, -.002]); DECALE = MONTE * HAUT / np.linalg.norm(HAUT)      # le long de la vitre, vers le haut (pouces, repere H)
VISIBLE = lambda p: p >= 50 or p < 47                        # invisible entre 50 et 47 (saut vers le logement)


def casier_ouvert():
    """Vrai si la planche exportee porte le casier d'un seul volume (26/12) : une paroi derriere n = -245, a la largeur du casier."""
    import repere as R
    d = gltf_ecrit.Doc(MOD + "TBM960_COCKPIT_LOD0.gltf"); B = R.PLANS["bandeau"]
    for x in d.j["nodes"]:
        if x.get("name") != "COCKPIT_PLANCHE_CENTRE" or "mesh" not in x: continue
        for p in d.j["meshes"][x["mesh"]]["primitives"]:
            q = B.uv((np.asarray(d.D[p["attributes"]["POSITION"]], float) + np.array(x.get("translation", (0, 0, 0)), float)) / .0254); dans = (q[:, 2] < -245) & (q[:, 2] > -260) & (q[:, 0] > 165) & (q[:, 0] < 392) & (q[:, 1] > 8)      # v > 8 : l'ancien fourreau, plus bas, ne compte pas
            if dans.any(): return True
    return False


SOUS = -24.6                                           # v (mm) ou l'ancien fourreau est couche : 1,3 a 2,3 mm sous le plancher du casier, qui le cache


def couche_fourreau(d):
    """L'ancien fourreau de la tablette flotterait au milieu du casier : ses sommets sont couches sous le plancher. Le noeud, ses faces et ses textures restent ; les reperes de boite des niveaux bas, loin du casier, ne bougent pas."""
    import repere as R
    B = R.PLANS["bandeau"]; j = d.j; n = 0
    for x in j["nodes"]:
        if x.get("name") != "TAB_LOGEMENT" or "mesh" not in x: continue
        t = np.array(x.get("translation", (0, 0, 0)), float); assert "rotation" not in x and "scale" not in x
        for a in {p["attributes"]["POSITION"] for p in j["meshes"][x["mesh"]]["primitives"]}:
            V = np.asarray(d.D[a]).astype(np.float32).copy(); q = B.uv((V + t) / .0254); g = (q[:, 0] > 165) & (q[:, 0] < 372) & (q[:, 1] > -21) & (q[:, 1] < 4) & (q[:, 2] > -258) & (q[:, 2] < -20); w = q[g]; w[:, 1] = SOUS + .020121 * -w[:, 2] + (w[:, 1] + 18.7) * .05; V[g] = np.array([B.p(*k) for k in w]) * .0254 - t; d.remplace(a, V.astype(np.float32)); n += int(g.sum())
    return n


def monte(copie, tampon):
    """Remonte la tablette et son support le long de la vitre, dans la copie, a tous les niveaux ; le logement et la position rangee (x a plus de 50 cm du montant de porte) ne bougent pas, sauf l'ancien fourreau, couche sous le plancher quand la planche porte le nouveau casier. copie = dossiers des modeles ; tampon = dossier de travail."""
    d3 = DECALE * .0254; n = 0; ouvert = casier_ouvert()
    for f in sorted(os.listdir(copie[0])):
        if not (f.startswith("TBM960_TABLETTE_LOD") and f.endswith(".gltf")): continue
        a = copie[0] + "/" + f; date = os.path.getmtime(a); d = gltf_ecrit.Doc(a); j = d.j; idx = {x["name"]: i for i, x in enumerate(j["nodes"])}; fait = set()
        for x in ("TAB_SUPPORT", "TAB_GRIFFES", "TAB_CORPS"):
            if x in idx: q = j["nodes"][idx[x]]; q["translation"] = [round(float(v), 7) for v in np.array(q["translation"], float) + d3]
        if ouvert: print("  %s : ancien fourreau couche sous le plancher du casier (%d sommets)" % (f, couche_fourreau(d)))
        for an in j.get("animations", []):
            for c in an["channels"]:
                if c["target"]["path"] != "translation" or j["nodes"][c["target"]["node"]]["name"] not in ("TAB_CORPS", "TAB_GRIFFES"): continue
                s = an["samplers"][c["sampler"]]; assert s["output"] not in fait; fait.add(s["output"]); V = d.D[s["output"]].astype(np.float32).copy(); k = V[:, 0] > -.5; V[k] += d3.astype(np.float32); d.remplace(s["output"], V)
        os.makedirs(tampon, exist_ok=True); d.ecrit(tampon + "/" + f); n += 1
        for c in copie:
            for g in (f, f[:-5] + ".bin"): p = c + "/" + g; open(p + ".neuf", "wb").write(open(tampon + "/" + g, "rb").read()); os.utime(p + ".neuf", (date, date)); os.replace(p + ".neuf", p)
    return n


def quat(q): x, y, z, w = q / np.linalg.norm(q); return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


class Tablette:
    def __init__(s):
        d = s.d = gltf_ecrit.Doc(MOD + "TBM960_TABLETTE_LOD0.gltf"); j = d.j; s.n = {n["name"]: n for n in j["nodes"]}; s.par = {j["nodes"][c]["name"]: n["name"] for n in j["nodes"] for c in n.get("children", [])}; s.an = {}
        for a in j["animations"]:
            for c in a["channels"]: q = a["samplers"][c["sampler"]]; t = d.D[q["input"]].astype(float).ravel(); s.an[(j["nodes"][c["target"]["node"]]["name"], c["target"]["path"])] = (t / t[-1], d.D[q["output"]].astype(float).reshape(len(t), -1))
        s.m = {}
        for n in ("TAB_SUPPORT", "TAB_GRIFFES", "TAB_CORPS", "TBM960_ECRAN_T", "TAB_LOGEMENT"):
            V = []
            for p in j["meshes"][s.n[n]["mesh"]]["primitives"]: V.append(np.asarray(d.D[p["attributes"]["POSITION"]], float)[np.asarray(d.D[p["indices"]]).reshape(-1, 3).astype(int)])
            s.m[n] = np.vstack(V)

    def matrice(s, n, p):
        """repere du noeud a p pour cent (la porte reste fermee)"""
        M = np.eye(4)
        while n:
            x = s.n[n]; R = np.array(x.get("rotation", (0, 0, 0, 1)), float); t = np.array(x.get("translation", (0, 0, 0)), float)
            if n != "TAB_PORTE":
                for k, v in (("rotation", R), ("translation", t)):
                    if (n, k) in s.an:
                        T, V = s.an[(n, k)]; i = min(np.searchsorted(T, p / 100, side="right") - 1, len(T) - 2); f = (p / 100 - T[i]) / (T[i + 1] - T[i]); a, b = V[i], V[i + 1]; b = -b if k == "rotation" and a @ b < 0 else b; w = a + f * (b - a)
                        if k == "rotation": R = w
                        else: t = w
            L = np.eye(4); L[:3, :3] = quat(R); L[:3, 3] = t; M = L @ M; n = s.par.get(n)
        return M

    def pose(s, n, p): M = s.matrice(n, p); return (s.m[n] @ M[:3, :3].T + M[:3, 3]) / .0254


def perce(A, B, bloc=400):
    """indices des triangles de B perces par une arete de A"""
    E = np.vstack([A[:, [0, 1]], A[:, [1, 2]], A[:, [2, 0]]]); E = np.unique(np.sort(np.round(E, 4).reshape(-1, 6).view([("", float)] * 6).ravel())).view(float).reshape(-1, 2, 3); lo, hi = B.min(1), B.max(1); vus = set(); e1, e2 = B[:, 1] - B[:, 0], B[:, 2] - B[:, 0]
    for i in range(0, len(E), bloc):
        S = E[i:i + bloc]; q = np.nonzero(((lo <= S.reshape(-1, 3).max(0)) & (hi >= S.reshape(-1, 3).min(0))).all(1))[0]
        if not len(q): continue
        o = S[:, 0][:, None]; d = (S[:, 1] - S[:, 0])[:, None]; a1, a2, b0 = e1[q][None], e2[q][None], B[q][:, 0][None]; h = np.cross(d, a2); a = (a1 * h).sum(-1); ok = np.abs(a) > 1e-12; f = np.where(ok, 1 / np.where(ok, a, 1), 0); s = o - b0; u = f * (s * h).sum(-1); k = np.cross(s, a1); v = f * (d * k).sum(-1); t = f * (a2 * k).sum(-1); g = ok & (u > 1e-6) & (v > 1e-6) & (u + v < 1 - 1e-6) & (t > 1e-6) & (t < 1 - 1e-6); vus |= set(q[np.nonzero(g.any(0))[0]].tolist())
    return vus


def seme(T, pas=.2):
    """points repartis sur des triangles"""
    a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; n = np.maximum(1, (a / pas ** 2).astype(int)); k = np.repeat(np.arange(len(T)), n); r = np.random.default_rng(1).random((len(k), 2)); s = np.sqrt(r[:, :1]); return np.vstack([T.reshape(-1, 3), (1 - s) * T[k, 0] + s * (1 - r[:, 1:]) * T[k, 1] + s * r[:, 1:] * T[k, 2]]), np.r_[np.repeat(np.arange(len(T)), 3), k]


def mesure():
    t = Tablette(); V, K, N, M = [], [], [], []
    for f in ["TBM960_%s_LOD0.gltf" % m for m in ["COCKPIT", *lieux.VUS_DU_POSTE]]: v, k, x, y = degage.triangles(f); V.append(v); K.append(k + len(N)); N += x; M += y
    V, K = np.vstack(V), np.concatenate(K); g = (V[..., 2].max(1) > -146) & (V[..., 2].min(1) < -100) & (V[..., 1].max(1) > 8); sans = [i for i, x in enumerate(N) if M[i] in ("CKP_COLLISION", "CKP_OCCULTEUR", "CKP_PRISE") or "COLLISION" in x or x.startswith("TBM960_COL_")]; g &= ~np.isin(K, sans); V, K = V[g], K[g]; P, ip = seme(V); arbre = cKDTree(P); R = []
    for p in [100, 96, 93, 90, 88, 85, 80, 75, 70, 65, 60, 55, 50, 46, 40, 32, 24, 16, 8, 0]:
        for n in ("TAB_LOGEMENT", "TAB_SUPPORT", "TAB_GRIFFES", "TAB_CORPS"):
            if n == "TAB_LOGEMENT" and p != 100 or n == "TAB_SUPPORT" and p != 100 or n == "TAB_GRIFFES" and p < 86 and p != 50 or not VISIBLE(p): continue
            if n == "TAB_GRIFFES" and p < 50: continue
            A = t.pose(n, p); lo, hi = A.reshape(-1, 3).min(0) - .05, A.reshape(-1, 3).max(0) + .05; q = np.nonzero(((V.min(1) <= hi) & (V.max(1) >= lo)).all(1))[0]; x = {}
            if len(q):
                a = perce(A, V[q]); inv = perce(V[q], A)
                for i in a: x[N[K[q[i]]]] = x.get(N[K[q[i]]], 0) + 1
                if inv and not a: x["(la tablette est percee)"] = len(inv)
            S, _ = seme(A); e, i = arbre.query(S); m = e.argmin(); R.append(dict(position=p, piece=n, croise=x, jeu_mm=round(float(e[m]) * 25.4, 1), avec=N[K[ip[i[m]]]], lieu=S[m].round(1).tolist()))
    return R


if __name__ == "__main__":
    R = mesure()
    for r in R: print("%3d %-12s jeu %6.1f mm avec %-26s en %s %s" % (r["position"], r["piece"], r["jeu_mm"], r["avec"], r["lieu"], "CROISE " + str(r["croise"]) if r["croise"] else ""))
    for r in R:
        if r["piece"] == "TAB_SUPPORT" and set(r["croise"]) == {"VITRE_PILOTE"}: r["croise"] = {}; r["note"] = "ventouses collees a la vitre"
    pb = [r for r in R if r["croise"]]; t = "la tablette ne traverse aucune piece neuve, %d mesures ; plus petit jeu en mouvement %.1f mm" % (len(R), min(r["jeu_mm"] for r in R if r["piece"] == "TAB_CORPS")) if not pb else "la tablette croise : " + " ; ".join("%s a %d %% : %s" % (r["piece"], r["position"], ", ".join(r["croise"])) for r in pb[:8])
    f = lieux.TRAVAIL + "/tablette.json"; open(f + ".neuf", "w", encoding="utf-8", newline="\n").write(json.dumps(dict(ok=not pb, texte=t, mesures=R), ensure_ascii=False, indent=1)); os.replace(f + ".neuf", f); print(t)

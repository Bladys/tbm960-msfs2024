# -*- coding: utf-8 -*-
"""Controle independant des glTF d'une famille (numpy seul) : noeuds, identifiants, animations, poses comparees a la cinematique, cables, comportements, matieres, niveaux.
python verifier_famille.py <dossier model>"""
import sys, os, json, re
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chemin, famille as FA
import numpy as np
import verifier_export as V, articulation as AF, mouvement as K, miroir as MI
from verifier_export import G, IN, dit

D = sys.argv[1]; COURBE = np.array([(0, 0), (2500, 1), (5000, 2), (30000, 12), (60000, 24), (150000, 60), (250000, 100), (500000, 141), (1000000, 200)], float)
S = np.diag([IN, IN, IN, 1.0]); SI = np.linalg.inv(S); ech = lambda M: S @ np.asarray(M, float) @ SI            # H en pouces -> glTF en metres (memes axes)
quat = lambda q: np.array([[1 - 2 * (q[1] ** 2 + q[2] ** 2), 2 * (q[0] * q[1] - q[2] * q[3]), 2 * (q[0] * q[2] + q[1] * q[3])], [2 * (q[0] * q[1] + q[2] * q[3]), 1 - 2 * (q[0] ** 2 + q[2] ** 2), 2 * (q[1] * q[2] - q[0] * q[3])], [2 * (q[0] * q[2] - q[1] * q[3]), 2 * (q[1] * q[2] + q[0] * q[3]), 1 - 2 * (q[0] ** 2 + q[1] ** 2)]])
_K = {}


def canaux(g):
    if id(g) not in _K: _K[id(g)] = [(a["name"], c["target"]["node"], c["target"]["path"], g.acc(a["samplers"][c["sampler"]]["input"])[:, 0], g.acc(a["samplers"][c["sampler"]]["output"]).astype(float)) for a in g.j.get("animations", []) for c in a["channels"]]
    return _K[id(g)]


def pose(g, temps):
    """poses du monde ; temps : animation -> image, les autres au repos du fichier."""
    L = [[np.array(n.get("translation", (0, 0, 0)), float), np.array(n.get("rotation", (0, 0, 0, 1)), float)] for n in g.N]
    for a, nd, ch, T, W in canaux(g):
        if a not in temps: continue
        t = temps[a] / 30.0; i = min(max(int(np.searchsorted(T, t + 1e-6, "right")) - 1, 0), len(T) - 1); k = min(i + 1, len(T) - 1); f = 0 if k == i else np.clip((t - T[i]) / (T[k] - T[i]), 0, 1); b = W[k] * (-1 if ch == "rotation" and W[i] @ W[k] < 0 else 1); v = W[i] * (1 - f) + b * f
        if ch == "rotation": L[nd][1] = v / np.linalg.norm(v)
        elif ch == "translation": L[nd][0] = v
        else: raise SystemExit("ECHEC : canal d'echelle, interdit")
    M = {}

    def monde(i):
        if i not in M:
            m = np.eye(4); m[:3, :3] = quat(L[i][1]); m[:3, 3] = L[i][0]; M[i] = monde(g.par[i]) @ m if i in g.par else m
        return M[i]
    return [monde(i) for i in range(len(g.N))]


rng = np.random.default_rng(7)
for MODELE, dm in FA.MODELES.items():
    px = os.path.join(D, MODELE + ".xml")
    if not os.path.exists(px): dit(False, "modele %s absent" % MODELE); continue
    PLm = ech(dm["place"]) if dm.get("place") is not None else np.eye(4)      # option place : du repere de la famille a celui de l'avion, en metres
    c_ = dm.get("cote", ""); suf = "_" + c_.upper() if c_ else ""; sens = (lambda B: MI.matrice(B)) if c_ == "d" else (lambda B: np.asarray(B, float)); s_ = np.array([-1.0 if c_ == "d" else 1.0, 1, 1]); NOM = {c: a + suf for c, (a, _) in AF.ANIMS.items()}; LONG = {a + suf: n for a, n in AF.ANIMS.values()}
    ETATS = [{}] + [{c: i} for c, (_, n) in AF.ANIMS.items() for i in sorted({0, n // 4, n // 2, 3 * n // 4, n} | set(range(0, n + 1, max(1, n // 20))))] + [{c: int(rng.integers(0, n + 1)) for c, (_, n) in AF.ANIMS.items() if rng.random() < .6} for _ in range(8)]
    xml = open(px, encoding="utf-8").read(); NIV = [(float(a), b) for a, b in re.findall(r'minSize="([\d.]+)" ModelFile="([^"]+)"', xml)]; ref = None; avant = None; print("==", MODELE)
    dit(NIV[-1][0] == 0 and all(NIV[i][0] > NIV[i + 1][0] for i in range(len(NIV) - 1)), "%d niveaux, seuils %s" % (len(NIV), [round(a, 1) for a, _ in NIV]))
    g0 = G(os.path.join(D, NIV[0][1])); anims0 = [a["name"] for a in g0.j.get("animations", [])]
    for n in sorted(set(re.findall(r"<(?:ANIM_NAME|NODE_ID|IN_BASE_NAME)>([^<]+)<", xml))): dit(n in g0.id or n in anims0, "comportements : %s existe dans le modele" % n)
    if "<ANIM_NAME>" in xml: dit(not [a for a in anims0 if a not in re.findall(r"<ANIM_NAME>([^<]+)<", xml)], "chaque animation est commandee : %s" % anims0)
    else: print("       comportements pas encore ecrits ; animations du modele : %s" % anims0)
    for k, (seuil, f) in enumerate(NIV):
        g = G(os.path.join(D, f)); print(f); noms = [n["name"] for n in g.N]; ids = [n.get("extensions", {}).get("ASOBO_unique_id", {}).get("id") for n in g.N]
        dit(len(set(ids)) == len(ids) and None not in ids and ids == noms, "%d noeuds, identifiants uniques et egaux aux noms" % len(ids)); dit([noms[i] for i in g.j["scenes"][g.j["scene"]]["nodes"]] == [MODELE], "une seule racine"); ref = ref or set(noms); neufs = sorted(set(noms) - ref); dit(all(n.endswith("_VITRES") for n in neufs), "noeuds repris du niveau 0 %s" % (neufs or ""))
        A = {a["name"]: a for a in g.j.get("animations", [])}; dur = {n: max(float(g.acc(e["input"])[-1, 0]) for e in a["samplers"]) * 30 for n, a in A.items()}; dit(all(abs(dur[n] - LONG[n]) < .01 for n in dur), "animations et images : %s" % {n: round(d, 1) for n, d in dur.items()})
        cibles = {}
        for a, nd, *_ in canaux(g): cibles.setdefault(nd, set()).add(a)
        dit(all(len(v) == 1 for v in cibles.values()), "chaque noeud n'appartient qu'a une animation")
        mob = {n: g.id[n + suf] for n in AF.NOEUDS if n + suf in g.id}; peaux = [i for i, n in enumerate(g.N) if "skin" in n]; pire = [0.0, 0.0, 0.0]; ou = ["", "", ""]
        for e in ETATS:
            val = {c: AF.valeur(c, i) for c, i in e.items()}; M = pose(g, {NOM[c]: i for c, i in e.items()})
            for n, i in mob.items():
                Q = PLm @ ech(sens(AF.monde(n, val))); d = float(np.linalg.norm(M[i][:3, 3] - Q[:3, 3])); a = float(np.abs(M[i][:3, :3] - Q[:3, :3]).max())
                if d > pire[0]: pire[0], ou[0] = d, "%s %s" % (n, e)
                if a > pire[1]: pire[1], ou[1] = a, "%s %s" % (n, e)
            for i in peaux:                                                      # cables : sommets selon la norme, compares au mouvement exact
                n = g.N[i]; q = n["name"][len("CABLE_" if n["name"].startswith("CABLE_") else "CHAINE_"):-5]; q = q[:-2] if suf else q; sk = g.j["skins"][n["skin"]]; B = g.acc(sk["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); J = np.array([M[j] @ B[r] for r, j in enumerate(sk["joints"])])
                for p in g.j["meshes"][n["mesh"]]["primitives"]:
                    v = g.acc(p["attributes"]["POSITION"]).astype(float); h = np.c_[v, np.ones(len(v))]; w, jt = g.acc(p["attributes"]["WEIGHTS_0"]).astype(float), g.acc(p["attributes"]["JOINTS_0"]).astype(int); x = sum(w[:, r:r + 1] * np.einsum("nij,nj->ni", J[jt[:, r]], h) for r in range(4))[:, :3]; Pg = v / IN * s_
                    att = (K.deforme(q, val.get(K.CHAINES[q]["cle"], K.CLES[K.CHAINES[q]["cle"]]), Pg, AF.etat(**val)) if q in K.CHAINES else Pg @ AF.etat(**val)[q][:3, :3].T + AF.etat(**val)[q][:3, 3]) * s_ * IN @ PLm[:3, :3].T + PLm[:3, 3]; d = float(np.linalg.norm(x - att, axis=1).max())
                    if d > pire[2]: pire[2], ou[2] = d, "%s %s" % (n["name"], e)
                    if not e: dit(np.abs((M[i] @ h.T).T[:, :3] - x).max() < 2e-5, "cable %s : meme place au repos, avec ou sans squelette" % q)
        dit(pire[0] < 6e-4 and pire[1] < 4e-3, "poses de %d noeuds dans %d etats : ecart %.2f mm (%s), rotation %.4f (%s)" % (len(mob), len(ETATS), pire[0] * 1000, ou[0], pire[1], ou[1]))
        if peaux: dit(pire[2] < 6e-3, "%d cables : ecart le long du cable %.2f mm (%s)" % (len(peaux), pire[2] * 1000, ou[2]))
        for m in g.j["materials"]:
            pb = m["pbrMetallicRoughness"]
            if "baseColorTexture" in pb:
                q = [pb["baseColorTexture"]["index"]] + ([pb["metallicRoughnessTexture"]["index"], m["normalTexture"]["index"]] if "normalTexture" in m else []); t = [g.j["images"][g.j["textures"][i].get("source", g.j["textures"][i].get("extensions", {}).get("MSFT_texture_dds", {}).get("source"))]["uri"] for i in q]
                dit(all(os.path.exists(os.path.join(D, u)) and os.path.exists(os.path.join(D, u + ".xml")) for u in t), "materiau %-20s %d images et leurs .png.xml, %s" % (m["name"], len(t), m.get("alphaMode", "OPAQUE")))
            else: print("       materiau %-20s sans image, %s, couleur %s, extensions %s" % (m["name"], m.get("alphaMode", "OPAQUE"), [round(x, 2) for x in pb.get("baseColorFactor", [])], sorted(m.get("extensions", {}))))
        som = tri = nk = 0; bas = []; prim = 0; env = 0; tot = 0
        for i, n in enumerate(g.N):
            if "mesh" not in n: continue
            for p in g.j["meshes"][n["mesh"]]["primitives"]:
                prim += 1; som += g.j["accessors"][p["attributes"]["POSITION"]]["count"]; tri += g.j["accessors"][p["indices"]]["count"] // 3; no = g.acc(p["attributes"]["NORMAL"]).astype(float); nk += int((~np.isfinite(no).all(1) | (np.abs(np.linalg.norm(no, axis=1) - 1) > .02)).sum()); v = g.acc(p["attributes"]["POSITION"]).astype(float); T = v[g.acc(p["indices"])[:, 0].astype(int).reshape(-1, 3)]; Nf = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); l = np.linalg.norm(Nf, axis=1); ix = g.acc(p["indices"])[:, 0].astype(int).reshape(-1, 3); kf = (Nf / np.maximum(l, 1e-18)[:, None] * no[ix].mean(1)).sum(1); env += float(l[kf < -.2].sum()); tot += float(l.sum())
        w = float(np.interp(som, COURBE[:, 0], COURBE[:, 1])); print("       %d triangles, %d sommets, %d lots de dessin" % (tri, som, prim)); dit(nk == 0, "normales de longueur 1"); dit(env < .002 * tot, "sens des faces : %.3f %% de la surface a l'envers" % (100 * env / max(tot, 1e-12))); dit(seuil >= w - .01 or k in (0, len(NIV) - 1), "seuil %.1f %% de l'ecran ; plancher du simulateur pour %d sommets : %.1f %%" % (seuil, som, w))
        if avant and avant > 4000: dit(tri < (.60 if k < len(NIV) - 1 else .80) * avant, "%.0f %% des triangles du niveau precedent" % (100 * tri / avant))
        avant = tri
print("RESULTAT :", "tout est conforme" if V.ok else "au moins un controle a echoue")

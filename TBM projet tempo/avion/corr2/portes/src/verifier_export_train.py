# -*- coding: utf-8 -*-
"""Controle independant des glTF du train avant (numpy seul) : noeuds, identifiants, animations, poses comparees a la cinematique, mouvements combines, matieres, niveaux.
python verifier_export_train.py <dossier model>"""
import sys, os, json, re, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import verifier_export as V, cotes_train as K, mouvement_train as MV
from verifier_export import G, IN, dit

D = sys.argv[1]; COURBE = np.array([(0, 0), (2500, 1), (5000, 2), (30000, 12), (60000, 24), (150000, 60), (250000, 100), (500000, 141)], float)
# repere du nez (x gauche, y haut, a avant, pouces) = repere glTF (x, y, z) a l'echelle pres
S = np.diag([IN, IN, IN, 1.0]); SI = np.linalg.inv(S); ech = lambda M: S @ np.asarray(M, float) @ SI
quat = lambda q: np.array([[1 - 2 * (q[1] ** 2 + q[2] ** 2), 2 * (q[0] * q[1] - q[2] * q[3]), 2 * (q[0] * q[2] + q[1] * q[3])], [2 * (q[0] * q[1] + q[2] * q[3]), 1 - 2 * (q[0] ** 2 + q[2] ** 2), 2 * (q[1] * q[2] - q[0] * q[3])], [2 * (q[0] * q[2] - q[1] * q[3]), 2 * (q[1] * q[2] + q[0] * q[3]), 1 - 2 * (q[0] ** 2 + q[1] ** 2)]])


def pose(g, temps):
    """Poses du monde ; temps : animation -> image, les autres au repos."""
    L = [[np.array(n.get("translation", (0, 0, 0)), float), np.array(n.get("rotation", (0, 0, 0, 1)), float)] for n in g.N]
    for a in g.j.get("animations", []):
        if a["name"] not in temps:
            continue
        for c in a["channels"]:
            e = a["samplers"][c["sampler"]]; T, W = g.acc(e["input"])[:, 0], g.acc(e["output"]).astype(float); t = temps[a["name"]] / 30.0; i = min(max(int(np.searchsorted(T, t + 1e-6, "right")) - 1, 0), len(T) - 1); k = min(i + 1, len(T) - 1); f = 0 if k == i else np.clip((t - T[i]) / (T[k] - T[i]), 0, 1); b = W[k] * (-1 if c["target"]["path"] == "rotation" and W[i] @ W[k] < 0 else 1); v = W[i] * (1 - f) + b * f
            if c["target"]["path"] == "rotation": L[c["target"]["node"]][1] = v / np.linalg.norm(v)
            elif c["target"]["path"] == "translation": L[c["target"]["node"]][0] = v
    M = {}

    def monde(i):
        if i not in M:
            m = np.eye(4); m[:3, :3] = quat(L[i][1]); m[:3, 3] = L[i][0]; M[i] = monde(g.par[i]) @ m if i in g.par else m
        return M[i]
    return [monde(i) for i in range(len(g.N))]


xml = open(os.path.join(D, "TBM960_TRAIN.xml"), encoding="utf-8").read(); NIV = [(float(a), b) for a, b in re.findall(r'minSize="([\d.]+)" ModelFile="([^"]+)"', xml)]; ref = None; avant = None
dit(len(NIV) <= 7 and NIV[-1][0] == 0 and all(NIV[i][0] > NIV[i + 1][0] for i in range(len(NIV) - 1)), "%d niveaux, seuils %s" % (len(NIV), [round(a, 1) for a, _ in NIV]))
for n in set(re.findall(r"<(?:ANIM_NAME|NODE_ID|NODE_ID_STILL|NODE_ID_BLURRED)>([^<]+)<", xml)):
    g0 = G(os.path.join(D, NIV[0][1])); dit(n in g0.id or n in [a["name"] for a in g0.j["animations"]], "comportements : %s existe dans le modele" % n)
for k, (seuil, f) in enumerate(NIV):
    g = G(os.path.join(D, f)); print(f); noms = [n["name"] for n in g.N]; ids = [n.get("extensions", {}).get("ASOBO_unique_id", {}).get("id") for n in g.N]
    dit(len(set(ids)) == len(ids) and None not in ids and ids == noms, "%d noeuds, identifiants uniques et egaux aux noms" % len(ids)); dit([noms[i] for i in g.j["scenes"][g.j["scene"]]["nodes"]] == ["TBM960_TRAIN"], "une seule racine"); ref = ref or set(noms); dit(set(noms) <= ref, "noeuds repris du niveau 0")
    A = {a["name"]: a for a in g.j.get("animations", [])}; dur = {n: max(float(g.acc(e["input"])[-1, 0]) for e in a["samplers"]) * 30 for n, a in A.items()}; dit(set(A) <= {"TRAIN_AVANT", "TRAIN_AVANT_DIRECTION", "TRAIN_AVANT_ROUE"} and "TRAIN_AVANT" in A, "animations et images : %s" % {n: round(d, 2) for n, d in dur.items()})
    dit(abs(dur["TRAIN_AVANT"] - 400) < .01 and abs(dur.get("TRAIN_AVANT_DIRECTION", 360) - 360) < .01 and abs(dur.get("TRAIN_AVANT_ROUE", 8) - 8) < .01, "durees 400, 360 et 8 images")
    cibles = {}
    for n, a in A.items():
        for c in a["channels"]: cibles.setdefault(c["target"]["node"], set()).add(n)
    dit(all(len(v) == 1 for v in cibles.values()), "chaque noeud n'appartient qu'a une animation")
    # poses : repos, puis chaque animation seule, puis des combinaisons
    mob = {n: g.id["TRAIN_" + n] for n in MV.NOEUDS if "TRAIN_" + n in g.id}; M0 = pose(g, {}); pire = [0.0, 0.0]; ou = ["", ""]
    ESSAIS = [({}, K.etat(1.0, 0.0, 0, 0))] + [({"TRAIN_AVANT": i}, MV.etat_image("G", i)) for i in (0, 25, 63, 101, 150, 187, 200, 262, 337, 400)] + ([({"TRAIN_AVANT_DIRECTION": i}, MV.etat_image("D", i)) for i in (0, 9, 28, 332, 351, 360)] if "TRAIN_AVANT_DIRECTION" in A else []) + ([({"TRAIN_AVANT_ROUE": i}, MV.etat_image("R", i)) for i in (0, 1, 2, 5, 8)] if "TRAIN_AVANT_ROUE" in A else [])
    combine = "TRAIN_AVANT_DIRECTION" in A and "TRAIN_AVANT_ROUE" in A and k < 3
    if combine:
        for i, b, r in ((200, 20, 3), (260, 340, 6), (400, 28, 1), (337, 345, 2)):
            c = None if i == 200 else -K.DETENTE + (K.DETENTE + K.ECRASEMENT) * (i - 200) / 200; ESSAIS.append(({"TRAIN_AVANT": i, "TRAIN_AVANT_DIRECTION": b, "TRAIN_AVANT_ROUE": r}, K.etat(1.0, c, -(b if b < 180 else b - 360), 45 * r)))
    for t, E in ESSAIS:
        M = pose(g, t)
        for n, i in mob.items():
            Q = ech(E[n]) @ M0[i]; e = float(np.linalg.norm(M[i][:3, 3] - Q[:3, 3])); a = float(np.abs(M[i][:3, :3] - Q[:3, :3]).max())
            if e > pire[0]: pire[0], ou[0] = e, "%s %s" % (n, t)
            if a > pire[1]: pire[1], ou[1] = a, "%s %s" % (n, t)
    dit(pire[0] < 6e-4 and pire[1] < 4e-3, "poses de %d noeuds dans %d etats%s : ecart %.2f mm (%s), rotation %.4f (%s)" % (len(mob), len(ESSAIS), " dont 4 combines" if combine else "", pire[0] * 1000, ou[0], pire[1], ou[1]))
    # orientation de la roue : vue de la gauche de l'avion, sens inverse des aiguilles d'une montre
    if "TRAIN_ROUE" in g.id and "TRAIN_AVANT_ROUE" in A:
        R = pose(g, {"TRAIN_AVANT_ROUE": 1})[g.id["TRAIN_ROUE"]][:3, :3] @ M0[g.id["TRAIN_ROUE"]][:3, :3].T; v = R @ np.array([0, 1.0, 0]); dit(v[2] > .5, "roue : le haut du pneu part vers l'avant (z %.2f)" % v[2])
    if "TRAIN_AVANT_DIRECTION" in A:
        R = pose(g, {"TRAIN_AVANT_DIRECTION": 20})[g.id["TRAIN_TOURNANT"]][:3, :3] @ M0[g.id["TRAIN_TOURNANT"]][:3, :3].T; v = R @ np.array([0, 0, 1.0]); dit(v[0] < -.25, "direction : a l'image 20 la roue regarde a droite (x %.2f)" % v[0])
    # phare : lampe et surface lumineuse presentes a tous les niveaux, intensite reelle, axe vers l'avant
    ma = {p["material"] for n in g.N if n["name"] == "PHARE_TRAIN_DIODES" and "mesh" in n for p in g.j["meshes"][n["mesh"]]["primitives"]}; lum = [g.j["materials"][i] for i in ma]
    dit({"PHARE_TRAIN_DIODES", "PHARE_TRAIN_LUMIERE"} <= set(noms) and [m["name"] for m in lum] == ["LIGHTS"] and max(lum[0].get("emissiveFactor", [0])) >= 9e4, "phare : optiques et lampe presentes, emission %.0f cd" % max(lum[0].get("emissiveFactor", [0]) if lum else [0]))
    if "PHARE_TRAIN_LUMIERE" in g.id and "PHARE_TRAIN_DIODES" in g.id:
        L_ = M0[g.id["PHARE_TRAIN_LUMIERE"]]; vp, ix_, uv_ = g.sommets("PHARE_TRAIN_DIODES"); c_ = (vp.min(0) + vp.max(0)) / 2; dit(L_[2, 2] > .95 and np.linalg.norm(L_[:3, 3] - c_) < .05 and (vp.max(0) - vp.min(0)).max() > .075, "phare : lampe a %.0f mm des optiques, faisceau vers l'avant (%.2f), optiques larges de %.0f mm" % (1000 * np.linalg.norm(L_[:3, 3] - c_), L_[2, 2], 1000 * (vp.max(0) - vp.min(0)).max()))
    # matieres
    for m in g.j["materials"]:
        pb = m["pbrMetallicRoughness"]; ext = json.dumps(m.get("extensions", {}))
        if "baseColorTexture" in pb:
            q = [pb["baseColorTexture"]["index"], pb["metallicRoughnessTexture"]["index"], m["normalTexture"]["index"], m["occlusionTexture"]["index"]]; t = [g.j["images"][g.j["textures"][i]["source"]]["uri"] for i in q]
            dit(all(os.path.exists(os.path.join(D, u)) and os.path.exists(os.path.join(D, u + ".xml")) for u in t) and t[1] == t[3] and [u[-8:-4] for u in t[:3]] == ["ALBD", "COMP", "NORM"], "materiau %-18s 3 images et leurs .png.xml, %s" % (m["name"], m.get("alphaMode", "OPAQUE")))
        else:
            print("       materiau %-18s sans image, %s, couleur %s, emission %s %s" % (m["name"], m.get("alphaMode", "OPAQUE"), [round(x, 2) for x in pb.get("baseColorFactor", [])], m.get("emissiveFactor"), ext[:160]))
    som = tri = nk = 0; u16 = True; bas = []; uvb = []
    for n in g.N:
        if "mesh" not in n: continue
        for p in g.j["meshes"][n["mesh"]]["primitives"]:
            som += g.j["accessors"][p["attributes"]["POSITION"]]["count"]; tri += g.j["accessors"][p["indices"]]["count"] // 3; u16 &= g.j["accessors"][p["indices"]]["componentType"] == 5123; no = g.acc(p["attributes"]["NORMAL"]).astype(float); nk += int((~np.isfinite(no).all(1) | (np.abs(np.linalg.norm(no, axis=1) - 1) > .02)).sum())
        v, ix, uv = g.sommets(n["name"]); bas.append((v.min(0) / IN, v.max(0) / IN)); uvb.append((uv.min(), uv.max()))
        if n["name"] == "ROUE_FLOUE": floue = v / IN
        if n["name"] == "ROUE_DETAIL": det = v / IN
    lo, hi = np.min([b[0] for b in bas], 0), np.max([b[1] for b in bas], 0); w = float(np.interp(som, COURBE[:, 0], COURBE[:, 1])); print("       %d triangles, %d sommets ; boite x %.1f a %.1f, y %.1f a %.1f, a %.1f a %.1f pouces" % (tri, som, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    dit(u16 and nk == 0, "indices sur 16 bits, normales de longueur 1"); dit(max(abs(a) for b in uvb for a in b) < 8, "UV entre %.2f et %.2f" % (min(b[0] for b in uvb), max(b[1] for b in uvb))); dit(seuil >= .55 * w or k in (0, len(NIV) - 1), "affiche au-dessus de %.1f %% de l'ecran (demande %.1f %%, plancher du simulateur pour %d sommets %.1f %%)" % (max(seuil, w), seuil, som, w))
    if avant: dit(tri < .56 * avant, "%.0f %% des triangles du niveau precedent" % (100 * tri / avant))
    avant = tri; lim = .6 if k < len(NIV) - 1 else 1.0; dit(np.abs(floue.min(0) - det.min(0)).max() < lim and np.abs(floue.max(0) - det.max(0)).max() < lim, "roue floue : meme encombrement que la roue detaillee (%s contre %s)" % (np.round(floue.max(0) - floue.min(0), 1), np.round(det.max(0) - det.min(0), 1)))
print("RESULTAT :", "tout est conforme" if V.ok else "au moins un controle a echoue")

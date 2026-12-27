# -*- coding: utf-8 -*-
"""Controle independant des glTF des quatre modeles du fuselage (numpy seul) : noeuds, identifiants, animations, poses comparees a la cinematique, cables a deux os, comportements, matieres, niveaux.
python verifier_export_fus.py <dossier model> [MODELE...]"""
import sys, os, json, re
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.append(os.path.dirname(ICI))      # src/ en dernier : ses modules de meme nom ne passent pas devant ceux du fuselage
import numpy as np
import verifier_export as V, articulation_fus as AF, comportements_fus as CF, decoupe as DC, fente_tablette as FT
from verifier_export import G, IN, dit

D = sys.argv[1]; QUI = sys.argv[2:] or DC.MODELES
S = np.diag([IN, IN, IN, 1.0]); SI = np.linalg.inv(S); ech = lambda M: S @ np.asarray(M, float) @ SI            # H en pouces -> glTF en metres (memes axes)
quat = lambda q: np.array([[1 - 2 * (q[1] ** 2 + q[2] ** 2), 2 * (q[0] * q[1] - q[2] * q[3]), 2 * (q[0] * q[2] + q[1] * q[3])], [2 * (q[0] * q[1] + q[2] * q[3]), 1 - 2 * (q[0] ** 2 + q[2] ** 2), 2 * (q[1] * q[2] - q[0] * q[3])], [2 * (q[0] * q[2] - q[1] * q[3]), 2 * (q[1] * q[2] + q[0] * q[3]), 1 - 2 * (q[0] ** 2 + q[1] ** 2)]])


def canaux(g):
    if not hasattr(g, "canaux_"): g.canaux_ = [(a["name"], c["target"]["node"], c["target"]["path"], g.acc(a["samplers"][c["sampler"]]["input"])[:, 0], g.acc(a["samplers"][c["sampler"]]["output"]).astype(float)) for a in g.j.get("animations", []) for c in a["channels"]]
    return g.canaux_                                                              # garde sur l'objet : rangee par id(g), la liste d'un modele libere servait parfois au suivant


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


NOM = {c: a for c, (a, _) in AF.ANIMS.items()}; LONG = {a: n for a, n in AF.ANIMS.values()}
ETATS = [{}] + [{c: i} for c, (_, n) in AF.ANIMS.items() for i in (sorted({0, n // 5, n // 2, int(.63 * n), int(.8 * n), n} | set(range(0, n + 1, max(1, n // 25)))) if c not in AF.GOUV else (0, n // 4, n // 2, 3 * n // 4, n))] + [dict(cabine=130, direction=80, tab_dir=20), dict(profondeur=90, tab_prof=15, pilote=120), dict(soute=70, gpu=30, issue=90, oxygene=20, tab_dir=100, direction=0)]


for MODELE in QUI:
    print("\n===== " + MODELE)
    xml = open(os.path.join(D, MODELE + ".xml"), encoding="utf-8").read(); NIV = [(float(a), b) for a, b in re.findall(r'minSize="([\d.]+)" ModelFile="([^"]+)"', xml)]; ref = None; avant = None
    dit(DC.GUID[MODELE] in xml, "identifiant fixe du modele : %s" % DC.GUID[MODELE]); dit(len(NIV) == 5 and NIV[-1][0] == 0 and all(NIV[i][0] > NIV[i + 1][0] for i in range(len(NIV) - 1)), "%d niveaux, seuils %s" % (len(NIV), [round(a, 1) for a, _ in NIV]))
    g0 = G(os.path.join(D, NIV[0][1])); anims0 = [a["name"] for a in g0.j.get("animations", [])]; ATTENDUES = sorted(a for c_, (a, _) in AF.ANIMS.items() if DC.PAR_COMMANDE[c_] == MODELE); dit(sorted(anims0) == ATTENDUES, "animations de ce modele : %s" % ATTENDUES)
    for n in sorted(set(re.findall(r"<(?:ANIM_NAME|NODE_ID|IN_BASE_NAME)>([^<]+)<", xml))): dit(n in g0.id or n in anims0 or n in CF.APRES_EXPORT, "comportements : %s existe dans le modele%s" % (n, "" if n in g0.id or n in anims0 else " (noeud pose ensuite par paquet.py)"))
    dit(not [a for a in anims0 if a not in re.findall(r"<ANIM_NAME>([^<]+)<", xml)], "chaque animation est commandee : %s" % anims0)
    for k, (seuil, f) in enumerate(NIV):
        g = G(os.path.join(D, f)); print(f); noms = [n["name"] for n in g.N]; ids = [n.get("extensions", {}).get("ASOBO_unique_id", {}).get("id") for n in g.N]
        dit(len(set(ids)) == len(ids) and None not in ids and ids == noms, "%d noeuds, identifiants uniques et egaux aux noms" % len(ids)); dit([noms[i] for i in g.j["scenes"][g.j["scene"]]["nodes"]] == [MODELE], "une seule racine"); ref = ref or set(noms); neufs = sorted(set(noms) - ref); dit(all(n.endswith("_VITRES") for n in neufs), "noeuds repris du niveau 0 (sauf vitres regroupees : %s)" % neufs); mauvais = [n for n in noms if n in AF.NOEUDS and DC.PAR_COMMANDE[AF.NOEUDS[n]["cle"]] != MODELE]; dit(not mauvais, "aucun noeud mobile d'un autre modele %s" % mauvais); dit(not any("scale" in n and max(abs(x - 1) for x in n["scale"]) > 1e-4 for n in g.N), "aucune echelle")
        A = {a["name"]: a for a in g.j.get("animations", [])}; dur = {n: max(float(g.acc(e["input"])[-1, 0]) for e in a["samplers"]) * 30 for n, a in A.items()}; dit(all(abs(dur[n] - LONG[n]) < .01 for n in dur), "animations et images : %s" % {n: round(d, 1) for n, d in dur.items()})
        cibles = {}
        for a, nd, *_ in canaux(g): cibles.setdefault(nd, set()).add(a)
        dit(all(len(v) == 1 for v in cibles.values()), "chaque noeud n'appartient qu'a une animation")
        mob = {n: g.id[n] for n in AF.NOEUDS if n in g.id}; peaux = [i for i, n in enumerate(g.N) if "skin" in n]; pire = [0.0, 0.0, 0.0]; ou = ["", "", ""]; ETATS_ = [e for e in ETATS if not e or any(DC.PAR_COMMANDE[x] == MODELE for x in e)]
        for e in ETATS_:
            val = {c: AF.valeur(c, i) for c, i in e.items()}; M = pose(g, {NOM[c]: i for c, i in e.items()})
            for n, i in mob.items():
                Q = ech(AF.monde(n, val)); d = float(np.linalg.norm(M[i][:3, 3] - Q[:3, 3])); a = float(np.abs(M[i][:3, :3] - Q[:3, :3]).max())
                if d > pire[0]: pire[0], ou[0] = d, "%s %s" % (n, e)
                if a > pire[1]: pire[1], ou[1] = a, "%s %s" % (n, e)
            for i in peaux:                                                          # cables : sommets selon la norme, compares a l'etirement exact
                n = g.N[i]; q = n["name"][6:-5]; K = AF.etat(**val)[q]; sk = g.j["skins"][n["skin"]]; B = g.acc(sk["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); J = np.array([M[j] @ B[r] for r, j in enumerate(sk["joints"])])
                for p in g.j["meshes"][n["mesh"]]["primitives"]:
                    v = g.acc(p["attributes"]["POSITION"]).astype(float); h = np.c_[v, np.ones(len(v))]; w, jt = g.acc(p["attributes"]["WEIGHTS_0"]).astype(float), g.acc(p["attributes"]["JOINTS_0"]).astype(int); x = sum(w[:, r:r + 1] * np.einsum("nij,nj->ni", J[jt[:, r]], h) for r in range(4))[:, :3]; d = float(np.linalg.norm(x - h @ ech(K)[:3].T, axis=1).max())
                    if d > pire[2]: pire[2], ou[2] = d, "%s %s" % (n["name"], e)
                    if not e: dit(np.abs((M[i] @ h.T).T[:, :3] - x).max() < 2e-5, "cable %s : meme place au repos, avec ou sans squelette" % q)
        dit(pire[0] < 6e-4 and pire[1] < 4e-3, "poses de %d noeuds dans %d etats : ecart %.2f mm (%s), rotation %.4f (%s)" % (len(mob), len(ETATS_), pire[0] * 1000, ou[0], pire[1], ou[1]))
        if peaux: dit(pire[2] < 5e-3, "%d cables : ecart le long du cable %.2f mm (poids sur 8 bits) (%s)" % (len(peaux), pire[2] * 1000, ou[2]))
        for m in g.j["materials"]:
            pb = m["pbrMetallicRoughness"]
            if "baseColorTexture" in pb:
                q = [pb["baseColorTexture"]["index"]] + ([pb["metallicRoughnessTexture"]["index"], m["normalTexture"]["index"]] if "normalTexture" in m else []); t = [g.j["images"][g.j["textures"][i].get("source", g.j["textures"][i].get("extensions", {}).get("MSFT_texture_dds", {}).get("source"))]["uri"] for i in q]
                dit(all(os.path.exists(os.path.join(D, u)) and os.path.exists(os.path.join(D, u + ".xml")) for u in t), "materiau %-20s %d images et leurs .png.xml, %s" % (m["name"], len(t), m.get("alphaMode", "OPAQUE")))
            else: print("       materiau %-20s sans image, %s, couleur %s, extensions %s" % (m["name"], m.get("alphaMode", "OPAQUE"), [round(x, 2) for x in pb.get("baseColorFactor", [])], sorted(m.get("extensions", {}))))
        for n in ("IMMAT_G", "IMMAT_D", "IMMAT_DERIVE_G", "IMMAT_DERIVE_D", "IMMAT_GOUVERNE_G", "IMMAT_GOUVERNE_D"):      # surfaces de l'immatriculation : noeud, materiau et UV a elles ; NOIR_INTEGRAL emploie celles de la derive
            if k > 3 or MODELE != ("TBM960_FUSELAGE" if len(n) < 8 else "TBM960_EMPENNAGE"): continue
            i = g.id.get(n); p = g.j["meshes"][g.N[i]["mesh"]]["primitives"] if i is not None else []; m = g.j["materials"][p[0]["material"]] if len(p) == 1 else {}; uv = g.acc(p[0]["attributes"]["TEXCOORD_0"]).astype(float) if p else np.zeros((1, 2))
            dit(len(p) == 1 and m["name"] == ("Registration_Number" if len(n) < 8 else "Registration_Number_Derive") and "ASOBO_material_geometry_decal" in m.get("extensions", {}) and "baseColorTexture" not in m["pbrMetallicRoughness"] and (np.abs(uv.min(0)).max() < .01 and np.abs(uv.max(0) - 1).max() < .01 if len(n) < 8 else uv.min() > .05 and uv.max() < .95), "%s : materiau %s, UV de %s a %s" % (n, m.get("name"), uv.min(0).round(3).tolist(), uv.max(0).round(3).tolist()))
        som = tri = nk = 0; u16 = True; bas = []; prim = 0
        for i, n in enumerate(g.N):
            if "mesh" not in n: continue
            for p in g.j["meshes"][n["mesh"]]["primitives"]:
                prim += 1; som += g.j["accessors"][p["attributes"]["POSITION"]]["count"]; tri += g.j["accessors"][p["indices"]]["count"] // 3; no = g.acc(p["attributes"]["NORMAL"]).astype(float); nk += int((~np.isfinite(no).all(1) | (np.abs(np.linalg.norm(no, axis=1) - 1) > .02)).sum()); q = g.j["accessors"][p["attributes"]["POSITION"]]; bas.append((np.array(q["min"]) + np.array(n.get("translation", (0, 0, 0))), np.array(q["max"])))
        if MODELE == "TBM960_CABINE" and k < 2: L = [g.acc(p["attributes"]["POSITION"])[g.acc(p["indices"]).reshape(-1, 3)] for n in g.N if n["name"] == "CABINE_MESH" for p in g.j["meshes"][n["mesh"]]["primitives"]]; dit(bool(L) and FT.ouverte(np.concatenate(L)), "fente du logement de la tablette ouverte dans la planche de bord")
        w = DC.plancher(som); print("       %d triangles, %d sommets, %d lots de dessin" % (tri, som, prim)); dit(nk == 0, "normales de longueur 1"); plafond = DC.PLAFOND_PROPRE.get((MODELE, k), DC.PLAFOND[k]); dit(som <= plafond, "au plus %d sommets" % plafond)
        dit((k == len(NIV) - 1 and seuil == 0) or w - .01 <= seuil <= w + .15, "seuil %.1f %% de l'ecran, au plancher du jeu pour %d sommets : %.1f %% en Ultra, %.1f %% en High, %.1f %% en Medium" % (seuil, som, w, DC.plancher(som, "haut"), DC.plancher(som, "moyen")))
        if avant: dit(tri < (.56 if k < len(NIV) - 1 else .80) * avant, "%.0f %% des triangles du niveau precedent" % (100 * tri / avant))
        avant = tri
print("RESULTAT :", "tout est conforme" if V.ok else "au moins un controle a echoue")

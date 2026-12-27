# -*- coding: utf-8 -*-
"""Fabrique TBM960_POSTE_LOD0..3 : pieces retirees du fuselage (travail/pieces_L<q>.pkl) rangees sous des noeuds dont le pivot est celui du mouvement, plus quelques pieces neuves.
Tout est decrit en pouces dans le repere H (x gauche, y haut, a avant) ; ecriture en metres. Un noeud n'a au repos qu'une translation (multiple de 2^-12 m : la soustraction du pivot est alors exacte).
python fabrique.py [niveaux]"""
import os, pickle, sys
import numpy as np
import formes as X
from formes import repere, tra, rot, place, fusion, prisme, boite, rond, tour, cylindre, tige
from gltf_ecrit import Doc

ICI = os.path.dirname(os.path.abspath(__file__)); SM = os.path.join(ICI, "..", "sortie", "model"); PO = .0254; DUREE = 100 / 30.      # 100 % = 100 images a 30 par seconde, comme les autres modules
grille = lambda p: np.round(np.asarray(p, float) * PO * 4096) / 4096

# --- reperes de pieces_fus_cabine.py : X local a droite du pilote, Y vers le haut de la planche, Z vers le pilote
m_pan = lambda x, y, a: repere((x, y, a), (0, 0, -1), (-1, 0, 0))
m_inc = lambda x, y, z=0.: repere((x, y, -113.2 + .45 * (y - 8.8)), (0, .4104, -.9119), (-1, 0, 0)) @ tra(0, 0, z)
m_pla = lambda x, y, z=0.: repere((x, y, -131.3 - .59 * (y - 30.2)), (0, -.5082, -.8613), (-1, 0, 0)) @ tra(0, 0, z)
y_pont = lambda a: 2.16 + (a + 121.4) * .2075
H_PY = lambda x, a, h=.02: repere((x, y_pont(a) + h, a), (0, .97914, -.20317), (-1, 0, 0))
H_AV = lambda x, a, h=0.: repere((x, 3.18 + .673 * (a + 116.57) + h, a), (0, .82963, -.55834), (-1, 0, 0))
def autour(M, R): return M @ R @ np.linalg.inv(M)                    # mouvement R exprime dans le repere local M
def suite(*L): return np.linalg.multi_dot(L) if len(L) > 1 else L[0]
MX = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])      # profil (Y, Z) local tendu suivant X local

# --- matieres : celles du fuselage pour les pieces retirees, unies pour les pieces neuves
GROUPE = {"CABINE": "TBM960_CABINE", "ETIQUETTE": "TBM960_ETIQUETTES", "FILM": "TBM960_POSTE_FUME"}
UNI = {  # couleur lineaire, metal, rugosite
    "TBM960_POSTE_NOIR": ((.022, .022, .023), 0, .48), "TBM960_POSTE_CHROME": ((.60, .60, .61), 1, .24), "TBM960_POSTE_JAUNE": ((.86, .43, .012), 0, .42), "TBM960_POSTE_ROUGE": ((.52, .014, .011), 0, .38), "TBM960_POSTE_GRIS": ((.115, .115, .12), 0, .55)}
LAMPE = {  # couleur eteinte, lumiere en cd/m2
    "TBM960_POSTE_LAMPE_ROUGE": ((.42, .020, .016), (7800, 150, 80)), "TBM960_POSTE_LAMPE_AMBRE": ((.62, .215, .012), (7800, 2300, 60)), "TBM960_POSTE_LAMPE_VERTE": ((.020, .160, .060), (200, 5100, 1000)), "TBM960_POSTE_LAMPE_BLEUE": ((.020, .055, .200), (120, 1200, 6900)), "TBM960_POSTE_LAMPE_ROUGE_CLAIRE": ((.62, .60, .58), (7200, 400, 250)), "TBM960_POSTE_LAMPE_TRAIN": ((.58, .57, .53), (6900, 2200, 90))}
IMG = lambda n: "../texture/%s.png" % n


def matiere(nom):
    b = {"alphaMode": "OPAQUE", "doubleSided": False, "emissiveFactor": [0, 0, 0], "extras": {}, "name": nom}
    if nom == "TBM960_CABINE": b.update(normalTexture={"index": "TBM960_CABINE_NORM", "scale": 1}, occlusionTexture={"index": "TBM960_CABINE_COMP"}, pbrMetallicRoughness={"baseColorFactor": [1, 1, 1, 1], "baseColorTexture": {"index": "TBM960_CABINE_ALBD"}, "metallicFactor": 1, "metallicRoughnessTexture": {"index": "TBM960_CABINE_COMP"}, "roughnessFactor": 1})
    elif nom in ("TBM960_ETIQUETTES", "TBM960_POSTE_ETIQUETTES"):     # la seconde cache aussi la lumiere : lettres sombres sur une lampe allumee
        b.update(alphaMode="BLEND", extensions={"ASOBO_material_geometry_decal": {"mode": "default", "normalBlendFactor": 0, "emissiveBlendFactor": int(nom == "TBM960_POSTE_ETIQUETTES"), "occlusionBlendFactor": 0, "decalChan0": True, "decalChan1": False, "decalChan2": True}, "ASOBO_material_shadow_options": {"noCastShadow": True}}, pbrMetallicRoughness={"baseColorFactor": [1, 1, 1, 1], "baseColorTexture": {"index": "TBM960_ETIQUETTES_ALBD"}, "metallicFactor": 0, "roughnessFactor": .34})
    elif nom in UNI: c, m, r = UNI[nom]; b["pbrMetallicRoughness"] = {"baseColorFactor": list(c) + [1], "metallicFactor": m, "roughnessFactor": r}
    elif nom in LAMPE: c, e = LAMPE[nom]; b["emissiveFactor"] = list(e); b["pbrMetallicRoughness"] = {"baseColorFactor": list(c) + [1], "metallicFactor": 0, "roughnessFactor": .3}
    elif nom == "TBM960_POSTE_FUME": b.update(alphaMode="BLEND", doubleSided=True, extensions={"ASOBO_material_shadow_options": {"noCastShadow": True}}, pbrMetallicRoughness={"baseColorFactor": [.030, .040, .046, .62], "metallicFactor": 0, "roughnessFactor": .08})
    elif nom.startswith("TBM960_ECRAN_"): b.update(emissiveFactor=[20000, 20000, 20000], extensions={"ASOBO_tags": {"tags": ["Collision"]}}, pbrMetallicRoughness={"baseColorFactor": [0, 0, 0, 1], "metallicFactor": .85, "roughnessFactor": .25})     # noir et presque metal : la vitre ne renvoie plus que 15 % des reflets, le fond des pages reste noir en plein soleil
    elif nom == "TBM960_POSTE_CLIC": b.update(extensions={"ASOBO_material_invisible": {"enabled": True}}, pbrMetallicRoughness={"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 1, "roughnessFactor": 1})      # zone de clic, comme celles des cales
    elif nom == "TBM960_POSTE_COLLISION": b.update(extensions={"ASOBO_material_invisible": {"enabled": True}, "ASOBO_tags": {"tags": ["Collision"]}}, pbrMetallicRoughness={"baseColorFactor": [1, 0, 1, 1], "metallicFactor": 0, "roughnessFactor": 1})
    else: raise KeyError(nom)
    return b


class Poste:
    def __init__(s, q):
        s.q = q; s.P, s.compte = pickle.load(open(os.path.join(ICI, "..", "travail", "pieces_L%d.pkl" % q), "rb")); s.N = []; s.i = {}; s.A = {}; s.pris = set(); s.remplace = {}; s.neufs = {}

    def noeud(s, nom, pivot=(0, 0, 0), parent=None, coupe=None, neuf=(), etiquette=None, autre=None):
        """coupe : noms des groupes de pieces retirees (par defaut celui du noeud) ; neuf : [(matiere, forme en pouces dans H, dernier niveau ou elle existe)] ; autre : matiere qui remplace celle de la cabine (voyants)."""
        coupe = [nom] if coupe is None else coupe; prims = []; t = grille(pivot)
        for c in coupe:
            for g, (A, T) in s.P.get(c, {}).items():
                m = etiquette if g == "ETIQUETTE" and etiquette else autre if g == "CABINE" and autre else GROUPE[g]; P = A["POSITION"].astype(np.float64); V = (P - t).astype(np.float32); s.ecart = max(getattr(s, "ecart", 0.), float(np.abs(V.astype(np.float64) + t - P).max())); assert s.ecart < 6e-8, nom; prims.append((m, V, A["NORMAL"], A["TEXCOORD_0"], T)); s.pris.add((c, g))
        F = {}
        for m, f, n in neuf:
            if s.q <= n: F.setdefault(m, []).append(f)
        for m, L in F.items():
            v, n, f = fusion(*[x[:3] for x in L]); prims.append((m, (v * PO - t).astype(np.float32), n.astype(np.float32), X.uv((v, n, f)).astype(np.float32) if not m.startswith("TBM960_ECRAN_") else L[0][3].astype(np.float32), f)); s.neufs[nom] = s.neufs.get(nom, 0) + len(f)
        if not prims and not (coupe == [] and neuf == ()): return False
        s.i[nom] = len(s.N); s.N.append(dict(nom=nom, t=t, parent=parent, prims=prims)); return True

    def anime(s, anim, nom, cles):
        """cles : [(pourcentage, mouvement absolu dans H)] ; identite = position dessinee."""
        if nom not in s.i: return
        n = s.N[s.i[nom]]; tp = s.N[s.i[n["parent"]]]["t"] if n["parent"] else np.zeros(3); R, T, K = [], [], []; dq = None
        for p, M in cles:
            q = quat(M[:3, :3]); q = -q if dq is not None and q @ dq < 0 else q; dq = q; R.append(q); T.append(M[:3, :3] @ n["t"] + M[:3, 3] * PO - tp); K.append(p / 100 * DUREE)
        R, T, K = np.array(R), np.array(T), np.array(K, np.float32); a = s.A.setdefault(anim, [])
        if np.abs(R - R[0]).max() > 1e-7 or abs(abs(R[0][3]) - 1) > 1e-9: a.append((nom, "rotation", K, R.astype(np.float32)))
        if np.abs(T - (n["t"] - tp)).max() > 1e-7: a.append((nom, "translation", K, T.astype(np.float32)))

    def ecrit(s, f):
        d = Doc(); j = d.j; im, ma, ext = {}, {}, {"ASOBO_normal_map_convention", "ASOBO_unique_id"}

        def tex(nom):
            if nom not in im: im[nom] = len(im); j["images"].append({"mimeType": "image/png", "name": nom, "uri": IMG(nom)}); j["textures"].append({"sampler": 0, "source": im[nom]})
            return im[nom]

        def mat(nom):
            if nom not in ma:
                m = matiere(nom); ext.update(m.get("extensions", {}))
                for b in (m, m["pbrMetallicRoughness"]):
                    for k in list(b):
                        if k.endswith("Texture"): b[k] = dict(b[k], index=tex(b[k]["index"]))
                ma[nom] = len(ma); j["materials"].append(m)
            return ma[nom]
        j["samplers"] = [{"magFilter": 9729, "minFilter": 9987}]
        for n in s.N:
            e = {"name": n["nom"], "extensions": {"ASOBO_unique_id": {"id": n["nom"]}}}; tp = s.N[s.i[n["parent"]]]["t"] if n["parent"] else np.zeros(3); t = n["t"] - tp
            if np.abs(t).max() > 0: e["translation"] = [float(v) for v in t]
            if n["prims"]:
                P = []
                for m, V, No, U, T in n["prims"]:
                    I = T.reshape(-1); I = I.astype(np.uint16 if len(V) < 65535 else np.uint32); P.append({"attributes": {"POSITION": d.ajoute(V, True, 34962), "NORMAL": d.ajoute(No.astype(np.float32), False, 34962), "TEXCOORD_0": d.ajoute(U.astype(np.float32), False, 34962)}, "indices": d.ajoute(I, False, 34963), "material": mat(m)})
                e["mesh"] = len(j["meshes"]); j["meshes"].append({"name": n["nom"], "primitives": P})
            j["nodes"].append(e)
        rac = len(s.N); j["nodes"].append({"name": "TBM960_POSTE", "extensions": {"ASOBO_unique_id": {"id": "TBM960_POSTE"}}, "children": []}); racines = [rac]
        for i, n in enumerate(s.N):
            if n["parent"]: j["nodes"][s.i[n["parent"]]].setdefault("children", []).append(i)
            elif n["nom"] == "PANEL_COLLISION": racines.append(i)
            else: j["nodes"][rac]["children"].append(i)
        j["scenes"][0]["nodes"] = racines
        for nom in sorted(s.A):
            a = {"name": nom, "channels": [], "samplers": []}
            for n, p, K, V in s.A[nom]: a["channels"].append({"sampler": len(a["samplers"]), "target": {"node": s.i[n], "path": p}}); a["samplers"].append({"input": d.ajoute(K, True), "interpolation": "LINEAR", "output": d.ajoute(V)})
            if a["channels"]: j["animations"].append(a)
        j["extensionsUsed"] = sorted(ext); d.ecrit(f); return d


def quat(R):
    t = np.trace(R)
    if t > 0: w = np.sqrt(1 + t) / 2; return np.array([(R[2, 1] - R[1, 2]) / (4 * w), (R[0, 2] - R[2, 0]) / (4 * w), (R[1, 0] - R[0, 1]) / (4 * w), w])
    i = int(np.argmax(np.diag(R))); k, l = (i + 1) % 3, (i + 2) % 3; r = np.sqrt(1 + R[i, i] - R[k, k] - R[l, l]) / 2; q = np.zeros(4); q[i] = r; q[k] = (R[k, i] + R[i, k]) / (4 * r); q[l] = (R[l, i] + R[i, l]) / (4 * r); q[3] = (R[l, k] - R[k, l]) / (4 * r); return q

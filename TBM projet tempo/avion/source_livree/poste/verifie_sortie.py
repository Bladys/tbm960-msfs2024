# -*- coding: utf-8 -*-
"""Integrite des fichiers livres : glTF (tailles, bornes, indices, normales, extensions, noms), renvois du XML vers les modeles, cfg. python verifie_sortie.py"""
import json, os, re, sys
import numpy as np
import xml.etree.ElementTree as ET
from gltf_np import Modele
S = "H:/TBM 980/TBM 960/TBM projet tempo/poste/sortie"; ECHEC = []; TYPES = {5121: 1, 5123: 2, 5125: 4, 5126: 4}; NB = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def dit(ok, t): print("   ", "ok   " if ok else "ECHEC", t); ECHEC.append(t) if not ok else None


def modele(f):
    m = Modele(f); j = m.j; b = open(os.path.join(os.path.dirname(f), j["buffers"][0]["uri"]), "rb").read(); P = []
    if len(b) != j["buffers"][0]["byteLength"]: P.append("taille du .bin")
    for i, a in enumerate(j["accessors"]):
        v = j["bufferViews"][a["bufferView"]]; t = TYPES[a["componentType"]] * NB[a["type"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); fin = o + (a["count"] - 1) * v.get("byteStride", t) + t
        if fin > min(len(b), v.get("byteOffset", 0) + v["byteLength"]): P.append("accesseur %d hors du fichier" % i)
        if o % TYPES[a["componentType"]]: P.append("accesseur %d mal aligne" % i)
    ext = set(re.findall(r'"((?:ASOBO|KHR|MSFT)_\w+)"\s*:', json.dumps({k: v for k, v in j.items() if k not in ("extensionsUsed",)}))); manque = ext - set(j.get("extensionsUsed", [])); tri = 0; nm = 0.
    if manque: P.append("extensions non declarees %s" % sorted(manque))
    for me in j["meshes"]:
        for pr in me["primitives"]:
            A = {k: m.lit(x) for k, x in pr["attributes"].items()}; I = m.lit(pr["indices"]).reshape(-1); X = A["POSITION"]; a = j["accessors"][pr["attributes"]["POSITION"]]; tri += len(I) // 3
            if any(not np.isfinite(x.astype(float)).all() for x in A.values()): P.append("valeur non finie dans " + me["name"])
            if I.max() >= len(X) or len(I) % 3: P.append("indices de " + me["name"])
            if "min" not in a or not np.allclose(a["min"], X.min(0), atol=1e-6) or not np.allclose(a["max"], X.max(0), atol=1e-6): P.append("bornes de " + me["name"])
            nm = max(nm, float(np.abs(np.linalg.norm(A["NORMAL"], axis=1) - 1).max()))
            if {len(x) for x in A.values()} != {len(X)}: P.append("attributs inegaux dans " + me["name"])
    noms = [n["name"] for n in j["nodes"]]; D = sorted({n for n in noms if noms.count(n) > 1}); u = [n["extensions"]["ASOBO_unique_id"]["id"] for n in j["nodes"] if "ASOBO_unique_id" in n.get("extensions", {})]
    if D or len(set(u)) != len(u): P.append("noms de noeuds en double %s" % D)
    if [n for n in noms if re.search(r"[^\w\-]", n)] and "POSTE" in f: P.append("caractere interdit dans un nom de noeud")
    an = [a["name"] for a in j.get("animations", [])]
    if len(set(an)) != len(an): P.append("animations en double")
    for a in j.get("animations", []):
        for s in a["samplers"]:
            t = m.lit(s["input"]).reshape(-1)
            if (np.diff(t) <= 0).any() or t[0] < 0: P.append("temps de " + a["name"])
    dit(not P, "%s : %d noeuds, %d triangles, normales a %.0e pres %s" % (os.path.basename(f), len(noms), tri, nm, sorted(set(P))[:5] or "")); return noms, an, j


print("modeles"); M = {}
for d in ("model", "fuselage"):
    for f in sorted(x for x in os.listdir(S + "/" + d) if x.endswith(".gltf")): M[f] = modele(S + "/%s/%s" % (d, f))
print("comportements"); x = S + "/model/TBM960_POSTE.xml"; t = open(x, encoding="utf-8").read(); R = ET.parse(x).getroot(); noms, an, j = M["TBM960_POSTE_LOD0.gltf"]
L = [(float(e.get("minSize")), e.get("ModelFile")) for e in R.iter("LOD")]; dit([f for s, f in L] == ["TBM960_POSTE_LOD%d.gltf" % i for i in range(4)] and [s for s, f in L] == sorted([s for s, f in L], reverse=True) and L[-1][0] == 0, "niveaux : %s" % L)
dev = open("H:/TBM 980/TBM 960/TBM projet tempo/poste/travail/essai/poste_developpe.txt", encoding="utf-8").read()
N = set(re.findall(r'\b(?:Node|NODE_ID|node)="?([A-Z][A-Z0-9_]+)', dev)) | set(re.findall(r"<(?:Node|NODE_ID|IN_BASE_NAME)>\s*([A-Z][A-Z0-9_]+)", t)) | {c.get("Node") for c in R.iter("Component") if c.get("Node")}; dit(N <= set(noms), "%d noeuds cites, tous dans le niveau 0 %s" % (len(N), sorted(N - set(noms)) or ""))
Q = set(re.findall(r'<Animation Name="([^"]+)"', dev)) | set(re.findall(r"<ANIM_NAME[A-Z_]*>\s*([A-Z][A-Z0-9_]+)", t)) | set(re.findall(r"<BRAKE_ANIM_NAME_[LR]>\s*([A-Z][A-Z0-9_]+)", t)); dit(Q <= set(an), "%d animations citees, toutes dans le niveau 0 %s ; non citees : %s" % (len(Q), sorted(Q - set(an)) or "", sorted(set(an) - Q) or "aucune"))
for i in (1, 2, 3): n, a, _ = M["TBM960_POSTE_LOD%d.gltf" % i]; dit(set(n) <= set(noms) and set(a) <= set(an), "niveau %d : noeuds et animations pris parmi ceux du niveau 0" % i)
ids = [c.get("ID") for c in R.iter("Component")]; dit(len(ids) == len(set(ids)), "%d composants, noms tous differents" % len(ids)); dit(not re.search(r"&(?!amp;|lt;|gt;|quot;|apos;|#)", t), "caracteres speciaux proteges")
im = {os.path.basename(i["uri"]) for f in M for i in M[f][2].get("images", []) if "POSTE" in f}; fu = {os.path.basename(i["uri"]) for f in M for i in M[f][2].get("images", []) if "FUSELAGE" in f}; dit(im <= fu, "images du poste, toutes deja dans le fuselage : %s" % sorted(im))
print("reglages")
for f in sorted(os.listdir(S + "/config")):
    b = open(S + "/config/" + f, "rb").read(); b.decode("utf-8"); dit(not b.startswith(b"\xef\xbb\xbf"), f + " : UTF-8 sans BOM")
c = open(S + "/config/panel.cfg", encoding="utf-8").read(); v = re.findall(r"(?m)^texture\s*=\s*(\S+)", c); dit(set(v) <= {m["name"] for m in j["materials"]} and len(v) == 3, "vitres du panneau : %s" % v)
c = open(S + "/config/cameras_instruments_extrait.cfg", encoding="utf-8").read(); g = re.findall(r"GUID = (\{[^}]+\})", c); dit(len(set(g)) == len(g) == 6, "%d vues d'instruments, identifiants differents" % len(g)); w = set(re.findall(r'VarToggle_EX1 = "(\w+)"', c)); dit(all("L:1:" + k in t for k in w), "variables des vues lues par les comportements : %s" % sorted(w))
print("\n%d echecs" % len(ECHEC), ECHEC); sys.exit(1 if ECHEC else 0)

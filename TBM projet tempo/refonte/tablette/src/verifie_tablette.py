# -*- coding: utf-8 -*-
"""Controle du module TBM960_Tablette : modeles, textures, comportement (code RPN joue dans le temps), configuration.
python verifie_tablette.py [dossier sortie]"""
import json, os, re, sys
import numpy as np
from xml.etree import ElementTree as ET
from PIL import Image
import geo as G
S = sys.argv[1] if len(sys.argv) > 1 else os.path.join(G.ICI, "..", "sortie"); NOM = "TBM960_TABLETTE"; ok = True


def dit(c, t):
    global ok
    ok &= bool(c); print(("ok     " if c else "ECHEC  ") + t); return bool(c)


# ------------------------------------------------------------------ modeles
BUDGET = {0: (12000, 18000), 1: (0, 4000), 2: (0, 800), 3: (0, 120)}; noeuds = {}; anims = {}; T0 = None
for q in range(4):
    f = os.path.join(S, "model", "%s_LOD%d.gltf" % (NOM, q)); m = G.Modele(f); j = m.j; N = j["nodes"]; noeuds[q] = {n["name"] for n in N}; anims[q] = {a["name"]: a for a in j.get("animations", [])}; b_ = len(m.b)
    dit(all(n.get("extensions", {}).get("ASOBO_unique_id", {}).get("id") == n["name"] for n in N) and len(noeuds[q]) == len(N), "LOD%d : %d noeuds, chacun son ASOBO_unique_id" % (q, len(N))); dit(not any(k in n for n in N for k in ("scale", "matrix")), "LOD%d : aucune echelle" % q); dit(j["buffers"][0]["byteLength"] == b_ and all(v["byteOffset"] % 4 == 0 and v["byteOffset"] + v["byteLength"] <= b_ and "byteStride" not in v for v in j["bufferViews"]), "LOD%d : donnees alignees, non entrelacees, dans le fichier" % q)
    dit(set(j["extensionsUsed"]) >= {e for x in j["materials"] + N for e in x.get("extensions", {})}, "LOD%d : extensions declarees" % q); dit({x["name"] for x in j["materials"]} <= {NOM, "TBM960_ECRAN_T", "TBM960_TABLETTE_CLIC"}, "LOD%d : matieres %s" % (q, sorted(x["name"] for x in j["materials"])))
    for im in j["images"]: x = Image.open(os.path.join(S, "model", im["uri"])); dit(all(v & (v - 1) == 0 for v in x.size) and x.mode == "RGB", "LOD%d : image %s %s %s" % (q, os.path.basename(im["uri"]), x.size, x.mode)) if q == 0 else None
    t = 0; W = m.mondes(); grandes = []; pb = []
    for i, n in enumerate(N):
        if "mesh" not in n: continue
        for p in j["meshes"][n["mesh"]]["primitives"]:
            X, No, U, F = [m.lit(p["attributes"][k]) for k in ("POSITION", "NORMAL", "TEXCOORD_0")] + [m.lit(p["indices"]).reshape(-1, 3)]; a = j["accessors"][p["attributes"]["POSITION"]]; mat = j["materials"][p["material"]]["name"]; c = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); ai = np.linalg.norm(c, axis=1) / 2
            if F.max() >= len(X) or len(np.unique(F)) != len(X): pb.append((n["name"], "indices"))
            if not (np.allclose(a["min"], X.min(0), atol=1e-6) and np.allclose(a["max"], X.max(0), atol=1e-6)): pb.append((n["name"], "bornes"))
            if ai.min() <= 1e-13: pb.append((n["name"], "%d triangles plats" % (ai <= 1e-13).sum()))
            if np.abs(np.linalg.norm(No, axis=1) - 1).max() > 1e-3: pb.append((n["name"], "normales"))
            d = (c[:, None] * No[F]).sum(2) / (2 * ai[:, None] + 1e-30); r = (d.min(1) < -.2)
            if r.any(): pb.append((n["name"], "%d triangles contre leur normale (%.2f mm2 au plus)" % (r.sum(), ai[r].max() * 1e6)))
            if U.min() < -1e-4 or U.max() > 1.0001: pb.append((n["name"], "UV hors de 0-1"))
            if "CLIC" not in mat: t += len(F); grandes += [(float(v) * 1e4, n["name"], mat) for v in ai if v > .0015]
    dit(not pb, "LOD%d : sommets, bornes, normales, faces et UV %s" % (q, pb or "")); dit(BUDGET[q][0] <= t <= BUDGET[q][1], "LOD%d : %d triangles visibles" % (q, t)); print("         grandes faces (cm2) :", sorted(({(k, m_): (round(sum(g[0] for g in grandes if g[1:] == (k, m_))), sum(g[1:] == (k, m_) for g in grandes)) for _, k, m_ in grandes}).items()))
    lo = np.concatenate([x[3] for x in m.morceaux(None)]); T0 = (lo.min(0), lo.max(0)) if q == 0 else T0
    if q == 3: r = np.linalg.norm(lo.max(0) - lo.min(0)) / np.linalg.norm(T0[1] - T0[0]); dit(r > .97, "dernier niveau a la taille du modele : %.0f %%" % (100 * r))
    dit(set(anims[q]) >= {"TAB_CORPS", "TAB_PORTE"} and all(abs(m.lit(s["input"])[-1] - (16 / 3. if n == "TAB_PORTE" else 10 / 3.)) < 1e-3 and m.lit(s["input"])[0] == 0 and (np.diff(m.lit(s["input"])) > 0).all() for n, a in anims[q].items() for s in a["samplers"]), "LOD%d : animations %s, instants croissants, 100 %% = 3,333 s (porte 5,333 s)" % (q, sorted(anims[q])))
# ------------------------------------------------------------------ comportement
x = open(os.path.join(S, "model", NOM + ".xml"), encoding="utf-8").read(); R = ET.fromstring(x.encode("utf-8")); L = [l.get("ModelFile") for l in R.iter("LOD")]; dit(L == ["%s_LOD%d.gltf" % (NOM, q) for q in range(4)], "XML : les quatre niveaux, seuils %s" % [l.get("minSize") for l in R.iter("LOD")])
nd = [e.text for t in ("NODE_ID", "IN_BASE_NAME") for e in R.iter(t)]; an = [e.text for e in R.iter("ANIM_NAME")]; dit(set(nd) <= noeuds[0] and set(an) == set(anims[0]), "XML : %d noeuds et %d animations trouves dans le modele" % (len(set(nd)), len(an))); ids = [e.get("ID") for e in R.iter("Component")]; dit(len(set(ids)) == len(ids), "XML : %d composants, noms tous differents" % len(ids))
CONTRAT = open(next(f for f in (os.path.join(G.RAC, "systemes", "CONTRAT.md"), os.path.join(G.RAC, "..", "systemes", "CONTRAT.md")) if os.path.exists(f)), encoding="utf-8").read(); lv = set(re.findall(r"L:1:TBM960_(\w+)", x)); dit(all("`%s`" % v in CONTRAT for v in lv), "XML : variables %s, toutes dans CONTRAT.md" % sorted(lv))


def rpn(code, V):
    """petit interprete RPN : variables dans V (nom entre parentheses, sans l'unite)"""
    T = re.findall(r"\([^)]*\)|'[^']*'(?:_n)?|if\{|els\{|\}|[^\s]+", code); P, r = [], {}

    def bloc(i):
        n = 1
        while n: n += (T[i] in ("if{", "els{")) - (T[i] == "}"); i += 1
        return i

    def joue(i, fin):
        while i < fin:
            t = T[i]
            if t.startswith("(>"): V[t[2:-1].split(",")[0].strip()] = P.pop()
            elif t.startswith("("): P.append(V[t[1:-1].split(",")[0].strip()])
            elif t.startswith("'"): P.append(t[1:-1])
            elif t == "if{":
                c = P.pop(); f = bloc(i + 1); g = None
                if f < fin and T[f] == "els{": g = bloc(f + 1)
                if c: joue(i + 1, f - 1)
                elif g: joue(f + 1, g - 1)
                i = (g or f) - 1
            elif re.fullmatch(r"sp\d+", t): r[t[2:]] = P.pop()
            elif re.fullmatch(r"l\d+", t): P.append(r[t[1:]])
            elif t == "!": P.append(float(not P.pop()))
            elif t in ("+", "-", "*", "/", "min", "max", "<", ">", "<=", ">=", "==", "!=", "and", "or"):
                b, a = P.pop(), P.pop(); P.append({"+": lambda: a + b, "-": lambda: a - b, "*": lambda: a * b, "/": lambda: a / b, "min": lambda: min(a, b), "max": lambda: max(a, b), "<": lambda: float(a < b), ">": lambda: float(a > b), "<=": lambda: float(a <= b), ">=": lambda: float(a >= b), "==": lambda: float(a == b), "!=": lambda: float(a != b), "and": lambda: float(bool(a) and bool(b)), "or": lambda: float(bool(a) or bool(b))}[t]())
            else: P.append(float(t))
            i += 1
    joue(0, len(T)); return P


maj = next(R.iter("UPDATE_CODE")).text; vis = {}
for e in R.iter("UseTemplate"):
    if e.get("Name") == "ASOBO_GT_Component_Visibility_Template": vis[e.find("NODE_ID").text] = e.find("VISIBILITY_CODE").text
for dt, nom in ((1 / 60., "60 images par seconde"), (1 / 25., "25 images par seconde")):
    V = {"E:SIMULATION TIME": 100., "O:TBM960_TAB_HEURE": 0., "O:TBM960_TAB_DEPART": 0., "L:1:TBM960_TAB_VISIBLE": 1., "L:1:TBM960_TAB_POS": 0., "A:INTERACTIVE POINT OPEN:'PortePilote'_n": 30.}; P = rpn(maj, V); assert not P, P
    dit(V["L:1:TBM960_TAB_POS"] == 100, "au chargement, visible : tout de suite sur la vitre (%s)" % nom)
    for k in range(80): V["E:SIMULATION TIME"] += dt; rpn(maj, V)
    V["L:1:TBM960_TAB_VISIBLE"] = 0.; t = 0.; trous = []; H = []
    while V["L:1:TBM960_TAB_POS"] > 0 and t < 9:
        V["E:SIMULATION TIME"] += dt; t += dt; rpn(maj, V); v = {n: bool(rpn(c, V)[0]) for n, c in vis.items()}; H.append((V["L:1:TBM960_TAB_POS"], v))
    dit(abs(t - 1.5) < .1 and all(a[0] > b[0] for a, b in zip(H, H[1:])), "rangement en %.2f s, sans a-coup (%s)" % (t, nom)); dit(any(not v["TAB_CORPS"] for p, v in H) and all(not v["TAB_CORPS"] for p, v in H if 47 <= p < 50) and all(v["TAB_CORPS"] for p, v in H if p < 47 or p >= 50), "le saut de la vitre a la planche se fait cache : %s images sans tablette" % sum(not v["TAB_CORPS"] for p, v in H))
    V["L:1:TBM960_TAB_VISIBLE"] = 1.; t = 0.
    while V["L:1:TBM960_TAB_POS"] < 100 and t < 9: V["E:SIMULATION TIME"] += dt; t += dt; rpn(maj, V)
    dit(abs(t - 1.5) < .1, "sortie en %.2f s (%s)" % (t, nom)); a = V["L:1:TBM960_TAB_POS"]; V["O:TBM960_TAB_DEPART"] = 60; rpn(maj, V); dit(V["L:1:TBM960_TAB_POS"] == a, "en pause, rien ne bouge")
for p, att in ((100, 30.), (60, 30.), (48.4, 0.), (0, 0.)): V["L:1:TBM960_TAB_POS"] = p; c = next(e.find("ANIM_CODE").text for e in R.iter("UseTemplate") if e.find("ANIM_NAME") is not None and e.find("ANIM_NAME").text == "TAB_PORTE"); dit(rpn(c, V) == [att], "porte ouverte a 30 %%, TAB_POS %s : la piece suit a %s %%" % (p, rpn(c, V)[0]))
for e in R.iter("UseTemplate"):
    if e.get("Name") != "ASOBO_CT_Simple_Interaction_Template": continue
    n = e.find("IN_BASE_NAME").text; c = e.find("ON_EVENT").text; t = e.find("SaveParameters").find("TOOLTIPS_TITLE").text; k = re.search(r"\(>(L:1:\w+)", c).group(1); r = []
    for v in (1., 0.): V[k] = v; b = rpn(t, V); rpn(c, V); r.append((v, b[0], V[k]))
    dit(r[0][2] == 0 and r[1][2] == 1 and all(isinstance(z[1], str) for z in r), "clic %s : %s" % (n, r))
# ------------------------------------------------------------------ configuration
p = open(os.path.join(S, "panel", "panel.cfg"), encoding="utf-8").read(); dit("texture = TBM960_ECRAN_T" in p and "pixel_size = 1464,984" in p and "[VCockpit04]" in p and p.isascii(), "panel.cfg : section 04, 1464 x 984, sans accent"); p = open(os.path.join(S, "config", "attached_objects_extrait.cfg"), encoding="utf-8").read(); dit(p.isascii() and p.count("[SIM_ATTACHMENT.") == 1, "attached_objects : une piece, sans accent")
print("RESULTAT :", "tout est conforme" if ok else "AU MOINS UN CONTROLE A ECHOUE")

# -*- coding: utf-8 -*-
"""porte.py : la garniture neuve de la porte pilote (noeud POR_013 du poste) suit la porte du fuselage. L'export du socle lui donne une rotation reguliere ; la porte exterieure, elle, part apres la poignee, accelere, ralentit, puis attend le marchepied. On recopie donc la courbe de PORTE_PILOTE : au meme pour cent, les deux sont au meme angle.
python porte.py <dossier model>"""
import glob, os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path[:0] = [ICI, ICI + "/../../socle"]
import gltf_ecrit, morceaux as MO, lieux
COMPOSANT = """		<!-- Garniture de la porte pilote : meme code et meme courbe que la porte du fuselage (OUVRANT_PORTE_PILOTE) -->
		<Component ID="GARNITURE_PORTE_PILOTE">
			<UseTemplate Name="ASOBO_GT_Anim_Template">
				<ANIM_NAME>POR_013</ANIM_NAME>
				<ANIM_CODE>(A:INTERACTIVE POINT OPEN:'PortePilote'_n, Percent)</ANIM_CODE>
			</UseTemplate>
		</Component>
"""


def courbe(d, nom):
    for a in d.j.get("animations", []):
        for c in a["channels"]:
            if d.j["nodes"][c["target"]["node"]]["name"] == nom and c["target"]["path"] == "rotation": s = a["samplers"][c["sampler"]]; return a, c, d.D[s["input"]].astype(np.float32), d.D[s["output"]].astype(np.float32)
    return None


PARTENT = ("POR_010", "POR_011", "POR_012", "POR_013", "GAU_034", "DIV_001", "GRAVURES_POR_013")
BAGUE_C, BAGUE_N, BAGUE_R = np.array((22.16, 5.59, -119.22)), np.array((-.4530, .1010, -.8860)), .788      # bague de la bouche d'air de l'avion (PP_BOUCHE_AIR), pouces H : centre, axe vers le pilote, rayon du trou


def buse(X, T):
    """triangles de la buse figee de la bouche d'air de l'accoudoir (PP_BOUCHE_AIR sans sa bague) : morceaux entiers qui tiennent dans le trou de la bague"""
    n = BAGUE_N / np.linalg.norm(BAGUE_N); C = X[T][:, :, :3] - BAGUE_C; h = C @ n; r = np.linalg.norm(C - h[..., None] * n, axis=-1); pres = (r.max(1) < 1.3) & (np.abs(h).max(1) < .8); s = np.zeros(len(T), bool)
    if not pres.any(): return s
    k = np.nonzero(pres)[0]; g = MO.groupes(X[:, :3], T[k])
    for v in np.unique(g):
        q = k[g == v]
        if r[q].max() < .75 and h[q].max() > -.25: s[q] = True
    return s


def bouche_possible(jeu):
    """La bouche orientable GAU_034 peut remplacer la buse figee : livree par la coque avec son axe de porte, et buse reconnue dans la porte de l'avion."""
    d = gltf_ecrit.Doc(jeu + "/model/TBM960_COCKPIT_LOD0.gltf"); noms = {n["name"] for n in d.j["nodes"]}
    if not {"GAU_034", "GAU_034_CADRE", "POR_013"} <= noms or courbe(d, "POR_013") is None: return ()
    e = gltf_ecrit.Doc(MO.MODELES + lieux.MODELES_PORTE + "_LOD0.gltf"); n = next(n for n in e.j["nodes"] if n["name"] == "PORTE_PILOTE_MESH"); t = MO.positions(e)["PORTE_PILOTE_MESH"]
    if not any(buse(np.asarray(e.D[p["attributes"]["POSITION"]], float) / .0254 + t, np.asarray(e.D[p["indices"]]).reshape(-1, 3).astype(int)).any() for p in e.j["meshes"][n["mesh"]]["primitives"]): return ()
    return tuple(int(f[-6]) for f in sorted(glob.glob(jeu + "/model/TBM960_COCKPIT_LOD*.gltf")) if any(x["name"] == "GAU_034" for x in gltf_ecrit.Doc(f).j["nodes"]))


def assoit(jeu):
    """Assoit la boule de GAU_034 dans la bague de l'avion, tournee dans l'axe de cette bague. Rend le deplacement en mm et l'angle en degres. Un second passage ne change rien."""
    import json; n = BAGUE_N / np.linalg.norm(BAGUE_N); d = gltf_ecrit.Doc(jeu + "/model/TBM960_COCKPIT_LOD0.gltf"); N = {x["name"]: x for x in d.j["nodes"]}; p0 = MO.positions(d)["GAU_034"]
    X = np.vstack([np.asarray(d.D[p["attributes"]["POSITION"]], float) / .0254 for p in d.j["meshes"][N["GAU_034"]["mesh"]]["primitives"]]); r = np.linalg.norm(X, axis=1); rho = float(np.percentile(r, 60)); a = X.mean(0); a /= np.linalg.norm(a)
    but = BAGUE_C + n * (.05 - np.sqrt(max(rho ** 2 - BAGUE_R ** 2, 0))); v = np.cross(a, n); c = float(a @ n); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); R = np.eye(3) + K + K @ K / (1 + c); dep = (but - p0) * .0254
    if np.abs(dep).max() < 1e-4 and c > .9999: return 0., 0., rho
    for f in sorted(glob.glob(jeu + "/model/TBM960_COCKPIT_LOD*.gltf")):
        d = gltf_ecrit.Doc(f); j = d.j; N = {x["name"]: x for x in j["nodes"]}
        if "GAU_034" not in N: continue
        N["GAU_034_CADRE"]["translation"] = (np.array(N["GAU_034_CADRE"].get("translation", (0, 0, 0)), float) + dep).tolist()
        for p in j["meshes"][N["GAU_034"]["mesh"]]["primitives"]:
            for k in ("POSITION", "NORMAL", "TANGENT"):
                if k in p["attributes"]: i = p["attributes"][k]; x = np.array(d.D[i], np.float32); x[:, :3] = x[:, :3] @ R.T.astype(np.float32); d.remplace(i, x)
        for A in j.get("animations", []):
            for ch in A["channels"]:
                if j["nodes"][ch["target"]["node"]]["name"] not in ("GAU_034", "GAU_034_CADRE"): continue
                assert ch["target"]["path"] == "rotation"; s = A["samplers"][ch["sampler"]]; q = np.array(d.D[s["output"]], np.float32); q[:, :3] = q[:, :3] @ R.T.astype(np.float32); s["output"] = d.ajoute(q)
        d.purge(); d.ecrit(f)
    p = jeu + "/noeuds.json"; x = json.load(open(p, encoding="utf-8"))
    for k in ("GAU_034", "GAU_034_CADRE"):
        if k in x and "pivot_m" in x[k]: x[k]["pivot_m"] = (np.array(x[k]["pivot_m"]) + dep).tolist()
    open(p + ".neuf", "w", encoding="utf-8", newline="\n").write(json.dumps(x, ensure_ascii=False, indent=1)); os.replace(p + ".neuf", p)
    return float(np.linalg.norm(dep) * 1000), float(np.degrees(np.arccos(min(c, 1)))), rho


def axe_seul(jeu):
    """POR_013 garde son mouvement mais perd sa forme : il ne sert plus qu'a porter la bouche d'air avec la porte."""
    for f in sorted(glob.glob(jeu + "/model/TBM960_COCKPIT_LOD*.gltf")):
        d = gltf_ecrit.Doc(f); n = next((n for n in d.j["nodes"] if n["name"] == "POR_013"), None)
        if n and "mesh" in n: del n["mesh"]; d.purge(); d.ecrit(f)


def retire(jeu, garde=()):
    """La porte pilote est celle de l'avion (cabine.PORTE = "fuselage") : garniture POR_013 et tout ce qu'elle porte (bouton, levier, reperes, bouche d'air) quittent l'export du poste, modeles, animations et listes. Sans effet si la coque ne les livre plus. Rend les noms retires."""
    import json; parti = set()
    for f in sorted(glob.glob(jeu + "/model/TBM960_COCKPIT_LOD*.gltf")):
        d = gltf_ecrit.Doc(f); j = d.j; N = j["nodes"]; S = {i for i, n in enumerate(N) if n["name"].startswith(PARTENT) and n["name"] not in garde}; pile = list(S)
        while pile:
            for c in N[pile.pop()].get("children", []): assert N[c]["name"] not in garde; S.add(c); pile.append(c)
        if not S: continue
        noms = {N[i]["name"] for i in S}; parti |= noms
        for a in j.get("animations", []): a["channels"] = [c for c in a["channels"] if c["target"]["node"] not in S]
        j["animations"] = [a for a in j.get("animations", []) if a["channels"]]
        for a in j["animations"]:                              # un echantillon sans canal ne sert plus
            u = sorted({c["sampler"] for c in a["channels"]}); a["samplers"] = [a["samplers"][k] for k in u]
            for c in a["channels"]: c["sampler"] = u.index(c["sampler"])
        for i in range(len(N)):
            if "children" in N[i]: N[i]["children"] = [c for c in N[i]["children"] if c not in S] if i not in S else []
            if not N[i].get("children", 1): del N[i]["children"]
        d.retire_noeuds(noms); d.ecrit(f)
    f = jeu + "/noeuds.json"; K = json.load(open(f, encoding="utf-8")); part = lambda n: n.startswith(PARTENT) and not any(n == g or n.startswith(g + "_") for g in garde); parti |= {n for n in K if part(n)}
    if parti:
        for f in ("noeuds.json", "animations.json", "mouvements.json"):
            p = jeu + "/" + f
            if not os.path.exists(p): continue
            x = json.load(open(p, encoding="utf-8")); y = {k: v for k, v in x.items() if not part(k)} if isinstance(x, dict) else [v for v in x if not part(str(v.get("noeud", "")))]
            open(p + ".neuf", "w", encoding="utf-8", newline="\n").write(json.dumps(y, ensure_ascii=False, indent=1)); os.replace(p + ".neuf", p)
    return sorted(parti)


def suit(dossier):
    e = gltf_ecrit.Doc(MO.MODELES + lieux.MODELES_PORTE + "_LOD0.gltf"); _, _, t, q = courbe(e, "PORTE_PILOTE"); p0 = MO.positions(e)["PORTE_PILOTE"]; k = []
    for f in sorted(glob.glob(dossier + "/TBM960_COCKPIT_LOD*.gltf")):
        d = gltf_ecrit.Doc(f); r = courbe(d, "POR_013")
        if r is None: continue
        ecart = np.abs(MO.positions(d)["POR_013"] - p0).max(); assert ecart < .01, "axe de la garniture a %.3f pouce de celui de la porte" % ecart
        a, c, t1, q1 = r; ax = q1[-1][:3] / np.linalg.norm(q1[-1][:3]) * np.sign(q1[-1][3] or 1); ay = q[-1][:3] / np.linalg.norm(q[-1][:3]) * np.sign(q[-1][3] or 1); assert np.dot(ax, ay) > .9999, "la garniture ne tourne pas dans le sens de la porte"
        if len(t1) == len(t) and np.array_equal(t1, t) and np.array_equal(q1, q): k.append(os.path.basename(f)[-9:-5]); continue
        a["samplers"].append(dict(input=d.ajoute(t, bornes=True), output=d.ajoute(q), interpolation="LINEAR")); c["sampler"] = len(a["samplers"]) - 1; d.purge(); d.ecrit(f); k.append(os.path.basename(f)[-9:-5])
    return k


if __name__ == "__main__": print("garniture de porte sur la courbe de la porte :", suit(sys.argv[1]))

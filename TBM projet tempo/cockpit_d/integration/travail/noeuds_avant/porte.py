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


def retire(jeu):
    """La porte pilote est celle de l'avion (cabine.PORTE = "fuselage") : garniture POR_013 et tout ce qu'elle porte (bouton, levier, reperes, bouche d'air) quittent l'export du poste, modeles, animations et listes. Sans effet si la coque ne les livre plus. Rend les noms retires."""
    import json; parti = set()
    for f in sorted(glob.glob(jeu + "/model/TBM960_COCKPIT_LOD*.gltf")):
        d = gltf_ecrit.Doc(f); j = d.j; N = j["nodes"]; S = {i for i, n in enumerate(N) if n["name"].startswith(PARTENT)}; pile = list(S)
        while pile:
            for c in N[pile.pop()].get("children", []): S.add(c); pile.append(c)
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
    f = jeu + "/noeuds.json"; K = json.load(open(f, encoding="utf-8")); parti |= {n for n in K if n.startswith(PARTENT)}
    if parti:
        for f in ("noeuds.json", "animations.json", "mouvements.json"):
            p = jeu + "/" + f
            if not os.path.exists(p): continue
            x = json.load(open(p, encoding="utf-8")); y = {k: v for k, v in x.items() if not k.startswith(PARTENT)} if isinstance(x, dict) else [v for v in x if not str(v.get("noeud", "")).startswith(PARTENT)]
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

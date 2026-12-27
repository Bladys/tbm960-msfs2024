# -*- coding: utf-8 -*-
"""porte.py : la garniture neuve de la porte pilote (noeud POR_013 du poste) suit la porte du fuselage. L'export du socle lui donne une rotation reguliere ; la porte exterieure, elle, part apres la poignee, accelere, ralentit, puis attend le marchepied. On recopie donc la courbe de PORTE_PILOTE : au meme pour cent, les deux sont au meme angle.
python porte.py <dossier model>"""
import glob, os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path[:0] = [ICI, ICI + "/../../socle"]
import gltf_ecrit, morceaux as MO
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


def suit(dossier):
    e = gltf_ecrit.Doc(MO.MODELES + "TBM960_FUSELAGE_LOD0.gltf"); _, _, t, q = courbe(e, "PORTE_PILOTE"); p0 = MO.positions(e)["PORTE_PILOTE"]; k = []
    for f in sorted(glob.glob(dossier + "/TBM960_COCKPIT_LOD*.gltf")):
        d = gltf_ecrit.Doc(f); r = courbe(d, "POR_013")
        if r is None: continue
        ecart = np.abs(MO.positions(d)["POR_013"] - p0).max(); assert ecart < .01, "axe de la garniture a %.3f pouce de celui de la porte" % ecart
        a, c, t1, q1 = r; ax = q1[-1][:3] / np.linalg.norm(q1[-1][:3]) * np.sign(q1[-1][3] or 1); ay = q[-1][:3] / np.linalg.norm(q[-1][:3]) * np.sign(q[-1][3] or 1); assert np.dot(ax, ay) > .9999, "la garniture ne tourne pas dans le sens de la porte"
        if len(t1) == len(t) and np.array_equal(t1, t) and np.array_equal(q1, q): k.append(os.path.basename(f)[-9:-5]); continue
        a["samplers"].append(dict(input=d.ajoute(t, bornes=True), output=d.ajoute(q), interpolation="LINEAR")); c["sampler"] = len(a["samplers"]) - 1; d.purge(); d.ecrit(f); k.append(os.path.basename(f)[-9:-5])
    return k


if __name__ == "__main__": print("garniture de porte sur la courbe de la porte :", suit(sys.argv[1]))

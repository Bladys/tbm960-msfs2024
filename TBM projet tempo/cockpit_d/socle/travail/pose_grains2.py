import os,sys
sys.argv=[""]
src=open("travail/pose_grains.py",encoding="utf-8").read().split('R("jeu.py"')[0]; exec(src)
R("livraison.py", [("from atelier import *\n", "from atelier import *\nimport grains as GR\n")])
R("facettes_jeu.py", [("S = np.flatnonzero(P.mat == P.mats.index(nom))", "S = np.flatnonzero(np.isin(P.mat, [i for i, x in enumerate(P.mats) if x.split(\"__\")[0] == nom]))")])
R("croquis.py", [("M = P.j[\"materials\"][a]; nom = P.mats[a]; c =", "M = P.j[\"materials\"][a]; nom = P.mats[a].split(\"__\")[0]; c =")])
R("voir_jeu.py", [("n = m.name.split(\".\")[0]\n        if n.startswith(\"CKP_\") and n not in COMMUNES and os.path.exists(os.path.join(tex, n + \"_NORM.png\")): MA.texturee(m.name, tex) if m.name == n else None",
 "n = m.name.split(\".\")[0]; b = n.split(\"__\")[0]; e = next((x.get(\"extensions\", {}).get(\"ASOBO_material_detail_map\") for x in j[\"materials\"] if x[\"name\"] == n), None)\n        if n.startswith(\"CKP_\") and n not in COMMUNES and os.path.exists(os.path.join(tex, b + \"_NORM.png\")): MA.texturee(m.name, tex, (n.split(\"__\")[1], e[\"UVScale\"]) if e else None) if m.name == n else None")])

# -*- coding: utf-8 -*-
"""Projets de controle : modeles de niveau 0 ACTUELS du projet (copies) et textures de couleur, celles de la livree par-dessus celles du modele. Pour avion/src/verifier_accord_textures.py.
projet_controle.py [temoin] : temoin = memes modeles avec Noir_Integral."""
import json, os, shutil, sys
import avion as A
TEMOIN = sys.argv[1:] == ["temoin"]; D = A.TRAVAIL + ("/controle_noir" if TEMOIN else "/controle"); shutil.rmtree(D, ignore_errors=True); os.makedirs(D + "/model", exist_ok=True); os.makedirs(D + "/texture", exist_ok=True); S = "H:/TBM 980/TBM 960/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/liveries/Rays/Noir_Integral/texture/" if TEMOIN else A.RAC + "/sortie/Raystudio_N530VX/texture/"; ACTUELS = A.T + "/avion/projet/model"; B = A.T + "/avion/projet/texture/"; besoin = set(); nus = []
for m in A.MODULES:
    f = "%s_LOD0.gltf" % m; j = json.load(open(ACTUELS + "/" + f, encoding="utf-8")); shutil.copyfile(ACTUELS + "/" + f, D + "/model/" + f)
    for b in j["buffers"]: shutil.copyfile(ACTUELS + "/" + b["uri"], D + "/model/" + b["uri"])
    n = 0
    for i in j.get("images", []): u = os.path.basename(i["uri"].replace("\\", "/")); n += 1; besoin |= {u} if "_ALBD" in u else set()
    if n == 0: nus.append(m)
for u in sorted(besoin): s = S + u if os.path.exists(S + u) else B + u; shutil.copyfile(s, D + "/texture/" + u)
print(len(besoin), "textures de couleur, dont", sum(os.path.exists(S + u) for u in besoin), "de la livree ; modules sans image nommee :", nus)

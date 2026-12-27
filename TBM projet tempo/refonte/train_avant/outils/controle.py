# -*- coding: utf-8 -*-
"""Lance un outil d'examen de refonte/trains_helice sur MON modele de train, sans rien ecrire chez les autres.
python controle.py <dossier model de l'essai, ou "ancien" pour la 0.7.0> <outil.py> [arguments de l'outil]
Le train de l'essai et les autres modules de l'avion d'essai sont reunis par liens dans train_avant/controle/projet/model ; les sorties vont dans train_avant/controle/travail."""
import sys, os, runpy, shutil
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; MOI = T + "refonte/train_avant/controle/"; ORIG = T + "cockpit_d/integration/projet/model/"
src, outil = sys.argv[1], sys.argv[2]; D = MOI + ("projet_ancien/" if src == "ancien" else "projet/"); M = D + "model/"; os.makedirs(M, exist_ok=True); os.makedirs(MOI + "travail", exist_ok=True)
for f in os.listdir(ORIG):
    if f.endswith((".gltf", ".bin")) and not (f.startswith("TBM960_TRAIN_LOD") and src != "ancien") and not os.path.exists(M + f):
        try: os.link(ORIG + f, M + f)
        except OSError: shutil.copyfile(ORIG + f, M + f)
if src != "ancien":
    for f in os.listdir(src):
        if f.startswith("TBM960_TRAIN_LOD") and f.endswith((".gltf", ".bin")): shutil.copyfile(os.path.join(src, f), M + f)
sys.path[:0] = [T + "refonte/trains_helice", T + "pause_2412/retour_2512", T + "avion/src"]; sys.dont_write_bytecode = True
import scene; scene.P = D
import outils_rendu; outils_rendu.MOI = MOI; scene.ICI = outils_rendu.scene.ICI = MOI + "travail/"
import composantes; composantes.P = M
sys.argv = [outil] + sys.argv[3:]
if outil == "sommets_zone.py": s = open(T + "refonte/trains_helice/" + outil, encoding="utf-8").read().replace('T + "cockpit_d/integration/projet/model/TBM960_%s_LOD0.gltf"', '"%s" + "TBM960_%%s_LOD0.gltf"' % M); exec(compile(s, outil, "exec"), {"__name__": "__main__"})
else: runpy.run_path(T + "refonte/trains_helice/" + outil, run_name="__main__")

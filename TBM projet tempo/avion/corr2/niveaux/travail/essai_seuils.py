# essai du bloc des seuils sur une copie des xml : les gltf sont lus dans revue3/projet/model
import re, json, os, numpy as np, shutil
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"; M = S + "revue3/projet/model/"; T = S + "corr2/niveaux/travail/xml/"; os.makedirs(T, exist_ok=True)
for f, noms in (("exporter_moteur.py", ("MOTEUR", "CAPOT")), ("exporter_train.py", ("TRAIN",))):
    t = open(S + "corr2/niveaux/src/" + f, encoding="utf-8").read(); compile(t, f, "exec"); i = t.index("COURBE = "); j = t.index("write(tx)", i) + 9; exec(t[i:j])
    for n in noms:
        shutil.copy(M + "TBM960_%s.xml" % n, T)
        for g in os.listdir(M):
            if g.startswith("TBM960_%s_LOD" % n) and g.endswith(".gltf"): shutil.copy(M + g, T)
        releve_seuils(T + "TBM960_%s.xml" % n); print([l.strip() for l in open(T + "TBM960_%s.xml" % n, encoding="utf-8") if "minSize" in l])

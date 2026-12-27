# vues de la VRAIE aile droite (miroir du projet, étiquettes comprises) avec le côté droit du fuselage : droite.py <blend> <dossier> liste="nom:x:h|b:dy:a:dx,dy,da:large;..." ; x > 0 = distance au plan de symétrie, dx > 0 = vers le bout d'aile droite
import sys, os
CO = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path.insert(0, CO); sys.argv.append("cote=d")
import voir, bpy, numpy as np, miroir as MI
import cotes_aile as G
from mathutils import Matrix
voir.pose(voir.ETAT); bpy.context.view_layer.update(); pire = 0; ne = 0
for o in voir.PIECES:
    if o.hide_render: continue
    if o.data.users > 1: o.data = o.data.copy()
    o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4); e = o.get("atlas", "") == "E"; ne += e; pire = max(pire, MI.maillage(o.data, e)); voir.REPOS[o.name] = Matrix.Identity(4)
print("etiquettes retournées", ne, "normales à l'envers", round(pire, 4)); voir.pose = lambda *a, **k: None
for t in voir.Q["liste"].split(";"):
    n, x, f, dy, a, d, l = t.split(":"); x, a = float(x), float(a); y = float(np.asarray((G.y_haut if f == "h" else G.y_bas)(np.array([x]), np.array([a]))).ravel()[0]); d = [float(q) for q in d.split(",")]
    voir.vue(n, (-x, y + float(dy), a), [-d[0], d[1], d[2]], float(l))

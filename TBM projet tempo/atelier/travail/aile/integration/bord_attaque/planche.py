# plusieurs vues libres en un seul lancement : planche.py <blend> <dossier> liste="nom:x:h|b|y:dy:a:dx,dy,da:large;..." ; y pris sur la peau (h ou b) + dy
import sys, os
CO = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path.insert(0, CO)
import voir, numpy as np
import cotes_aile as G
for t in voir.Q["liste"].split(";"):
    n, x, f, dy, a, d, l = t.split(":"); x, a = float(x), float(a); y = float(np.asarray((G.y_haut if f == "h" else G.y_bas)(np.array([x]), np.array([a]))).ravel()[0]) if f in "hb" else 0.0
    voir.vue(n, (x, y + float(dy), a), [float(q) for q in d.split(",")], float(l))

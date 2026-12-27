# complete les y manquants des points (peau d'extrados)
import sys, json; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import cotes_aile as G
f = sys.argv[1]; D = json.load(open(f))
for p in D["points"]:
    if p[1][1] in (None, "h"): p[1][1] = float(G.y_haut(abs(p[1][0]), p[1][2]))
    elif p[1][1] == "b": p[1][1] = float(G.y_bas(abs(p[1][0]), p[1][2]))
json.dump(D, open(f, "w"))

import sys; sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, json, numpy as np, cotes_aile as G
C = json.load(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/cams_crit.json"))
for cam in ("dga2", "a980"):
    c = C[cam]; R = np.array(c["R"], float); pos = np.array(c["pos"], float).ravel(); P = np.array([(x, float(G.y_haut(np.array([x]), np.array([a]))[0]), a) for x in (169., 178., 187.) for a in (-134.5, -143., -152.)])
    q = (P - pos) @ R.T; print(cam, [(round(c["cx"] + c["f"] * a / z), round(c["cy"] + c["f"] * b / z)) for a, b, z in q], (c["w"], c["h"]), c["image"].split("/")[-1])

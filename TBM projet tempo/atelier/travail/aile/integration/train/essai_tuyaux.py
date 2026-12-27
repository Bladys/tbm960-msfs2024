import sys; W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "commun", W + "aile"]
import chemin, file_attente, bpy, numpy as np, mouv_aile_jambe as MJ
from formes import balaye, coude
d = MJ.T_TUYAU_V; A = MJ.TUYAU_V + d * .56
P1 = [A + d * .3, (45.45, -16.86, -165.70), (44.7, -17.26, -166.50), (41.0, -17.8, -166.78), (35.9, -18.4, -167.0)]
P2 = [(35.9, -19.7, -167.02), (41.0, -19.75, -166.82), (44.2, -19.35, -166.55), (45.3, -18.6, -166.35), (47.4, -18.1, -166.30), (52.3, -17.95, -166.10), (52.3, -15.6, -166.10), (52.3, -15.35, -165.4), (52.3, -15.0, -164.2), (54.6, -14.75, -164.2), (60.9, -14.2, -164.2), (69.6, -13.5, -164.2), (71.9, -13.4, -164.9), (72.2, -13.6, -165.6), (72.2, -14.6, -165.72)]
def tri(q): return sum(len(f) - 2 for f in getattr(q, "F", getattr(q, "f", [])))

for pas, n in ((30, 8), (30, 9), (30, 10), (22, 9), (18, 9), (18, 10), (15, 10)):
    a, b = coude(P1, .6, pas), coude(P2, .5, pas); print(pas, n, "points", len(a), len(b), "triangles", 2 * n * (len(a) + len(b) - 2) + 4 * (n - 2))

import sys; sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, json, numpy as np, pieces_aile_equipement as E, cotes_aile as G
C = json.load(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/cams_crit.json"))
c = C["hegm"]; R = np.array(c["R"], float); print("cles", list(c), "R", R.shape)
def projette(P):
    P = np.asarray(P, float).reshape(-1, 3); pos = np.array(c["pos"], float).ravel(); best = []
    for nom, q in (("R(P-pos)", (P - pos) @ R.T), ("Rt(P-pos)", (P - pos) @ R)):
        for s in (1, -1): z = q[:, 2] * s; best.append((nom, s, c["cx"] + c["f"] * q[:, 0] / z, c["cy"] - c["f"] * q[:, 1] / z, z))
    return best
C_ = E.contour_mastic(); P = E.PEAU.point(C_); k = (P[:, 0] > 178) & (P[:, 2] < -138) & (P[:, 2] > -150)
for b in projette(P[k]):
    if (b[4] > 0).all() and (np.abs(b[2] - 4100) < 1500).any(): print(b[0], b[1]); [print("  x %.2f y %.2f a %.2f -> px %.0f %.0f" % (*p, u, v)) for p, u, v in list(zip(P[k], b[2], b[3]))[::2]]

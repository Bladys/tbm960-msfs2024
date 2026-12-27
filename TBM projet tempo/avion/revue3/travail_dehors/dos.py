# le long du trait magenta : quelle face de dos est devant, a quelle profondeur, et que voit-on derriere dans le jeu
import sys; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_dehors")
from rast import *
S = [o for o in charge(("TBM960_FUSELAGE_LOD0",)) if o["nom"] == "FUSELAGE_MESH" and o["mat"] in ("TBM960_EMPENNAGE", "TBM960_FUSELAGE_AR")]
for cote in (1, -1):
    for a in (-318, -322, -326, -330, -334, -338, -342):
        for y in np.arange(28.6, 29.5, .1):
            h = []
            for o in S:
                t = o["v"][o["idx"]]; m = (t[:, :, 2].min(1) <= a) & (t[:, :, 2].max(1) >= a) & (t[:, :, 1].min(1) <= y) & (t[:, :, 1].max(1) >= y) & (t[:, :, 0].mean(1) * cote > 0)
                for q in t[m]:
                    A, B, C = q[:, [1, 2]]; M_ = np.array([B - A, C - A]).T
                    if abs(np.linalg.det(M_)) < 1e-12: continue
                    s = np.linalg.solve(M_, np.array([y, a]) - A)
                    if s.min() < -1e-6 or s.sum() > 1 + 1e-6: continue
                    x = q[0, 0] + s[0] * (q[1, 0] - q[0, 0]) + s[1] * (q[2, 0] - q[0, 0]); f = np.cross(q[1] - q[0], q[2] - q[0]); h.append((round(float(x), 3), "face" if f[0] * cote > 0 else "DOS", o["mat"][7:]))
            h.sort(key=lambda r: -r[0] * cote)
            if h and h[0][1] == "DOS": print("cote", cote, "a %.0f y %.1f" % (a, y), h[:4])

import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_gauche")
from ras import *
S = Scene(); C = {}
def pt(y, a, livree="texture", d=(1, 0, 0)):
    k = (round(a / 40), livree)
    if k not in C: C[k] = vue(S, (0, 5, k[0] * 40), (1, 0, 0), 60, 1500, 1.0, livree=livree, eclaire=False)
    r = C[k]; X = int(round((( -(a - r["c"][2]))) * r["e"] + r["W"] / 2)); Y = int(round((r["c"][1] - y) * r["e"] + r["H"] / 2)); s = slice(max(Y - 3, 0), Y + 4), slice(max(X - 3, 0), X + 4); ti = r["ti"][Y, X]
    if ti < 0: return "vide"
    al, om = np.median(r["alb"][s].reshape(-1, 3), 0), np.median(r["orm"][s].reshape(-1, 3), 0); return "%-26s %-20s albd %3d %3d %3d  ao %3d rug %3d met %3d" % (S.noms[S.pid[ti]], S.tex[S.mat[ti]][6].replace("TBM960_", ""), *al, *om)
for t, L in (("capot / peau : argent", [(12, -72.0), (12, -75.0)]), ("capot / peau : rouge", [(-9.5, -72.0), (-9.3, -75.0)]), ("capot / peau : noir", [(-15, -72.0), (-15, -75.0)]), ("capot / peau : trainee claire", [(3.0, -72.0), (2.0, -75.0)]),
             ("coffre / peau : argent", [(10, -77.5), (10, -75.0)]), ("coffre / peau : noir", [(-12.5, -85), (-16, -85)]), ("porte pilote / peau : argent", [(6, -117.5), (6, -111)]), ("porte pilote / peau : rouge", [(-1.5, -119), (-2.5, -112)]), ("porte pilote / peau : noir", [(-11, -122), (-13, -116)]),
             ("AV / AR : argent", [(8, -146.0), (8.5, -150.0)]), ("AV / AR : rouge", [(4, -146.0), (4, -150.0)]), ("AV / AR : noir", [(-6, -146.0), (-6, -150.0)]), ("porte cabine / peau : argent", [(26, -197), (26, -191)]), ("porte cabine / peau : rouge", [(10, -197), (10, -191)]), ("porte cabine / peau : noir", [(0, -197), (-1, -191)]),
             ("porte / peau AR : noir", [(5, -240), (5, -245)]), ("porte / peau AR : clair", [(16.5, -240.5), (16.5, -245)]), ("karman / peau : noir", [(-13.5, -165), (-7, -165)]), ("karman ar / porte : noir", [(-15, -215), (-6, -215)]), ("peau AR / derive : argent", [(27.0, -312), (33.0, -322)]), ("peau AR / arete dorsale", [(29.0, -262), (34.2, -262)])):
    for liv in ("texture", "texture.BLANC_NEUTRE"):
        print(t if liv == "texture" else "   (blanc)")
        for y, a in L: print("      y %6.1f a %7.1f  %s" % (y, a, pt(y, a, liv)), flush=True)

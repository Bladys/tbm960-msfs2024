import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_gauche")
from ras import *
S = Scene(("FUSELAGE",)); pied = lambda a: np.interp(-a, [250, 255, 264, 270, 276, 285, 302, 324, 341, 362, 380], [33.02, 32.87, 32.55, 32.32, 32.05, 31.45, 30.3, 28.9, 27.9, 26.6, 26.0])
r = vue(S, (0, 30, -300), (0, 1, 0), 110, 2750, .12, haut=(1, 0, 0), eclaire=False); print("e", r["e"], "x", r["x"], "y", r["y"])
M = S.mat[np.maximum(r["ti"], 0)]; Z = r["z"] + 30; nom = np.array([S.tex[k][6] for k in range(len(S.mats))]); N = nom[M]; N[r["ti"] < 0] = "vide"
for a in (-252, -255, -260, -264, -267, -270, -273, -276, -280, -285, -290, -295, -299, -302, -304, -306, -308, -311, -315, -320, -324, -330, -335, -340, -343):
    col = int(round((( (a + 300) * r["x"][2]) * r["e"]) + r["W"] / 2)); s = N[:, col]; h = r["H"]; x = (h / 2 - np.arange(h) - .5) / r["e"] * r["y"][0]
    g = x > 0; i = np.nonzero(g & (s == "TBM960_FUSELAGE_AR"))[0]
    if not len(i): print(a, "rien", set(s)); continue
    j = i[np.argmin(x[i])]; alb = r["alb"][:, col]; blanc = i[(alb[i].min(1) > 215)]; xb = x[blanc].min() if len(blanc) else np.nan
    voisin = [t for t in dict.fromkeys(s[g & (x < x[j])][::-1])]
    print("a %5.0f  joint : x %.2f y %.2f | pied du code %.2f (ecart %.2f) | blanc a partir de x %.2f | plus pres de l'axe : %s" % (a, x[j], Z[j, col], pied(a), Z[j, col] - pied(a), xb, voisin))

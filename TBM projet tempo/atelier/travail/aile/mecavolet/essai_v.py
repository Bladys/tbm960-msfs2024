import sys; sys.dont_write_bytecode = True; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile")
import numpy as np, cotes_aile as G, mouv_aile_mecavolet as V
for k in "IE":
    r = G.RAILS[k]; p = r.sht(G.pivot(r)); a = r.sht(G.arbre(r)); e = r.sht(G.ecrou(r, 0)); u = (e - p)[:2]; u /= np.linalg.norm(u); n = np.array([-u[1], u[0]]); d = (a - p)[:2]
    print(k, "pivot", p.round(2), "arbre", a.round(2), "ecrou", e.round(2), "arbre local", round(d @ u, 2), round(d @ n, 2), "pas", G.PAS_VIS, "arbre H", G.arbre(r).round(3))
for i, (p, q) in enumerate(G.BIELLES):
    r = G.RAIL_I if i < 2 else G.RAIL_E; print(i, [r.sht(z).round(1).tolist() for z in (p, q)], "longueur mm", round(float(np.linalg.norm(np.array(q) - p)) * 25.4, 1))
r = G.RAIL_I; A = G.arbre(r)
for t in (-45, -40, -30): P = r.pt(-215, 425, t); print("t", t, "H", P.round(2))
print("sortie", G.SORTIE_FUSELAGE, "U", G.U_VOLET.round(4), "ferrures", G.FERRURES_LOGEMENT)
for x in G.FERRURES_LOGEMENT:
    i = max(j for j in range(5) if G.BIELLES[j][0][0] <= x + .01); p, q = map(np.array, G.BIELLES[i]); f = (x - p[0]) / (q[0] - p[0]); P = p + f * (q - p); print("ferrure x", x, "axe", P.round(2), "longeron ar a", round(float(G.LONGERON_AR(x)), 2) if hasattr(G, "LONGERON_AR") else None, "peau haut", round(float(G.y_haut(x, P[2])), 2), "bas", round(float(G.y_bas(x, P[2])), 2))

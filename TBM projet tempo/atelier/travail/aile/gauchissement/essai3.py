import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import numpy as np, cotes_aile as G, mouv_aile_gauchissement as K
np.set_printoptions(precision=2, suppress=True); MM = 1 / 25.4
E = G.AILERON_E; U = G.U_VOLET
ar = -K._av; ha = K._ha; ax = K.AX_AIL
X = np.array([0, 0, -1.0]); X = X - (X @ U) * U; X /= np.linalg.norm(X); Y = np.cross(U, X)
print("MB: X", X, "Y", Y, "Z", U)
MB = lambda x, y, z: E + (x * X + y * Y + z * U) * MM
ME = lambda x, y, z: E + (x * ar + y * ha + z * ax) * MM
inv = lambda P, A, B, C: np.array([(P - E) @ A, (P - E) @ B, (P - E) @ C]) * 25.4
print("peau basse (mm) sous l'axe dans le repere du bras :")
for x in (20, 10, 0, -10, -30, -60, -90, -120, -150, -160):
    r = []
    for z in (-6, 0, 5, 12, 20):
        P = MB(x, 0, z); r.append((float(G.y_bas(P[0], P[2])) - P[1]) * 25.4)
    h = [(float(G.y_haut(MB(x, 0, z)[0], MB(x, 0, z)[2])) - MB(x, 0, z)[1]) * 25.4 for z in (-6, 12)]
    print("  X %5d" % x, "bas", np.array(r), "haut", np.array(h), "a %.2f" % MB(x, 0, 0)[2])
print("HB0 dans MB", inv(K.HB0, X, Y, U), "ME", inv(K.HB0, ar, ha, ax)); print("A0 dans MB", inv(K.E0["A"], X, Y, U))
for v in (-20, 15):
    b = K.chaine_bout(v); print(v, "H", inv(b["H"], X, Y, U), "A", inv(b["A"], X, Y, U))
print("palier int au-dessus de la peau : %.1f mm" % ((G.AILERON_I[1] - float(G.y_bas(G.AILERON_I[0], G.AILERON_I[2]))) * 25.4), " axe a x 220 : %.1f" % ((G.axe_aileron(220.0)[1] - float(G.y_bas(220.0, G.axe_aileron(220.0)[2]))) * 25.4), " a 238.5 : %.1f" % ((G.axe_aileron(238.5)[1] - float(G.y_bas(238.5, G.axe_aileron(238.5)[2]))) * 25.4))
# commande : brins
O = K.O_CMD
print("O_CMD", O, "D", K.D_TAMB, "U", K._U, "V", K._V, "W", K._W)
print("tambour E dans le repere de la commande (u, v, z mm):", K.vers_cmd(K.D_TAMB))
for x in (160.5, 168.1, 175, 184, 196.9, 201, 208, 219.5, 231):
    a = float(G.LONGERON_AR(x)) - 18 * MM; P = np.array([x, 0, a]); u = K.vers_cmd(np.array([x, O[1], a]))
    yb, yh = float(G.y_bas(x, a)), float(G.y_haut(x, a)); q0, q1 = K.vers_cmd(np.array([x, yb, a])), K.vers_cmd(np.array([x, yh, a])); print("  x %.1f : y %.2f a %.2f ; u %.0f ; v de %.0f a %.0f" % (x, yb, yh, u[0], q0[1], q1[1]))
print("bielles volet : RAIL_E arbre", G.arbre(G.RAIL_E), "palier3", G.PALIERS[2], "R", G.R_BIELLE)
for x in (150, 160, 168.1, 180, 190, 196.9): P = G.ligne_bielles(float(x)); print("  bielle x", x, P, "cmd", K.vers_cmd(P))
print("paroi E : trou", G.RAIL_E.pt(-78, 252, 26.6))
for s in (-190, -160, -130, -100, -70, -40, -10, 20):
    P = G.RAIL_E.pt(s, 300, 27); yh, yb = float(G.y_haut(P[0], P[2])), float(G.y_bas(P[0], P[2])); print("  s", s, "a %.2f" % P[2], "h peau haute %.0f basse %.0f" % (G.RAIL_E.sht(np.array([P[0], yh, P[2]]))[1], G.RAIL_E.sht(np.array([P[0], yb, P[2]]))[1]))

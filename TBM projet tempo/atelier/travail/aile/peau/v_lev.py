import sys; sys.dont_write_bytecode = True; sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"]
import numpy as np, pieces_aile_peau as P, cotes_aile as G
np.set_printoptions(suppress=True, precision=3, linewidth=180)
t, A = P.rangs_logement(); C, D = P.coupe_logement(t, A); a0 = G.LEVRE(C[:, 0, 0]); print("bord jaune - levre", np.round(C[:, 0, 2] - a0, 3)); print("LEVRE", G.LEVRE(np.array([45.13, 41.82, 45.0, 46.0])), "EPL", P.EPL)
m = .5 * (C[:-1, 0] + C[1:, 0]); print("milieu des mailles : a - levre", np.round(m[:, 2] - G.LEVRE(m[:, 0]), 3)); print("profondeur du bord jaune sous l'extrados", np.round(G.y_haut(C[:, 0, 0], C[:, 0, 2]) - C[:, 0, 1], 3)[:12])
a1 = P.plan_a(P.FIXE_I, G.LEVRE_B); print("a1", a1, "bord_carenage", np.round(np.array(P.bord_carenage("I", a1 - .02, a1 - 2.8, P.FIXE_I[1], 6)), 2).tolist(), "bord_plan", np.round(np.array(P.bord_plan_t((P.FIXE_I[0], P.FIXE_I[1] - 1.0), a1 - 2.8, a1 - .02)), 2).tolist())
print("contour", G.PEAU)

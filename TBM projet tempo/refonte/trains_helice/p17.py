from pbr import *
S = charge_pbr(["TABLETTE"], dict(TABLETTE=dict(TAB_PORTE=5.33))); E = [s for s in S if s["noeud"] == "TBM960_ECRAN_T"]; V = np.concatenate([s["V"] for s in E]); N = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]).sum(0); N /= np.linalg.norm(N); c = V.reshape(-1, 3).mean(0); r = np.cross(N, (0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, N)
C = np.concatenate([s["V"] for s in S if s["noeud"] == "TAB_CORPS"]).reshape(-1, 3); a = (C - c) @ np.stack([r, u, N], 1); print("tablette, dans son plan : largeur %.0f hauteur %.0f epaisseur %.1f mm" % tuple(1e3 * np.ptp(a, axis=0)))
# coin du dos le plus haut a droite dans la vue de dos
k = a[:, 0] * -1 + a[:, 1]; q = C[np.argmax(k)]
for s in S:
    if s["noeud"] == "TBM960_ECRAN_T": s["fac"] = np.array((.02, .03, .06, 1)); s["fm"] = 0.; s["fr"] = .08
im, Q, mc, ma, F = rp(S, regarde(q - N * .10 + r * .02 - u * .01, q + r * .012 - u * .012, .22), 1200, 950, MOI + "p17_tablette_coin.png", soleil=tuple(-N + np.array((.0, .8, 0))))
from outils_rendu import *
im, Q, mc, ma, F = rp(S, regarde(c - N * .16 + u * .05, c - N * .02 + u * .02, .42), 1200, 950, MOI + "p17_tablette_dos_pres.png", soleil=tuple(-N + np.array((.3, .8, 0)))); moyennes(Q, mc, ma, F, .004)

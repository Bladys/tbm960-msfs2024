from pbr import *
T1 = dict(TABLETTE=dict(TAB_PORTE=5.33, TAB_CORPS=3.33, TAB_GRIFFES=3.33))
for nom, t in (("pose", dict(TABLETTE=dict(TAB_PORTE=5.33))), ("fin", T1)):
    S = charge_pbr(["TABLETTE"], t); 
    for n in ("TAB_CORPS", "TBM960_ECRAN_T", "TAB_SUPPORT", "TAB_GRIFFES"): v = np.concatenate([s["V"].reshape(-1, 3) for s in S if s["noeud"] == n]); print(nom, n, v.min(0).round(3), v.max(0).round(3))
S = charge_pbr(["TABLETTE"], dict(TABLETTE=dict(TAB_PORTE=5.33))); E = [s for s in S if s["noeud"] == "TBM960_ECRAN_T"]; V = np.concatenate([s["V"] for s in E]); N = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]).sum(0); N /= np.linalg.norm(N); c = V.reshape(-1, 3).mean(0); print("ecran centre", c.round(3), "normale", N.round(2))
r = np.cross(N, (0, 1, 0)); r /= np.linalg.norm(r)
for s in S:
    if s["noeud"] == "TBM960_ECRAN_T": s["fac"] = np.array((.02, .03, .06, 1)); s["fm"] = 0.; s["fr"] = .08
im, Q, mc, ma, F = rp(S, regarde(c + N * .55 + r * .12 + np.array((0, .10, 0)), c, .27), 1200, 950, MOI + "p09_tablette_face.png", soleil=tuple(N + np.array((.2, .8, .3)))); moyennes(Q, mc, ma, F, .004)
im, Q, mc, ma, F = rp(S, regarde(c + N * .12 + r * .36 + np.array((0, .16, 0)), c + r * .02 - N * .02, .32), 1200, 950, MOI + "p09_tablette_cote.png", soleil=tuple(N + r + np.array((.0, .8, 0)))); moyennes(Q, mc, ma, F, .004)
im, Q, mc, ma, F = rp(S, regarde(c - N * .45 + r * .15 + np.array((0, .12, 0)), c - N * .05, .30), 1200, 950, MOI + "p09_tablette_dos.png", soleil=tuple(-N + np.array((.0, .8, 0)))); moyennes(Q, mc, ma, F, .004)

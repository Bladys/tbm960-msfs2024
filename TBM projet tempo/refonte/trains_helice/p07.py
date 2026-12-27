from pbr import *
S = charge_pbr(["CALES_AVANT"]); V = np.concatenate([s["V"].reshape(-1, 3) for s in S]); print("boite avant", V.min(0).round(3), V.max(0).round(3), {(s["mat"], len(s["V"])) for s in S})
im, Q, mc, ma, F = rp(S, regarde((.75, .55, .75), (0., .05, 0.), .30), 1200, 900, MOI + "p07_cales_ensemble.png", soleil=(.6, .8, .5)); moyennes(Q, mc, ma, F, .004)
c = np.array((.0, .07, .19)); im, Q, mc, ma, F = rp(S, regarde((.42, .30, .62), c, .24), 1200, 900, MOI + "p07_cale_pres.png", soleil=(.6, .8, .5)); moyennes(Q, mc, ma, F, .004)

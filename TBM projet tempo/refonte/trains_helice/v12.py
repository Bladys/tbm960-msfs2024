from outils_rendu import *
for t, n in ((.95, "a"), (1.10, "b")):
    P = dict(TRAIN_GAUCHE=dict(AMORTISSEUR_PRINCIPAL_G=t), AILE_GAUCHE={}, FUSELAGE={})
    S = net(charge(["AILE_GAUCHE", "TRAIN_GAUCHE"], P))
    for s in S:
        if s["noeud"].startswith("PORTE_JAMBE_G"): s["im"] = None; s["fac"] = np.array((.1, .55, .15, 1))
        if s["noeud"].startswith("COULISSE_G") and "VOILURE" in s["mat"]: s["im"] = None; s["fac"] = np.array((.7, .12, .1, 1))
    im, Q, X = rend(S, regarde((3.75, -.62, -2.75), (2.10, -.78, -4.10), .30), 1200, 900, MOI + "travail/v12_%s.png" % n, soleil=(.8, .7, .5))
    V = np.concatenate([s["V"].reshape(-1, 3) for s in S if s["noeud"].startswith("PORTE_JAMBE_G")]); W = np.concatenate([s["V"].reshape(-1, 3) for s in S if s["noeud"].startswith("COULISSE_G") and "VOILURE" in s["mat"]]); R = np.concatenate([s["V"].reshape(-1, 3) for s in S if s["noeud"].startswith("ROUE_G")])
    print(t, "porte de jambe bas y", V[:, 1].min().round(3), " porte basse y", W[:, 1].min().round(3), W[:, 1].max().round(3), " pneu bas", R[:, 1].min().round(3), "x porte jambe", V[V[:, 1] < V[:, 1].min() + .02][:, 0].min().round(3), "x porte basse", W[W[:, 1] < W[:, 1].min() + .02][:, 0].min().round(3), W[:, 0].max().round(3))

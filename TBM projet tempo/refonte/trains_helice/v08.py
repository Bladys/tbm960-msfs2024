from gros_plan import *
S = net(charge(["TRAIN"], FERME))
(im, Q, X), C, u = gros_plan(S, (-.137, -.362, -1.945), .22, .30, "travail/v08_a.png", rayon=.12); noms(C, Q, .02)
(im, Q, X), C, u = gros_plan(S, (-.137, -.362, -1.945), .22, .30, "travail/v08_b.png", rayon=.12, u=np.array((.3, .85, .4)) / np.linalg.norm((.3, .85, .4)))
from tubes import *
L, n0 = charge_comp(["TRAIN"]); V = Voisins(L)
for k, c in enumerate(L):
    m = c["V"].mean(0)
    if len(c["T"]) in (68, 63, 97) and np.linalg.norm(m - np.array((-.125, -.363, -1.96))) < .05:
        d = V.V if hasattr(V, "V") else None
        # distance mini de cette piece a chaque autre piece
        r = []
        for q, e in enumerate(L):
            if q == k: continue
            if (np.maximum(e["V"].min(0), c["V"].min(0)) - np.minimum(e["V"].max(0), c["V"].max(0))).max() > .006: continue
            dm = min(float(pt_tri(p[None], e["V"][e["T"]]).min()) for p in c["V"][:: max(1, len(c["V"]) // 60)]); r.append((dm, e["noeud"], len(e["T"])))
        print(len(c["T"]), m.round(3), sorted(r)[:5])

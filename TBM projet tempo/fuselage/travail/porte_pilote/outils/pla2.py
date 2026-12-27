from pts25 import *
d = Q.placard_limites(); V = d["p"].v.reshape(-1, 6, 3); print(V.shape)
for i in range(0, len(V), 2): print(np.round(V[i][[5, 4, 3]], 2).tolist(), "w,d", [tuple(np.round(REL(p[None])[[4, 2], 0], 2)) for p in V[i][[5, 4, 3]]], "t980", [tuple(np.round(p980(p[None])[0], 0)) for p in V[i][[5, 4, 3]]], "hls", [tuple(np.round(ph3(p[None])[0], 0)) for p in V[i][[5, 4, 3]]], "330", [tuple(np.round(N3.p330(p[None])[0], 0)) for p in V[i][[5, 4, 3]]])
for d in Q.DECORS: print(d["nom"], np.round(d["o"], 2), np.round(d["n"], 3), np.round(d["x"], 3), d["l"], d["h"])

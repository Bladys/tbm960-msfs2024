import pickle, numpy as np
G = pickle.load(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/sources.pkl", "rb"))
for n in ("TIGE_G", "TIGE_D", "TIRANT_G", "TIRANT_D", "CROCHET_TIRANT_G", "FERRURE_TIRANT_G"):
    g = G[n]; t = np.asarray(g["tid"]); print(n, "source", len(g["tri"]), "triangles ; par tube", {int(k): int((t == k).sum()) for k in np.unique(t)}, "finitions", {f: g["fin"].count(f) for f in set(g["fin"])})

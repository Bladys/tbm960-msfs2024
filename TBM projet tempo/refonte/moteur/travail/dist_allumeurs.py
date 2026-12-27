import pickle, numpy as np
G = pickle.load(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/sources.pkl", "rb")); N = {t["no"]: t for n in G for t in G[n]["tubes"]}
for a, b in ((37, 95), (39, 94)): p, q = N[a]["P"][-1], N[b]["P"][0]; print(a, b, p + [0, 0, 0], q, "distance %.2f in" % np.linalg.norm(p - q))
for n, c in ((184, (7.09, 4.55, 65.3)), (187, (7.09, 4.55, 66.0)), (190, (7.09, 4.55, 66.8)), (193, (7.09, 4.55, 67.5))): p = N[n]["P"][-1]; print(n, "borne la plus proche %.2f in" % min(np.linalg.norm(p - np.array([7.09, 4.55, -3.85 - s])) for s in (65.3, 66.0, 66.8, 67.5)), "borne prevue %.2f" % np.linalg.norm(p - np.array([c[0], c[1], -3.85 - c[2]])))

import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import pickle
from scipy.spatial import cKDTree
G = pickle.load(open(TR + "sources.pkl", "rb")); A = pickle.load(open(TR + "absents.pkl", "rb"))["absent"]; t = G["TUBES_PRELEVEMENT"]["tri"]; m = A["TUBES_PRELEVEMENT"]; c = t.mean(1); q = m & (c[:, 0] > 17.5) & (c[:, 1] > 1) & (c[:, 1] < 5.6) & (-c[:, 2] - 3.85 > 50.4) & (-c[:, 2] - 3.85 < 58.4); X = c[q] * IN; print("faces du venturi", q.sum(), "aire %.0f in2" % (np.linalg.norm(np.cross(t[q, 1] - t[q, 0], t[q, 2] - t[q, 0]), axis=1).sum() / 2))
for lod in range(5):
    S = charge(["MOTEUR"], {}, niveau=lod); d = np.full(len(X), 9.)
    for s in S:
        v = s["V"]; g = cKDTree(np.concatenate([v.reshape(-1, 3), v.mean(1), (v[:, 0] + v[:, 1]) / 2, (v[:, 1] + v[:, 2]) / 2, (v[:, 0] + v[:, 2]) / 2])); d = np.minimum(d, g.query(X)[0])
    print("LOD%d : distance du venturi a la surface la plus proche : mediane %.2f in, part a moins de 0,15 in : %.0f %%" % (lod, np.median(d) / IN, 100 * (d < .15 * IN).mean()))

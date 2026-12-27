import time, sys; t = time.time(); sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512")
from scene import *
S = charge(); print(sum(len(s["V"]) for s in S), "triangles", round(time.time() - t, 1), "s")
allv = np.concatenate([s["V"].reshape(-1, 3) for s in S]); print(allv.min(0), allv.max(0))
K = regarde((11.5, 0.6, -5.2), (0, 0.2, -5.2), .42); im, Q, X = rend(S, K, 1600, 720, ICI + "profil_ouvert.png"); print(round(time.time() - t, 1), "s"); noms(S, Q, .002)

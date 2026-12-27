# piece.py vue px,py px,py ... : nom et position de la piece vue au pixel
import sys, os, numpy as np
D = os.path.dirname(os.path.abspath(__file__))
z = np.load(D + "/" + sys.argv[1] + ".npz", allow_pickle=True)
for q in sys.argv[2:]:
    x, y = map(int, q.split(",")); i, j = y // int(z["pas"]), x // int(z["pas"]); k = z["ident"][i, j]; print(q, z["noms"][k] if k >= 0 else "rien", np.round(z["pos"][i, j], 2).tolist())

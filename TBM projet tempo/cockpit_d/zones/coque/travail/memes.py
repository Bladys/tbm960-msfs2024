"""memes.py a b : deux exports : memes nappes, memes faces ? et quelles nappes ont bouge"""
import sys, json, numpy as np
a, b = (np.load(f) for f in sys.argv[1:3]); A, B = (json.loads(bytes(x["info"]).decode()) for x in (a, b)); print("nappes", len(A), len(B), "memes noms", [(x["noeud"], x["ile"], x["sym"]) for x in A] == [(x["noeud"], x["ile"], x["sym"]) for x in B], "memes cles", set(a.files) == set(b.files))
for k in a.files:
    if k == "info": continue
    x, y = a[k], b[k]; n = A[int(k.split("_")[0])]
    if x.shape != y.shape: print("AUTRE TAILLE", k, n["noeud"], n["ile"], x.shape, y.shape)
    elif np.abs(x.astype(float) - y).max(initial=0) > 1e-5: print("bouge", k, n["noeud"], n["ile"], "%.2f mm" % (np.abs(x.astype(float) - y).max() * 25.4))

import sys; sys.dont_write_bytecode = True
from atelier import *
sys.path.insert(0, MOI + "essais"); import neuf1 as N
def px(vue, q, x): o, d = rayon(vue, np.array(q, float)); k = (x - o[0]) / d[0]; p = o + k * d; return p[1:].round(2).tolist()
# axe du dernier manchon et bout arriere : milieu des deux bords, dans chaque vue
S = {"874": [((477, 1204), (505, 1178)), ((512, 1232), (541, 1206))], "876": [((440, 1300), (468, 1276)), ((474, 1328), (500, 1306))], "877": [((190, 1345), (215, 1326)), ((219, 1378), (245, 1350))]}
for x in (20.0, 20.3):
    for v, L in S.items(): print(x, v, [px(v, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), x) for a, b in L])
print("modele : _bas", [(s, N.H2S(N._bas(s)[None])[0].round(2).tolist()) for s in (45, 46, 46.5, 47, 47.3)])
for v in S: print(v, "modele en pixels", [pix(v, N.H2S(N._bas(s)[None]))[0][0].round().tolist() for s in (45.5, 46, 46.5, 47, 47.3)])

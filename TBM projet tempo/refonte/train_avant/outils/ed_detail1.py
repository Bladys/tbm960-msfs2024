import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("construire_train.py", [
('    R = []\n    for k, (o, q) in enumerate(zip(P, Q)):\n', '    R, DET = [], []\n    for k, (o, q) in enumerate(zip(P, Q)):\n'),
('            v = np.bincount(x, vu[y], n) + np.bincount(y, vu[x], n); vu &= ~((v == 0) & (a * h < .4) & (h < .10)); h = np.zeros(U[k].max() + 1); np.maximum.at(h, U[k], vu); g[:] = False; np.logical_or.at(g, q, h[U[k]] > 0)\n        R.append((o, g))\n',
 '            v = np.bincount(x, vu[y], n) + np.bincount(y, vu[x], n); vu &= ~((v == 0) & (a * h < .4) & (h < .10)); DET.append((o.name, a, h)); h = np.zeros(U[k].max() + 1); np.maximum.at(h, U[k], vu); g[:] = False; np.logical_or.at(g, q, h[U[k]] > 0); DET[-1] += (g[q],)\n        R.append((o, g))\n    np.savez_compressed(os.path.join(SORTIE, "cachees_detail.npz"), noms=[d[0] for d in DET], n=[len(d[1]) for d in DET], aire=np.concatenate([d[1] for d in DET]).astype(np.float32), ouverture=np.concatenate([d[2] for d in DET]).astype(np.float32), garde=np.concatenate([d[3] for d in DET]))\n'),
])

import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("construire_train.py", [
('    if os.path.exists(f): from scipy.spatial import cKDTree; RENDUES = cKDTree(np.load(f))\n', '''    casier = lambda c, d=0.0: (np.floor(np.asarray(c, float) * 200 + d).astype(np.int64) + 200000) @ np.array([1, 1 << 20, 1 << 40])
    if os.path.exists(f): c = np.load(f); RENDUES = np.unique(np.concatenate([casier(c, np.array([i, j, k])) for i in (-.02, .02) for j in (-.02, .02) for k in (-.02, .02)]))
'''),
('vu |= RENDUES.query(T[k].mean(1), distance_upper_bound=.004)[0] < .004', 'vu |= np.isin(casier(T[k].mean(1)), RENDUES)'),
])

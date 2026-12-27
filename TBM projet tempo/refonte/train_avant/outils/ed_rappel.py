import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("construire_train.py", [
('    R, DET = [], []\n', '''    f = os.path.join(REFONTE, "train_avant", "rendues.npy"); RENDUES = None          # triangles que train_avant/outils/rappelle.py a vus sur des photos simulees alors qu'ils etaient retires : on les garde
    if os.path.exists(f): from scipy.spatial import cKDTree; RENDUES = cKDTree(np.load(f))
    R, DET = [], []
'''),
('            v = np.bincount(x, vu[y], n) + np.bincount(y, vu[x], n); vu &= ~((v == 0) & (a * h < .4) & (h < .10)); DET.append', '''            v = np.bincount(x, vu[y], n) + np.bincount(y, vu[x], n); vu &= ~((v == 0) & (a * h < .4) & (h < .10))
            if RENDUES is not None: vu |= RENDUES.query(T[k].mean(1), distance_upper_bound=.004)[0] < .004
            DET.append'''),
])

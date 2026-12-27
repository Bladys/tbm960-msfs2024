import numpy as np
from scipy.spatial import cKDTree


class KDTree:
    def __init__(s, n): s.p, s.i = [], []
    def insert(s, p, i): s.p.append([float(c) for c in p]); s.i.append(i)
    def balance(s): s.t = cKDTree(np.array(s.p))
    def find_range(s, p, r): return [(s.p[k], s.i[k], float(np.linalg.norm(np.asarray(p, float) - s.p[k]))) for k in s.t.query_ball_point(np.asarray(p, float), r)]
    def find(s, p): d, k = s.t.query(np.asarray(p, float)); return s.p[k], s.i[k], float(d)

import sys; sys.path.insert(0, 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/relecture_nez/moteur')
from outils import *
from scipy.spatial.transform import Rotation as Ro
C2 = json.load(open(D + '/cams_872.json'))
def ray(n, u):
    if n in C2:
        p = np.array(C2[n]); R = Ro.from_rotvec(p[:3]).as_matrix(); d = R.T @ np.array([(u[0] - p[7]) / p[6], (u[1] - p[8]) / p[6], 1.0]); o = (p[3:6] - T) / S; d = d / S; return o, d / np.linalg.norm(d)
    return rayon(n, u)
def pr(n, X):
    if n in C2:
        p = np.array(C2[n]); Y = (np.atleast_2d(np.array(X, float)) * S + T - p[3:6]) @ Ro.from_rotvec(p[:3]).as_matrix().T; return np.c_[Y[:, 0] / Y[:, 2] * p[6] + p[7], Y[:, 1] / Y[:, 2] * p[6] + p[8], Y[:, 2]]
    return proj(n, X)
def tri(nom, L, dit=True):
    A, b = np.zeros((3, 3)), np.zeros(3)
    for n, u in L.items(): o, d = ray(n, u); M = np.eye(3) - np.outer(d, d); A += M; b += M @ o
    X = np.linalg.solve(A, b); e = {n: round(float(np.linalg.norm(pr(n, X)[0, :2] - np.array(u))), 1) for n, u in L.items()}
    if dit: print('%-34s x %.2f  y %.2f  a %.2f (s %.2f)' % (nom, X[0], X[1], X[2], -3.85 - X[2]), 'ecarts px', e)
    return X

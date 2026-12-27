import numpy as np
def repere_np(p, z, x):
    z = np.asarray(z, float); z = z / np.linalg.norm(z); x = np.asarray(x, float); x = x - (x @ z) * z; x = x / np.linalg.norm(x); y = np.cross(z, x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, p; return M
M4 = np.eye(4)

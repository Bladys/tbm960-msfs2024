"""Camera calee de l'image 6:50 (z1ljcq.jpg, 1280 x 720) : projection et rayons"""
from proj import *
from scipy.spatial.transform import Rotation as Ro
w_ = np.load(W + "/train/travail/soute/outils/camz1.npy"); Cz, Rz, Fz, K1, K2 = w_[:3], Ro.from_rotvec(w_[3:6]).as_matrix(), w_[6], -0.2736516655420163, 0.05855017014573583
def pz(X):
    Y = (np.atleast_2d(np.asarray(X, float)) - Cz) @ Rz.T; z = np.where(np.abs(Y[:, 2]) < 1e-3, 1e-3, Y[:, 2]); u = Y[:, :2] / z[:, None]; r2 = (u ** 2).sum(1); f = 1 + K1 * r2 + K2 * r2 * r2; p = (np.array([960., 540.]) + Fz * u * f[:, None]) / 1.5; return np.c_[p, Y[:, 2]]
def rz(u, v):
    p = (np.array([u, v]) * 1.5 - [960., 540.]) / Fz; q = p.copy()
    for _ in range(80): r2 = q @ q; q = p / (1 + K1 * r2 + K2 * r2 * r2)
    d = Rz.T @ np.r_[q, 1]; return Cz.copy(), d / np.linalg.norm(d)
def auplan(u, v, axe, val): o, d = rz(u, v); return o + d * (val - o[axe]) / d[axe]

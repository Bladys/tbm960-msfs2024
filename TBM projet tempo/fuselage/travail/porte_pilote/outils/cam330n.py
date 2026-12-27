"""camera n330 corrigee (centre optique vrai) : p330(P) -> px, r330(px) -> origine, direction"""
import numpy as np
from scipy.spatial.transform import Rotation as RR
Pn = np.load("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_pilote/outils/cam330e.npy"); Rn = RR.from_rotvec(Pn[:3]).as_matrix()
def p330(P): X = (np.atleast_2d(np.asarray(P, float)) - Pn[3:6]) @ Rn.T; return np.stack([Pn[7] + Pn[6] * X[:, 0] / X[:, 2], Pn[8] + Pn[6] * X[:, 1] / X[:, 2]], 1)
def r330(uv): uv = np.atleast_2d(np.asarray(uv, float)); d = np.stack([(uv[:, 0] - Pn[7]) / Pn[6], (uv[:, 1] - Pn[8]) / Pn[6], np.ones(len(uv))], 1) @ Rn; return Pn[3:6].copy(), d / np.linalg.norm(d, axis=1, keepdims=True)

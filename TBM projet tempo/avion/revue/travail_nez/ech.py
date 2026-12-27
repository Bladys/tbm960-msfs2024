import numpy as np
from scan import lis
for nom, mat, P, N, F, U in lis("TBM960_CAPOT_LOD0.gltf") + lis("TBM960_MOTEUR_LOD0.gltf"):
    a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]; C = (a + b + c) / 3; X = np.cross(b - a, c - a); A = np.linalg.norm(X, axis=1) / 2; X /= np.maximum(2 * A, 1e-12)[:, None]; d = np.einsum("ij,ikj->ik", X, N[F]); 
    for cote in (1, -1):
        m = (C[:, 0] * cote > 22.6) & (C[:, 0] * cote < 24.6) & (C[:, 2] < -31) & (C[:, 2] > -36) & (np.abs(C[:, 1]) < 9)
        if m.sum(): print(nom, mat, "cote", cote, "tri", m.sum(), "min n.f", round(float(d[m].min()), 2), "nb<.6", int((d[m].min(1) < .6).sum()), "x", C[m][:, 0].min().round(2), C[m][:, 0].max().round(2), "y", C[m][:, 1].min().round(2), C[m][:, 1].max().round(2), "a", C[m][:, 2].min().round(2), C[m][:, 2].max().round(2))

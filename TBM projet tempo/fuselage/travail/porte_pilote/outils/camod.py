"""cameras de ho et dh ramenees dans le repere FERME de la porte, a l'angle d'ouverture ajuste de chaque avion ; image = agrandissement de commun.ZOOM"""
from commun import *
from PIL import Image
A, B, _ = F.AXES["PORTE_PILOTE"]
for z, ang, w, h in (("ho", -117.25, 720, 1638), ("dh", -119.75, 640, 1856)):
    ph, f, u0, x0, v0, y0, k = ZOOM[z]; c = PH["cameras"][ph]; M = F.matrice(A, B, ang); R = np.array(c["R"]); p = np.array(c["pos"]); Rf, pf = R @ M[:3, :3], M[:3, :3].T @ (p - M[:3, 3]); np.savez("c%s.npz" % z, R=Rf, pos=pf, f=c["f"] * k, cx=x0 + (c["w"] / 2 - u0) * k, cy=y0 + (c["h"] / 2 - v0) * k, w=w, h=h)
    P = np.array([[21.4, 23.2, -145.0], [24, 0, -130]]); q = projz(z, F.applique(M, P)); X = (P - pf) @ Rf.T; print(z, Image.open(f).size, q.round(1).tolist(), (np.stack([X[:, 0], X[:, 1]], 1) / X[:, 2:] * c["f"] * k + [x0 + (c["w"] / 2 - u0) * k, y0 + (c["h"] / 2 - v0) * k]).round(1).tolist())

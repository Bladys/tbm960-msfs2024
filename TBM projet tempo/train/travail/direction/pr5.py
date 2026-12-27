from profil_rev import *
q = np.load(D + "pose_liaison_b.npz")["q"]; YL, zb = K.DIR_LIAISON["y"], K.DIR_ARBRE["z"] + K.DIR_LIAISON["bras"]; O = np.array([0, YL, zb]); u = np.array([1.0, 0, 0])
for n, P in dict(tube=[(400, 334.6), (400, 371), (600, 334.6), (600, 371)], petit=[(240, 339), (240, 366), (705, 339), (705, 365)], filet=[(170, 345), (170, 357.4), (772, 344.5), (772, 357.8)], ecrou=[(194, 338), (194, 361), (754, 337.5), (754, 361)]).items():
    C, d = rayons(q, P); m = np.cross(d, u); m /= np.linalg.norm(m, axis=1)[:, None]; e = m @ (C - O); print(n, np.round(e, 3).tolist(), "diametres", np.round([abs(e[0] - e[1]), abs(e[2] - e[3])], 3).tolist())

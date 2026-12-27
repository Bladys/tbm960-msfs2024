from profil_rev import *
q = np.load(D + "pose_liaison_b.npz")["q"]; YL, zb = K.DIR_LIAISON["y"], K.DIR_ARBRE["z"] + K.DIR_LIAISON["bras"]
def s_axe(x, y, e=0.0):
    C, d = rayons(q, [(x, y)]); t = (YL + e - C[1]) / d[0, 1]; X = C + d[0] * t; return 7.2 - abs(X[0]), X[2] - zb
for n, x, y, e in (("ecrou av", 190, 351, 0), ("ecrou ar", 199, 351, 0), ("collerette ar", 207, 353, 0), ("languette bout", 220, 338, 0), ("trou", 227.5, 358.7, .2), ("retreint fin", 258, 339, 0), ("tube plein", 266, 334.5, 0), ("rivet haut", 293, 333, 0), ("rivet cote", 290, 360, .27),
                   ("d ecrou", 758, 351, 0), ("d ecrou ar", 751, 351, 0), ("d frein ar", 749, 360, .15), ("d languette bout", 731.5, 360, .15), ("d trou", 720, 341, .15), ("d retreint", 693, 339, 0), ("d plein", 685, 334.5, 0), ("d rivet haut", 659, 333, 0), ("d rivet cote", 660, 363, .27)):
    print("%-18s s %.3f  h %.3f" % ((n,) + s_axe(x, y, e)))
print("rayon tube", [round(float(v), 3) for v in profil(q, [(475, 334.7), (475, 371)], (0, YL, zb), (1, 0, 0), [0, 0]).min(1)], "petit bout", [round(float(v), 3) for v in profil(q, [(240, 339), (240, 366), (705, 339), (705, 365)], (0, YL, zb), (1, 0, 0), np.linspace(-7, 7, 57)).min(1)], "filet", [round(float(v), 3) for v in profil(q, [(170, 345), (170, 357.4), (772, 344.5), (772, 357.8)], (0, YL, zb), (1, 0, 0), np.linspace(-7, 7, 57)).min(1)])

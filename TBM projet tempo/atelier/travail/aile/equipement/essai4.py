from trc import *
np.set_printoptions(precision=2, suppress=True, linewidth=190)
c = cam("eb554"); po = lambda x, y: (1380 + x / 2.647, 1130 + y / 2.647)
def planx(L, x=178.0):
    U = np.array([po(*q) for q in L], float); o = np.array(c["pos"]); R = np.array(c["R"]); d = np.stack([(U[:, 0] - c["cx"]) / c["f"], (U[:, 1] - c["cy"]) / c["f"], np.ones(len(U))], 1) @ R; t = (x - o[0]) / d[:, 0]; return (o + t[:, None] * d)[:, 1:]
haut = [(82,295),(90,245),(110,205),(150,180),(200,160),(300,140),(400,133),(500,132),(617,135),(700,136),(780,138),(845,140)]
bas = [(95,345),(130,395),(200,447),(300,478),(400,492),(500,497),(600,497),(700,496),(830,492),(940,480),(1050,465),(1150,440),(1250,405),(1345,383)]
print("haut (px, y, a)"); H = planx(haut); print(np.c_[haut, H]); B = planx(bas); print("bas"); print(np.c_[bas, B]); print("fente", planx([(1060, 465), (1060, 380), (1077, 385)])); print("oreille", planx([(630, 262), (775, 150), (735, 157)], 184.8)); print("joint", planx([(617, 137), (605, 497)]))

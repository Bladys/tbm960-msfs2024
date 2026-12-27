from trace import *
HF = {"plaque hg": (86, 710), "plaque hd": (153, 713), "plaque bd": (152, 733), "plaque bg": (85, 731), "vis": (170, 728), "loquet h": (118, 745), "loquet b": (118.5, 767), "etiq hg": (99, 770), "etiq hd": (140, 770), "etiq bd": (142, 797), "etiq bg": (98, 796), "joint av bas": (85, 798), "joint ar bas": (154, 803), "joint capot": (177, 806)}
KT = {"plaque hg": (198, 758), "plaque hd": (261, 756), "plaque bd": (255, 777), "plaque bg": (192, 780), "vis": (274, 769), "haut trappe g": (197, 789), "haut trappe d": (240, 787), "loquet h": (217, 793), "loquet mil": (209, 807), "loquet b": (203, 817), "etiq hg": (182, 823), "etiq hd": (221, 821), "etiq bd": (204, 848), "etiq bg": (164, 850), "vis ch 1": (146, 861), "vis ch 2": (154, 860)}
for n, D_ in (("hf_av", HF), ("kt_av", KT)):
    P = sur_peau(n, np.array(list(D_.values()), float)); print(n)
    for k, p in zip(D_, P): print("  %-14s x %6.2f y %6.2f a %7.2f" % (k, *p))
# joint du capot vu par les deux
for n in ("hf_av", "kt_av"):
    y = np.array([-15., -17, -19, -21, -22.5]); print(n, "joint a -73.15 :", np.round(projette(n, np.array([capot(69.3, t) for t in y])), 1).tolist())

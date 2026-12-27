from tracef import *
V = VueF("F", 6)
for a in (0, 10, 20, 30):
    t = np.radians(a); P = [(x, 21.95 + .95 * np.sin(t), 2.55 + .95 * np.cos(t)) for x in (.42, .93, 1.45)]; V.ligne(P, ((0, 255, 60), (255, 200, 0), (255, 0, 255), (0, 200, 255))[a // 10], 2)
V.coupe((.93, 21.95, 3.4), 900, 900).save(W + "/train/travail/corps/ref/t_21.jpg", quality=90)

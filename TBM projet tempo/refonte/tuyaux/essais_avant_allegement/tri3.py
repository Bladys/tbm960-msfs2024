from tri import *
import neuf1 as N
B_ = {"906": g(2.3, 380, 1020, dict(av_bout=(103, 118), ar_bout=(612, 385), ar_rond=(585, 512), ar_bas=(530, 580), av_bas=(47, 285), av_ecr=(90, 218))),
      "874": g(2.9, 240, 960, dict(av_bout=(143, 113), ar_bout=(560, 400), ar_rond=(515, 535), ar_bas=(470, 597), av_bas=(87, 265), av_ecr=(127, 213))),
      "876": g(2.5, 150, 1010, dict(av_bout=(285, 253), ar_bout=(618, 490), ar_rond=(580, 610), ar_bas=(545, 645), av_bas=(232, 385), av_ecr=(270, 330))),
      "873": g(2.7, 130, 780, dict(av_bout=(209, 182), av_ecr=(195, 262)))}
o = N._ligne_basse(0); d = norme(N._bas(37.4) - N._bas(47.2)); R_ = repere(o, d, (1, 0, 0))
for n in ("av_bout", "av_ecr", "av_bas", "ar_bout", "ar_rond", "ar_bas"): p = tri(n, B_, True, N._ligne_basse(4)); print("      ligne basse : x %.2f y %.2f t %.2f" % tuple((np.linalg.inv(R_) @ [*p, 1])[:3]))

# Points lus sur les loupes quadrillees : nom -> {photo: (u, v) en pixels de la photo d'origine}
K1, K2, K3 = 1800 / 3400, 1800 / 4480, 1600 / 4480
A652 = lambda u, v: (u / K1, v / K1)
B652 = lambda u, v: (2200 + u / K1, 900 + v / K1)
A653 = lambda u, v: (u / K2, 800 + v / K2)
B653 = lambda u, v: (u / K3, 3000 + v / K3)
A654 = lambda u, v: (u / K2, v / K2)
B654 = lambda u, v: (u / K3, 2200 + v / K3)
L = {
 # plafond et issue
 "issue_haut_ar":   dict(a=A652(1487, 637), b=A653(1645, 207)),
 "joint_ar_plafond":dict(a=A652(1448, 585), b=A653(1472, 142)),
 "issue_haut_av":   dict(a=A652(1128, 706), b=A653(1293, 527), c=A654(597, 209)),
 "panneau_av_d":    dict(a=A652(1058, 668), b=A653(1190, 512), c=A654(484, 127)),
 "panneau_av_g":    dict(a=A652(524, 440), b=A653(648, 523)),
 "bouche_av_d":     dict(a=A652(1223, 587), b=A653(1205, 349)),
 "bouche_av_g":     dict(a=A652(833, 372), b=A653(613, 367)),
 "spot_d":          dict(a=A652(932, 652), b=A653(1105, 530), c=A654(301, 186)),
 "spot_g":          dict(a=A652(524, 493), b=A653(735, 543)),
 "issue_trou":      dict(a=A652(1335, 733), b=A653(1512, 489), c=A654(958, 90)),
 "plaque_exit_d":   dict(a=A652(1321, 656), b=A653(1414, 377)),
 # siege intermediaire droit
 "sd_couture_g":    dict(a=A652(1014, 1117), b=B653(1028, 213), c=B654(370, 150)),
 "sd_couture_d":    dict(b=B653(1210, 213), c=B654(618, 161)),
 "sd_large_g":      dict(b=B653(994, 297), c=B654(347, 266)),
 "sd_large_d":      dict(b=B653(1253, 297), c=B654(683, 267)),
 "sd_bas_g":        dict(b=B653(1056, 522), c=B654(468, 555)),
 "sd_bas_d":        dict(b=B653(1238, 520), c=B654(695, 533)),
 "sd_tete_bas":     dict(b=B653(1118, 158), c=B654(505, 83)),
 "sd_chauffe":      dict(a=B652(174, 1037), b=B653(1072, 1053), c=B654(752, 1029)),
 "sd_boucle_ep":    dict(a=A652(1186, 1137), b=B653(1236, 232), c=B654(655, 190)),
 # paroi droite
 "acc_d_ar":        dict(a=B652(420, 778), c=B654(1400, 405)),
 "acc_d_av":        dict(a=B652(150, 760), c=B654(873, 356)),
 "ecran_hg":        dict(a=B652(454, 517), c=A654(1675, 606)),
 "ecran_bg":        dict(a=B652(457, 590), c=A654(1685, 813)),
 "joint_bas_haut":  dict(a=B652(462, 677), c=B654(1512, 150)),
 "carbone_h":       dict(a=B652(437, 877), c=B654(1440, 645)),
 "carbone_b":       dict(a=B652(427, 995), c=B654(1403, 920)),
 # siege intermediaire gauche
 "sg_couture_d":    dict(a=A652(575, 1093), b=B653(637, 222)),
 "sg_chauffe":      dict(a=(530 * 6720 / 1800, 808 * 6720 / 1800), b=B653(597, 1037)),
}
PH = dict(a="EB237652", b="EB237653", c="EB237654")
# panneau superieur (repere H connu, faits_cotes ch. 5) : coin bas droit et haut droit de la tole, avant et arriere

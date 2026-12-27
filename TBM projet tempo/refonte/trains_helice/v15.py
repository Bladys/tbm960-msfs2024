from outils_rendu import *
R = "H:/TBM 980/TBM 960/TBM projet tempo/refs/train/video/"
cote(MOI + "v02_avant_gauche.png", R + "t1086.5_1560_980_700.jpg", MOI + "cmp_avant_gauche.jpg", 900, ("NOUS", "Vrai TBM 960 de 2025 (video, 1086,5 s)"))
cote(MOI + "v02_avant_34.png", R + "t1096_3120_1290_640.jpg", MOI + "cmp_avant_34.jpg", 900, ("NOUS", "Vrai TBM 960 de 2025 (video, 1096 s)"))
cote(MOI + "v02_roue_gauche.png", R + "g1088_1640_1690_586.jpg", MOI + "cmp_roue_avant.jpg", 900, ("NOUS", "Vrai TBM 960 de 2025 (video, 1088 s)"))
for f in ("cmp_avant_gauche.jpg", "cmp_avant_34.jpg", "cmp_roue_avant.jpg"): print(f, Image.open(MOI + f).size)

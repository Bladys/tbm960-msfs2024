import numpy as np, rayons as R
# plan de la peau avant de l'ame : z - .34 - .92 (y - 25) = 0
k = .92; n = np.array([0, -k, 1.0]); p = (0, 25.0, .34)
print("photos", list(R.CAMS))
for nom, u, w in (("debut encre", 447, 332), ("fin encre", 469, 258), ("milieu", 457, 295), ("haut lettre", 451, 294), ("bas lettre", 463, 297)): print(nom, R.sur_plan("F", u, w, p, n).round(2).tolist())
for nom, u, w, z in (("rondelle droite", 246, 667, 2.6), ("bord", 219, 662, 2.6), ("bord", 272, 673, 2.6), ("ecrou gauche", 389, 178, 2.45), ("bord", 370, 176, 2.45), ("bord", 409, 180, 2.45), ("lamage h", 387, 152, 2.45), ("lamage b", 391, 205, 2.45)): print(nom, R.sur_z("F", u, w, z).round(2).tolist())
for nom, u, w, z in (("AR gauche", 376, 191, .9), ("bord", 350, 186, .9), ("bord", 403, 197, .9), ("AR droit", 231, 652, .9), ("bord", 203, 646, .9), ("bord", 259, 658, .9)): print(nom, R.sur_z("R", u, w, z).round(2).tolist())

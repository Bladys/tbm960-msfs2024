"""Lecture de la bande haute et de la garde sur F-HAHF (camera haf3), plan de la bande du modele."""
import sys, io, contextlib, runpy, math, numpy as np
MD = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/"
b = io.StringIO()
with contextlib.redirect_stdout(b): H = runpy.run_path(MD + "haf2.py", run_name="h")
from scipy.optimize import least_squares
q = np.load(MD + "haf3.npy"); cam2, bp = H["cam2"], H["bp"]
def lire(z, n): return least_squares(lambda x: cam2(q, bp(x[0], x[1], n))[0] - z, [-40, 0]).x.round(1).tolist()
h1 = lambda x, y: np.array([20 + x / 5, 220 + y / 5]); h2 = lambda x, y: np.array([330 + x / 5, 260 + y / 5])
if __name__ == "__main__":
    for k, z in dict(AP=h1(870, 480), FLAPS=h1(1222, 550), AIL=h1(1575, 605), AIL2=h2(35, 410), RUD=h2(387, 470), LDG=h2(780, 545)).items(): print("tete", k, lire(z, 10.6))
    for k, z in dict(AP=h1(930, 605), FLAPS=h1(1275, 675), AIL=h2(75, 532), RUD=h2(435, 610), LDG=h2(835, 675)).items(): print("eclat bas", k, "n1 %s n4 %s n7 %s" % (lire(z, 1), lire(z, 4), lire(z, 7)))
    for k, z in dict(coin_bas_g=h1(112, 655), gauche_haut=h1(170, 440), S1_bas=h1(712, 690), S1_haut=h1(795, 420), S2_bas=h2(572, 815), S2_haut=h2(650, 535), bas_d=h2(1412, 1000), haut_d=h2(1525, 590), haut_g=h1(690, 358), haut_m=h1(1600, 517), bas_m=h1(1600, 945), bas_m2=h1(700, 745), n_AP_g=h1(695, 690), n_AP_d=h1(1025, 750), n_FL_g=h1(1110, 770), n_FL_d=h1(1305, 800), n_RUD_g=h2(222, 700), n_RUD_d=h2(518, 740), n_LDG_g=h2(610, 780), n_LDG_d=h2(935, 815), EMER=h1(630, 658), EMER_d=h1(700, 665), NORM_g=h1(165, 575), ESS_g=h1(235, 600), TIE_d=h1(555, 655), point_g=h1(285, 545), point_d=h1(565, 600)).items(): print("%-12s %s" % (k, lire(z, 0)))
    for k, z in dict(face_ag=h1(165, 140), face_bg=h1(112, 310), face_ad=h1(680, 205), face_bd=h1(637, 400), pli_a=h1(590, 185), pli_b=h1(540, 385), fen_g=h1(300, 255), fen_d=h1(405, 262), fen_h=h1(355, 215), fen_b=h1(355, 295), bout_blanc=h1(370, 262), joue_bas_g=h1(215, 410), joue_bas_d=h1(630, 480), eclat=h1(503, 478)).items(): print("garde %-10s" % k, " ".join("n%d %s" % (n, lire(z, n)) for n in (0, 5, 10, 15, 20, 25, 30)))

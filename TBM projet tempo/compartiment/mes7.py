from mesure import *
R = json.load(open(os.path.join(D, "points3d.json")))
PT = {
 "colv_centre": {"874": (1050, 648), "906": (1605, 570), "877": (822, 745), "873": (885, 622)},
 "colv_goupille": {"874": (1000, 520), "906": (1498, 410), "877": (745, 605), "873": (825, 490), "865g": (1080, 890)},
 "gorge": {"874": (870, 685), "906": (1255, 650), "877": (560, 830), "873": (720, 620), "865g": (900, 1020)},
 "coupelle_ctr": {"874": (1660, 600), "877": (1420, 690), "873": (1440, 590), "865d": (1050, 1000)},
 "gros_milieu": {"874": (1350, 610), "877": (1080, 690), "873": (1150, 620), "865d": (650, 1060)},
 "rotule1_bas": {"874": (240, 672), "906": (270, 690), "873": (195, 510)},
 "u_avant": {"874": (170, 760), "906": (205, 780), "873": (140, 600)},
 "raccord2_bride": {"874": (520, 755), "906": (700, 770), "873": (430, 625), "865g": (372, 925)},
 "boite_vis1": {"874": (462, 490), "906": (618, 440), "873": (392, 362), "865g": (325, 552)},
 "boite_vis2": {"874": (577, 442), "906": (775, 375), "873": (460, 345), "865g": (445, 548)},
 "boite_conn": {"874": (672, 405), "906": (930, 315), "873": (570, 305), "865g": (610, 500)},
 "boite_conn_bout": {"874": (715, 392), "906": (1000, 290), "873": (608, 298), "865g": (690, 497)},
 "tole_or_av": {"874": (560, 480), "906": (770, 420), "873": (467, 390), "865g": (450, 590)},
 "bossage_ctr": {"874": (685, 535), "906": (955, 480), "873": (580, 440), "865g": (617, 688)},
 "manivelle_bas": {"874": (712, 590), "906": (1005, 540), "873": (597, 495), "865g": (655, 785)},
 "tole_ar_b": {"874": (735, 560), "906": (1010, 480), "873": (622, 460), "865g": (697, 700)},
 "bat_agrafe": {"874": (915, 815), "906": (1355, 785), "873": (745, 765), "877": (625, 935)},
 "bat_event": {"874": (985, 1030), "906": (1550, 1030), "877": (722, 1130)},
 "sangle_alt": {"865g": (1365, 640), "865d": (505, 640), "873": (1065, 390), "874": (1245, 470), "877": (955, 590)},
 "alt_tirant1": {"865g": (1250, 805), "865d": (385, 805), "873": (985, 492), "874": (1160, 553)},
 "alt_borne": {"865g": (1170, 770), "865d": (305, 765), "873": (930, 490)},
 "alt_avant_haut": {"865g": (1240, 575), "873": (985, 345), "874": (1135, 440), "877": (850, 575), "906": (1540, 310)},
 "pince_ligne1": {"865d": (725, 745), "865g": (1590, 745), "873": (1190, 395), "874": (1378, 412), "877": (1118, 500)},
 "verte_plaque_h": {"874": (800, 610), "906": (1105, 555), "873": (680, 505), "865g": (780, 775)},
 "verte_plaque_d": {"874": (965, 770), "906": (1330, 740), "873": (805, 590), "865g": (945, 845)},
 "verte_plaque_b": {"874": (850, 860), "906": (1130, 855), "873": (690, 745), "865g": (815, 1110)},
 "verte_plaque_br": {"874": (920, 835), "906": (1240, 830), "873": (765, 735), "865g": (895, 1085)},
 "console_verte": {"874": (530, 655), "906": (720, 640), "873": (435, 525), "865g": (390, 790)},
}
for n, L in PT.items():
    X, e = point(L); R[n] = X.tolist(); print("%-18s x %6.2f y %6.2f s %6.2f   %s" % (n, *X, " ".join("%s:%.0f" % (k, v) for k, v in e.items())))
json.dump(R, open(os.path.join(D, "points3d.json"), "w"), indent=1)
N = lambda v: np.array(v, float) / np.linalg.norm(v); H = lambda k: np.array([R[k][0], R[k][1], -3.85 - R[k][2]])
# repere de la ligne horizontale : z vers l'arriere, y vers le haut, x vers l'exterieur
r2, cv = H("rotule2_ctr"), H("colv_centre"); z2 = N(cv - r2); print("ligne : rotule2", r2.round(2), "collier V", cv.round(2), "direction", z2.round(3), "longueur", round(float(np.linalg.norm(cv - r2)), 2))
hv, bv = H("corps_haut"), np.array([19.24, -1.74, -3.85 - 51.0]); u = N(hv - bv); y2 = N(u - z2 * (u @ z2)); x2 = np.cross(y2, z2)
A = np.array([[z2 @ z2, -z2 @ u], [z2 @ u, -1.0]]); t = np.linalg.solve(A, [(hv - r2) @ z2, (hv - r2) @ u]); C2 = (r2 + z2 * t[0] + hv + u * t[1]) / 2; print("axe vertical", u.round(3), "angle avec la ligne", round(float(np.degrees(np.arccos(u @ z2))), 1), "C2", C2.round(2), "s", round(-3.85 - C2[2], 2), "x2", x2.round(3), "y2", y2.round(3))
print("reperes locaux (x ext, y haut, z arriere)")
for k in ("rotule2_ctr", "raccord2_bride", "bride_av_c", "bride_ar_c", "gorge", "colv_centre", "colv_goupille", "corps_haut", "manivelle", "manivelle_bas", "bossage_ctr", "tole_ar_b", "tole_or_av", "boite_vis1", "boite_vis2", "boite_conn", "boite_conn_bout", "boite_bg", "boite_bd", "boite_av_h", "boite_hg", "boite_hd", "boite_ar_h", "boite_ar_b", "pied_av", "pied_ar", "moteur_or_bout", "moteur_or", "console_verte", "verte_plaque_h", "verte_plaque_d", "verte_plaque_b", "verte_plaque_br", "gros_milieu", "coupelle_ctr", "u_avant", "rotule1_ctr"):
    q = H(k) - C2; print("   %-16s %6.2f %6.2f %6.2f" % (k, q @ x2, q @ y2, q @ z2))
# vanne carree
d1 = N(N(H("rotule1_ctr") - H("collier_haut_ctr")) + N(H("carre_gauche") - H("carre_haut"))); n1 = N(H("carre_coiffe") - H("carre_anneau")) + N(np.cross(H("carre_gauche") - H("carre_haut"), H("carre_bas") - H("carre_gauche"))); n1 = N(n1 - d1 * (n1 @ d1)); l1 = np.cross(n1, d1); a0 = H("collier_haut_ctr"); an = H("carre_anneau"); C1 = a0 + d1 * ((an - a0) @ d1); print("vanne carree : ecoulement", d1.round(3), "normale", n1.round(3), "long", l1.round(3), "C1", C1.round(2), "s", round(-3.85 - C1[2], 2))
for k in ("carre_haut", "carre_gauche", "carre_bas", "carre_anneau", "carre_coiffe", "collier_haut_ctr", "collier_haut_bord", "rotule1_haut", "rotule1_ctr", "rotule1_bas", "moteur_or_bout"):
    q = H(k) - C1; print("   %-16s ecoul %6.2f long %6.2f normale %6.2f" % (k, q @ d1, q @ l1, q @ n1))
np.save(os.path.join(D, "reperes.npy"), np.array([C2, x2, y2, z2, C1, d1, l1, n1]))

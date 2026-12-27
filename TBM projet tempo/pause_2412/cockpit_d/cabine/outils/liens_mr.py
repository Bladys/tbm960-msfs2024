# N960MR, 4 photos 1000 x 667 (annonce) : points lus sur les loupes x1,9. M1 vers le nez, M2 vers l'arriere, M3 oblique droite, M4 cote droit
S = 1.9
P = {
 "panneau_av_d": dict(M2=(585, 245)), "panneau_av_g": dict(M2=(1293, 243)),
 "bouche_av_d": dict(M1=(1073, 217), M2=(772, 303), M3=(515, 10)), "bouche_av_g": dict(M1=(840, 218), M2=(1113, 300)),
 "spot_d": dict(M1=(1040, 240), M2=(573, 148)), "spot_g": dict(M1=(868, 240), M2=(1308, 148)),
 "issue_haut_av": dict(M2=(470, 267), M3=(462, 50)), "issue_haut_ar": dict(M1=(1195, 217), M2=(697, 347), M3=(718, 49)),
 "joint_ar_plafond": dict(M3=(703, 30)),
 "issue_trou": dict(M1=(1188, 265), M2=(558, 374), M3=(625, 101), M4=(279, 78)),
 "issue_trou2": dict(M2=(530, 399), M3=(642, 122), M4=(310, 115)),
 "ecran_hg": dict(M1=(1354, 483), M2=(543, 605), M3=(848, 337), M4=(712, 409)),
 "ecran_bg": dict(M1=(1355, 540), M2=(540, 667), M3=(850, 392), M4=(721, 486)),
 "ecran_hd": dict(M1=(1399, 498), M2=(583, 590), M3=(913, 346), M4=(829, 408)),
 "ecran_bd": dict(M1=(1397, 569), M2=(584, 650), M3=(912, 405), M4=(833, 485)),
 "bouche_ar_g": dict(M1=(685, 100), M2=(1040, 368)), "bouche_ar_d": dict(M1=(1240, 93), M2=(855, 370)),
 "o2d_av_haut": dict(M1=(1300, 172), M3=(967, 55)), "o2d_ar_haut": dict(M1=(1400, 138), M3=(1145, 57)),
 "o2d_ar_bas": dict(M1=(1533, 245), M3=(1166, 155), M4=(1235, 112)), "o2d_av_bas": dict(M1=(1412, 259), M3=(1010, 150), M4=(1018, 100)),
 "table_av_allee": dict(M3=(675, 499), M4=(665, 683)), "table_ar_allee": dict(M3=(960, 612), M4=(1240, 690)),
 "table_av_paroi": dict(M3=(835, 458), M4=(752, 573)), "table_ar_paroi": dict(M3=(1083, 543), M4=(1155, 583)),
 "table_push": dict(M3=(785, 544), M4=(921, 697)), "gobelet_d": dict(M1=(1437, 704), M2=(660, 667), M3=(1006, 500), M4=(1011, 567)),
 "ai_couture_g": dict(M1=(1162, 517), M4=(133, 603)), "ai_d_chauffe": dict(M1=(1043, 808), M3=(640, 718)), "ai_g_chauffe": dict(M1=(875, 806), M3=(458, 797)),
 "ar_d_couture_int": dict(M1=(1125, 1109), M3=(1003, 857)), "ar_d_couture_ext": dict(M1=(1345, 1102), M3=(1077, 777), M4=(1242, 857)),
 "ar_g_couture_int": dict(M1=(809, 1124), M3=(848, 1037)), "ar_g_couture_ext": dict(M1=(593, 1125), M3=(663, 1235)),
 "accoudoir_ar_d_av": dict(M1=(1550, 935), M3=(1113, 620)),
}
REF = {"panneau_av_d": (-9.48, 31.82, -170.92), "panneau_av_g": (9.36, 31.89, -170.99), "bouche_av_d": (-7.33, 32.34, -184.15), "bouche_av_g": (7.21, 32.19, -184.59),
       "spot_d": (-7.37, 32.85, -164.21), "spot_g": (7.23, 32.58, -164.82), "issue_haut_av": (-13.0, 31.31, -170.47), "issue_haut_ar": (-12.94, 30.97, -193.56),
       "joint_ar_plafond": (-9.81, 31.88, -194.11), "issue_trou": (-15.63, 29.37, -182.03), "ecran_hg": (-22.8, 17.09, -194.1), "ecran_bg": (-22.79, 13.37, -194.44)}
SREF = {"ecran_hg": (1.5, .5, 1.), "ecran_bg": (1.5, .5, 1.)}
# boites lues des hublots (vue du dehors) : u0, v0, u1, v1 sur la loupe ; None = bord cache ou ebrase
HUB = {("M4", "R3"): (875, 193, 1113, 472), ("M4", "R4"): (1403, 189, None, 473), ("M4", "R2"): (None, 200, 594, 473),
       ("M3", "R4"): (1370, 250, 1730, 549), ("M3", "R3"): (None, 198, 1115, 431), ("M3", "R2"): (None, None, 783, 361),
       ("M1", "F3"): (206, 334, None, 717), ("M1", "R3"): (None, 320, 1578, 633), ("M2", "R2"): (339, 455, None, 750), ("M2", "F1"): (None, 446, 1550, 735)}

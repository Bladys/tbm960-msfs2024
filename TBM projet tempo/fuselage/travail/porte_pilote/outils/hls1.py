from relief_test import *
from camhls import phls, rhls
np.set_printoptions(precision=2, suppress=True)
R = REL
def sur(px, prof):
    o, d = rhls((px[0] / 2.5, 520 + px[1] / 2.5)); t = np.arange(10, 90, .05); P = o + t[:, None] * d; ok = (P[:, 0] > 14.5) & (P[:, 0] < 27) & (P[:, 1] > -14) & (P[:, 1] < 30) & (P[:, 2] > -148) & (P[:, 2] < -113); v = np.where(ok, R(P)[2] - prof, np.nan); i = np.nonzero(v[:-1] * v[1:] <= 0)[0]
    return None if not len(i) else P[i[0]]
for n, px in dict(vitre_bas_ar=(250, 480), vitre_bas_av=(905, 378), vitre_coin=(990, 255), vitre_haut=(735, 0), grille_ar_h=(510, 497), grille_ar_b=(525, 517), grille_av_h=(1005, 400), grille_av_b=(1015, 415), bord_tab_400=(400, 555), bord_tab_1000=(1000, 440), limite_400=(400, 675), limite_700=(700, 600), limite_1000=(1000, 517), limite_1250=(1250, 460), creux_h_400=(400, 740), creux_h_1040=(1040, 520), fente_h=(1050, 250), fente_b=(1005, 365), voyant=(1068, 108), bouton=(867, 683), bague=(867, 683), levier_bout=(832, 690), levier_dos=(425, 955), bouche=(1166, 582), tirette_av=(1140, 705), tirette_ar=(1030, 775), acc_nez=(1240, 740), acc_ar_h=(600, 1105), acc_bas=(1090, 960), poche_h=(1000, 985), arc_pull=(730, 600), arc_hold=(870, 610), bord_av_1=(1205, 160), bord_av_2=(1255, 455)).items():
    s = "%-14s" % n
    for prof in (-.5, -2.6, -3.0, -3.5, -4.0, -4.6, -5.2):
        P = sur(px, prof)
        if P is None: s += "  %4.1f: rate             " % prof; continue
        r = [v[0] for v in R(P[None])]; s += "  %4.1f:(%5.1f %5.1f %6.1f)D%4.1f" % (prof, P[0], P[1], P[2], r[6])
    print(s)

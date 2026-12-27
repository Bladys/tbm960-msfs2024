import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures"); sys.argv = ["x"]
from forme07 import *
PT0 = dict(cadre_bas_droit=(980, 718), cadre_haut_droit=(1082, 408), haut_g=(320, 214), haut_m=(700, 312), bas_g=(170, 486), bas_m=(500, 583), bus4_g_haut=(808, 358), bus4_g_bas=(712, 625), sep_haut=(530, 390), sep_bas=(480, 562), bandeau2_bas_d=(790, 402), bandeau2_bas_g=(690, 380), bandeau4_bas=(1035, 470), t_BUS4=(918, 408), t_BUS2=(690, 347), n_MASTER=(842, 617), n_LDG=(608, 550), n_RUD=(380, 486), vert_bas=(600, 603), vis_nue=(1020, 140), bord_plaque_hd=(958, 778), pli_bas_coin=(990, 745))
TT = dict(MASTER=(843, 460), LDG=(610, 395), RUD=(380, 342)); NU = R.Plan("nu", (-23.56, .33, -119.35), tuple(np.array([PLIS[3][0] - PLIS[2][0], PLIS[3][1] - PLIS[2][1], 0])), tuple(np.array([PLIS[3][1] - PLIS[2][1], -(PLIS[3][0] - PLIS[2][0]), 0])))
W = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/"
for f in ("cam07ab", "cam07_f3500", "cam07_f2500"):
    p = np.load(W + f + ".npy"); cb = p[7:14]; h = p[14]; print(f, "f %.0f" % cb[6], "tete %.1f" % h)
    for k, z in PT0.items(): print("   %-16s bande %s   plaque %s" % (k, np.round(sur(cb, q(*z), BD), 1), np.round(sur(cb, q(*z), PL), 1)), ("nue %s" % np.round(sur(cb, q(*z), NU), 1)) if k == "vis_nue" else "")
    for k, z in TT.items(): print("   tete %-8s" % k, np.round(sur(cb, q(*z), BD, h), 1), np.round(sur(cb, q(*z), BD, h + .8), 1))
print("bords bande", BD.uv(np.array([PLIS[2][0], PLIS[2][1], -123.35]))[:2], BD.uv(np.array([PLIS[1][0], PLIS[1][1], -123.35]))[:2], "plaque", PL.uv(np.array([PLIS[1][0], PLIS[1][1], -123.35])), PL.uv(np.array([PLIS[0][0], PLIS[0][1], -123.35])), PL.uv(np.array([PLIS[1][0], PLIS[1][1], -115.35])), PL.uv(np.array([PLIS[0][0], PLIS[0][1], -116.35])))

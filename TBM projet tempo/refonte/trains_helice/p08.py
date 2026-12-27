from pbr import *
C = "H:/TBM 980/TBM 960/TBM projet tempo/cales/recherche/vues_tbm/crops/"
cote(MOI + "p07_cales_ensemble.png", C + "F_n960sa_nez_x14.png", MOI + "cmp_cales.jpg", 800, ("NOUS (cales avant)", "N960SA, agrandi 14 fois"))
S = charge_pbr(["CALES_AVANT"]); L = {}
from composantes import composantes
K = sorted(composantes("CALES_AVANT"), key=lambda c: -len(c["T"])); print("pieces des cales :", [(len(c["T"]), (1e3 * np.ptp(c["V"], axis=0)).round(0).tolist()) for c in K[:14]], "total", sum(len(c["T"]) for c in K))
S = charge_pbr(["TABLETTE"]); V = np.concatenate([s["V"].reshape(-1, 3) for s in S])
for n in sorted({(s["noeud"], s["mat"], s["alb"], s["comp"], s["norm"]) for s in S}, key=str): v = np.concatenate([s["V"].reshape(-1, 3) for s in S if (s["noeud"], s["mat"]) == n[:2]]); print(n, len(v) // 3, v.min(0).round(3), v.max(0).round(3))

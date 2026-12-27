import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures"); sys.argv = ["x"]
from bande2 import *
for f in ("cam07ab", "cam07_f3500"):
    p = np.load(W + f + ".npy"); cb = p[7:14]; print(f)
    for k, z in dict(AIL_fin=(241, 455), RUD_deb=(303, 462), RUD_fin=(458, 510), LDG_deb=(525, 525), LDG_fin=(694, 577), MASTER_deb=(772, 595), MASTER_fin=(913, 642), RUD_M_haut=(395, 470), RUD_M_bas=(385, 507)).items(): print("   ", k, np.round(sur(cb, q(*z), BN), 1))

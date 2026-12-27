from pbr import *
R = "H:/TBM 980/TBM 960/TBM projet tempo/refs/train/video/"
S = charge_pbr(["TRAIN"]); S = [s for s in S if s["noeud"] != "ROUE_FLOUE"]
c = np.array((.045, -.706, -1.19))
im, Q, mc, ma, F = rp(S, regarde(c + np.array((.10, .02, .48)), c + np.array((0, 0, 0)), .16), 1200, 760, MOI + "p11_phare.png", soleil=(.3, .8, .6)); moyennes(Q, mc, ma, F, .006)
cote(MOI + "p11_phare.png", R + "g1086.5_1850_960_440.jpg", MOI + "cmp_phare.jpg", 760, ("NOUS (verre non dessine par mon outil)", "Vrai TBM 960 (video 2025, 18 min 06)"))
from PIL import Image; print(Image.open(R + "g1086.5_1850_960_440.jpg").size)

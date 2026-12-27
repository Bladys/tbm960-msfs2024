from pbr import *
import inspect, outils_rendu
P = "H:/TBM 980/TBM 960/TBM projet tempo/train/photos/"
cote(MOI + "p10_puits_derriere.png", P + "z1ljcq.jpg", MOI + "cmp_puits_avant.jpg", 760, ("NOUS", "TBM 900, meme mecanisme (video 6 min 50)"))
S = charge_pbr(["TRAIN"]); S = [s for s in S if s["noeud"] != "ROUE_FLOUE"]
v = np.concatenate([s["V"].reshape(-1, 3) for s in S if "PHARE" in s["noeud"]]); print("phare", v.min(0).round(3), v.max(0).round(3)); c = (v.min(0) + v.max(0)) / 2
im, Q, mc, ma, F = rp(S, regarde(c + np.array((-.02, .0, .62)), c + np.array((.05, -.06, 0)), .30), 1200, 760, MOI + "p11_phare.png", soleil=(.3, .8, .6)); moyennes(Q, mc, ma, F, .006)
cote(MOI + "p11_phare.png", P + "u7vh3q.jpg", MOI + "cmp_phare.jpg", 760, ("NOUS (verre non dessine par mon outil)", "Vrai train, video 1 min 47"))

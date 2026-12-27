import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
from cote_a_cote_outil import cote
O = MOI + "images/"; S = charge(["COCKPIT"], scene.FERME, lambda n, m: n.startswith(("SIE_", "COCKPIT_SIEGES")))
a, Q, X = rend(S, regarde((1.05, .10, -3.70), (.45, -.10, -3.62), .24), 900, 700, None, x2=2, force=.6)
b, Q2, X2 = rend(S, regarde((1.30, .30, -3.05), (.33, .10, -3.62), .42), 900, 1100, None, x2=2, force=.6)
a.save(O + "nous_siege_charniere.png"); b.save(O + "nous_siege_trois_quarts.png")
ph = Image.open(T + "cockpit/recherche/photos/images/11c_porte_marchepied.jpg").convert("RGB"); cote([("NOUS, siege pilote (copie d'essai 3)", b), ("VRAI 960, siege pilote (AOPA, F-HAHF)", ph.crop((1700, 2430, 2960, 3970)))], O + "comp_siege_pilote_vrai960.png", 900)
r = O and [s["noeud"] for s in S]; d = Q[Q >= 0]; print({S[k]["noeud"] for k in np.unique(d)})

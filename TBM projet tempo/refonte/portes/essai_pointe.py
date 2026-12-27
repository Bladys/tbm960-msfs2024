import json
from pointe import *
J = json.load(open(ICI + "cameras.json")); K = np.array(J["930_4_porte_pilote_dedans_depuis_dehors.png"]["cam"], np.float32)
S = charge(["FUSELAGE", "COCKPIT"])
pointe(S, K, 900, 1193, [(30, 260), (190, 180), (112, 278), (60, 773), (710, 1110), (720, 1130), (20, 760), (700, 1010), (640, 900), (300, 640), (300, 740), (400, 950), (850, 1000), (840, 690), (760, 680), (715, 755), (495, 790), (560, 760), (650, 715), (112, 262), (625, 200), (70, 500), (30, 500), (10, 400)], "930_4")

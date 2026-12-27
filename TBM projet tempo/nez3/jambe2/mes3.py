import json, sys
sys.dont_write_bytecode = True
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; J = W + "/nez3/jambe2/"; sys.path.insert(0, J + "src")
import numpy as np, cotes_train as K
from scipy.optimize import fsolve
C = json.load(open(J + "cameras.json"))["nd"]
def pj(X): Y = np.array(C["R"]) @ np.array(X, float) + np.array(C["t"]); return np.array([C["c"][0] + C["f"] * Y[0] / Y[2], C["c"][1] + C["f"] * Y[1] / Y[2]])
def T(*p): return np.array(K.t(*p))
def inv(px, X): return fsolve(lambda q: pj(T(X, q[0], q[1])) - px, [15.5, 0.0])
L = dict(haut_av=(705, 285), haut_faite=(960, 292), haut_ar=(1143, 345), ar_mi=(1115, 560), bas_ar1=(1085, 745), bas_ar2=(1045, 780), bas_870=(870, 800), bas_mi=(850, 815), bas_800=(800, 790), bas_av2=(650, 742), bas_av1=(622, 715), av_mi=(660, 500))
for k, (x, y) in L.items(): print(k, np.round(inv(np.array([430 + x / 3, 40 + y / 3]), 2.6), 2))
print("bord de jupe")
for x, y in ((420, 745), (625, 800), (850, 830), (1050, 862), (1150, 868), (1300, 850)): print((x, y), np.round(inv(np.array([430 + x / 3, 40 + y / 3]), 2.5), 2))

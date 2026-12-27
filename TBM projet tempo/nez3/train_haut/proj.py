import sys, json, math, numpy as np
sys.dont_write_bytecode = True
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0, W + "/nez3/train_haut/src")
import cotes_train as K
C_ = json.load(open(W + "/final/cameras.json")); V_ = json.load(open(W + "/final/vues.json"))
class Vue:
    def __init__(s, v):
        s.q = V_[v]; s.c = C_[s.q["photo"]]; s.R = np.array(s.c["R"]); s.t = np.array(s.c["t"]); s.k = 1172 / s.q["w"]; s.o = -s.R.T @ s.t
    def px(s, P):
        Y = np.atleast_2d(np.array(P, float)) @ s.R.T + s.t; return np.c_[(s.c["c"][0] + s.c["f"] * Y[:, 0] / Y[:, 2] - s.q["x0"]) * s.k, (s.c["c"][1] + s.c["f"] * Y[:, 1] / Y[:, 2] - s.q["y0"]) * s.k, Y[:, 2]]
    def rayon(s, u, v):
        d = s.R.T @ np.array([(u / s.k + s.q["x0"] - s.c["c"][0]) / s.c["f"], (v / s.k + s.q["y0"] - s.c["c"][1]) / s.c["f"], 1.0]); return d
    def a(s, u, v, a): d = s.rayon(u, v); return s.o + d * (a - s.o[2]) / d[2]
    def x(s, u, v, x): d = s.rayon(u, v); return s.o + d * (x - s.o[0]) / d[0]
v28 = Vue("28kembv"); v3l = Vue("3l95vtv")

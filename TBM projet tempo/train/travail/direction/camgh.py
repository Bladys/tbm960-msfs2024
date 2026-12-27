import sys; sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import numpy as np, json, io, contextlib, math
with contextlib.redirect_stdout(io.StringIO()): import cotes_train as K
TR = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; C = json.load(open(TR + "cameras.json"))["garantie"]; Q = json.load(open(TR + "vues.json"))["gar_haut"]; k = 1172 / Q["w"]
def pj(P, R=None, t=None, f=None):
    R = np.array(C["R"]) if R is None else R; t = np.array(C["t"]) if t is None else t; f = C["f"] if f is None else f
    Y = np.atleast_2d(np.asarray(P, float)) @ R.T + t; u = np.array(C["c"]) + f * Y[:, :2] / Y[:, 2:]; return (u - [Q["x0"], Q["y0"]]) * k
def T(*p): return np.array(K.t(*p))
if __name__ == "__main__":
    R = np.array(C["R"]); pos = -R.T @ np.array(C["t"]); print("camera H", np.round(pos, 2), " dans T", np.round(K.h(*pos), 2), "f", C["f"])
    for n, P in (("marquage (2.20;26.17;1.416)", (2.20, 26.17, 1.416)), ("axe chrome centre", (-.55, 21.95, 2.55)), ("axe chrome dessus", (-.55, 22.44, 2.55)), ("axe chrome dessous", (-.55, 21.46, 2.55)), ("pivot centre", (0, 27.3, 1.75)), ("bras dessus", (3, 28.22, 1.75)), ("bras dessous", (3, 26.38, 1.75)), ("barre K centre x=3", (3, 25.55, 3.75)), ("barre K dessus", (3, 25.86, 3.75)), ("barre K dessous", (3, 25.24, 3.75)), ("barre 24.77 centre", (3, 24.77, 3.75)), ("barre 24.77 dessus", (3, 25.08, 3.75))):
        print("%-30s" % n, np.round(pj([T(*P)])[0], 1))

import sys; sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, file_attente
import numpy as np, pieces_aile_equipement as E
from cotes_aile import PEAU
p, C = E.cordon(); V = np.array(p.V if hasattr(p, "V") else p.v); print(len(V), p.__dict__.keys())
m = len(V) // 4 if len(V) % 4 == 0 else None; print("m", m)
import inspect
src = inspect.getsource(E.cordon).replace("return garde_sens(lisse(p, 80)), C", "return dict(locals())")
g = dict(E.__dict__); exec(compile(src, "x", "exec"), g); d = g["cordon"]()
H, z, C, C1, i = d["H"], d["z"], d["C"], d["C1"], d["i"]; X = E.PEAU.point(C)
bad = [j for j in range(len(H)) if z[j] - .02 < .5 * H[j]]
print("stations", len(H), "sous la moitie de H :", len(bad))
for j in bad: print(j, "i", int(i[j]), "x %.2f y %.2f a %.2f" % tuple(X[j]), "v %.2f" % C[j, 1], "H %.3f z %.3f" % (H[j], z[j]))

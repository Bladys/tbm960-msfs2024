import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import bpy, numpy as np, cotes_aile as G
np.set_printoptions(precision=3, suppress=True)
bpy.ops.wm.open_mainfile(filepath=r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/voisins.blend")
def co(n): o = bpy.data.objects[n]; c = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; return np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254
c = co("AILE_EXTRADOS"); k = np.abs(c[:, 2] - G.AILERON_H(c[:, 0])) < .05; d = c[k & (c[:, 0] > 195)]; d = d[np.argsort(d[:, 0])]; print("EXTRADOS levre", d[:3], d[-3:])
k = (c[:, 2] < -170) & (c[:, 0] > 195); d = c[k]; print("EXTRADOS pointe fixe derriere", d[np.argsort(d[:, 2])][:4])
for n in ("AILERON_CORPS_G", "TAB_CORPS", "AILERON_CORPS_D", "SPOILER_PLAQUE"):
    c = co(n); print(n, "BF ext", c[np.argmax(c @ np.array([1, 0, -3.0]))], "BF int", c[np.argmax(c @ np.array([-1.0, 0, -3]))], "av ext", c[np.argmax(c @ np.array([1.0, .5, 3]))], "av int", c[np.argmax(c @ np.array([-1.0, 1, 3]))])
c = co("AILE_CLOISON"); print("CLOISON ar haut", c[np.argmin(c[:, 2] * 10 - c[:, 1])], "ar bas", c[np.argmin(c[:, 2] * 10 + c[:, 1])], "av", c[np.argmax(c[:, 2])])
c = co("TAB_FIXATIONS"); print("TAB_FIXATIONS", c.mean(0)); c = co("AILERON_FIXATIONS"); 
from itertools import groupby
q = np.round(c / .3).astype(int); u = np.unique(q, axis=0); print("AILERON_FIXATIONS", np.unique(np.round(c[:, [0, 2]], 1), axis=0)[::9])

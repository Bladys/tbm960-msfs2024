# tige du compensateur et parois du guignol : jeu lateral et avant, dans le repere de la tige, pour plusieurs angles
import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import bpy, numpy as np, mouv_aile_gauchissement as K, cotes_aile as G, mouvement as MV
np.set_printoptions(precision=1, suppress=True)
bpy.ops.wm.open_mainfile(filepath=r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/gauchissement.blend")
def co(n): o = bpy.data.objects[n]; c = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; return np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254
g = co("TAB_GUIGNOL")
for i in (0, 1):
    M0 = K._repere_tige(K.BOULONS[i], K.GUIDES[i], (1, 0, 0))
    for v in (-14, -7, 0, 7, 14):
        E = MV.etat(tab=v); T = E["TAB_TIGE_%d" % (i + 1)] @ M0; q = G.applique(np.linalg.inv(T), G.applique(E["TAB"], g)) * 25.4      # (x lateral, y, z le long de la tige)
        k = (np.abs(q[:, 0]) < 9) & (np.abs(q[:, 1]) < 9) & (np.abs(q[:, 2]) < 25); w = q[k]; dv = w[(np.abs(w[:, 1]) < 4.4)]
        print("tige", i + 1, "tab", v, "parois pres du boulon : lateral %.1f..%.1f" % (w[:, 0].min(), w[:, 0].max()), "| avant max z (dans la demi-hauteur de la chape) %.1f" % (dv[:, 2].max() if len(dv) else -99), "sommets", w[np.argsort(-w[:, 2])][:5].tolist())

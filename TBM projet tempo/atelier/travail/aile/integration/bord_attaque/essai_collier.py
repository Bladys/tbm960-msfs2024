import sys, bpy, collections
sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import pieces_aile_equipement as E, numpy as np
c = E.c
def bilan(ob):
    me = ob.data; n = collections.Counter(tuple(sorted(k)) for p in me.polygons for k in p.edge_keys); W = ob.matrix_world; v = np.array([(W @ x.co)[:] for x in me.vertices]); a = np.array([p.area for p in me.polygons]) / .0254 ** 2
    return sum(k > 2 for k in n.values()), sum(k == 1 for k in n.values()), int((a < .0005).sum()), len(me.polygons)
for pas in (.05, .052, .048, .054, .046):
    for t in (860, 850):
        ob = c.coule(E.coque_haute, (170.9, -5.4, -144.0), (185.1, 2.2, -129.4), "ESSAI", triangles=t, fin="fuselage_ext", pas=pas, bavard=False); print("ESSAI collier pas %.3f triangles %d : multi, libres, eclats, faces" % (pas, t), bilan(ob), flush=True)

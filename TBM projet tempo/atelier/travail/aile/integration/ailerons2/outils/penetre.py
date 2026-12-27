# sommets de A dans B (et de B dans A) dans un etat : <blend> A=nom B=nom etat=aileron:-20 ; profondeur en mm, position H et position locale du repere de la noix
import sys, os; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]; sys.dont_write_bytecode = True
import chemin, bpy, numpy as np, mouvement as K, famille as FA, mouv_aile_gauchissement as MG
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]; Q = dict(v.split("=", 1) for v in a[1:]); bpy.ops.wm.open_mainfile(filepath=a[0])
def maille(nom, et):
    o = bpy.data.objects[nom]; me = o.data; c = np.array([v.co[:] for v in me.vertices]) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; M = K.etat(**et); s = o["os"]
    if s in M: m = np.asarray(M[s]); c = c @ m[:3, :3].T + m[:3, 3]
    me.calc_loop_triangles(); return c, [tuple(t.vertices) for t in me.loop_triangles], M
for e in Q["etat"].split("/"):
    et = {**FA.CLES, **{k: float(v) for k, v in (z.split(":") for z in e.split(","))}}; ca, fa, M = maille(Q["A"], et); cb, fb, _ = maille(Q["B"], et); ta, tb = BVHTree.FromPolygons(ca.tolist(), fa), BVHTree.FromPolygons(cb.tolist(), fb); L = MG._noix(MG.chaine_spoiler(__import__("cotes_aile").loi_spoiler(et["aileron"]))); I = np.linalg.inv(L)
    for lab, c, t in ((Q["A"] + " dans " + Q["B"], ca, tb), (Q["B"] + " dans " + Q["A"], cb, ta)):
        d = [(p, t.find_nearest(Vector(p))) for p in c]; R = [(r[3] * 25.4 * (1 if (Vector(p) - r[0]).dot(r[1]) >= 0 else -1), p) for p, r in d if r[0] is not None]; R.sort(key=lambda v: v[0]); print(e, lab, "ecart signe le plus petit %.2f mm" % R[0][0], [(round(v, 2), np.round(p, 2).tolist(), np.round((np.r_[p, 1] @ I.T)[:3] * 25.4, 1).tolist()) for v, p in R[:3]])
    ov = ta.overlap(tb); print("   couples", len(ov), "triangles de A en local (mm)", [np.round((np.c_[ca[list(fa[i])], np.ones(3)] @ I.T)[:, :3] * 25.4, 1).tolist() for i in sorted({i for i, _ in ov})[:4]])
sys.stdout.flush(); os._exit(0)

import sys, os; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]; sys.dont_write_bytecode = True
import bpy, numpy as np, cotes_aile as G
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1]); sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
O, n = G.plan_bout("saumon"); n = np.asarray(n, float) / np.linalg.norm(n); O = np.asarray(O, float); X = np.cross(n, [0, 1.0, 0]); X /= np.linalg.norm(X); Y = np.cross(n, X); Y = Y if Y[1] > 0 else -Y; X = np.cross(Y, n); O = O + .032 * n
B = lambda p: Vector((p[0], -p[2], p[1])) * .0254
def tir(p, d, l=9):
    o = B(p); d_ = Vector((d[0], -d[2], d[1])).normalized(); R = []
    for _ in range(12):
        ok, h, nn, f, ob, M = sc.ray_cast(dg, o, d_, distance=l * .0254)
        if not ok: break
        if "os" in ob and ob.get("cote", "") in ("", "g") and ob.name not in ("SAUMON_NERVURE",): q = np.array([h.x, h.z, -h.y]) / .0254; R.append((ob.name, round(float((q - O) @ Y), 2), round(float((q - O) @ n), 2)))
        o = h + d_ * 1e-5
    return R[:3]
for q in ((240.00, 6.19, -151.79), (240.14, 6.26, -151.31), (238.97, .58, -154.80), (238.79, .53, -154.97)): p = np.array(q) - O; print("cote touche", q, "-> X %.2f Y %.2f z %.2f" % (p @ X, p @ Y, p @ n))
for x in (-16.6, -15, -13, -11, -9.5, -8.35):
    H, Bb = [], []
    for z in (-.10, .02, .06, .3, 1.0, 2.0, 2.6, 3.1):
        p = O + x * X + 10.6 * Y + z * n; h = [t for t in tir(p, Y) if t[0] == "SAUMON_WINGLET"]; b = [t for t in tir(p, -Y) if t[0] == "SAUMON_WINGLET"]; H.append(h[0][1] if h else None); Bb.append(b[0][1] if b else None)
    print("X %.2f haut" % x, H, "bas", Bb)
for x in (-16.6, -13, -9.5):
    for z in (.10, 1.5, 2.9): p = O + x * X + 10.6 * Y + z * n; print("X %.1f z %.1f tout haut %s bas %s" % (x, z, tir(p, Y), tir(p, -Y)))
sys.stdout.flush(); os._exit(0)

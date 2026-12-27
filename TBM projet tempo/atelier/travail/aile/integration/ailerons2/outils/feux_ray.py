import sys, os, math; import bpy, numpy as np
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1]); sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); B = lambda p: Vector((p[0], -p[2], p[1]))
F = dict(atterrissage=((238.071, 3.909, -137.204), (-.033, -.018, .999)), roulage=((238.095, 3.912, -137.203), (-.033, -.018, .999)), nav=((241.955, 4.402, -139.658), (.818, .146, .556)), eclats=((243.136, 4.521, -140.559), (.785, .144, .603)), reconnaissance=((243.459, 4.489, -142.012), (.990, .140, -.006)))
def premier(o, d):
    T = []
    for _ in range(12):
        ok, h, n, f, ob, M = sc.ray_cast(dg, o, d)
        if not ok: return T, None
        T.append((ob.name, round((h - o).length / .0254, 2)))
        if ob.name == "SAUMON_GLACE": return T, h
        o = h + d * 1e-5
    return T, None
for nom, (p, d) in F.items():
    o = B(p) * .0254; d = B(d).normalized(); T, h = premier(o, d); u = d.orthogonal().normalized(); v = d.cross(u); R = {}
    for th in (15, 30, 45, 60):
        n = 0
        for k in range(24):
            a = k * math.pi / 12; q = (d * math.cos(math.radians(th)) + (u * math.cos(a) + v * math.sin(a)) * math.sin(math.radians(th))).normalized(); S, g = premier(o + q * .0254 * .02, q); n += g is not None and not any(s[0] not in ("SAUMON_GLACE",) and "FEU" not in s[0] and "PHARE" not in s[0] and "ECLAT" not in s[0] and "LENT" not in s[0] for s in S)
        R[th] = "%d/24" % n
    print("FEU %-15s dans l'axe : %s ; cone libre jusqu'a la glace : %s" % (nom, T[:4], R))
sys.stdout.flush(); os._exit(0)

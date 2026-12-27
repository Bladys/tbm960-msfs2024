# longueur visible du tube chrome de l'amortisseur, avion pose : rayons horizontaux vers l'axe de la jambe
import bpy, sys, math
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; SC = bpy.context.scene; SC.frame_set(int(A[1]) if len(A) > 1 else 337); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
VB = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
n = [o for o in bpy.data.objects if "COULISSANT" in o.name or "FOURCHE" in o.name or "TUBE" in o.name]; print("NOMS", [o.name for o in n][:30])
import sys as s_; s_.path.insert(0, A[2]); import cotes_train as CT
print("AXE", getattr(CT, "PIVOT_T", None), [k for k in dir(CT) if "R_" in k][:40])
for cote in ((1, 0, 0), (-1, 0, 0), (0, 0, 1)):
    L = []
    for k in range(0, 400):
        y = -20.0 - k * .05
        # axe de la jambe : on vise le milieu en a trouve par deux rayons lateraux
        best = None
        for a in [x * .1 for x in range(-520, -400, 1)] if cote[2] == 0 else [None]:
            o = Vector((0, y, a)) if a is not None else Vector((0, y, -60)); d = Vector(cote); p0 = VB @ (o + d * 30) * IN
            ok, q, no, i, ob, mw = SC.ray_cast(dg, p0, (VB @ -d))
            if ok:
                h = VB.transposed() @ q / IN; r = abs(h.x) if cote[2] == 0 else 0
                if best is None or r > best[0]: best = (r, ob.name, round(a, 1) if a is not None else round(h.z, 2))
        L.append((round(y, 2), best))
    S = []
    for y, b in L:
        k_ = (b[1], round(b[0], 1)) if b else None
        if S and S[-1][0] == k_: S[-1][2] = y
        else: S.append([k_, y, y, b])
    print("COTE", cote); [print("   ", s) for s in S if abs(s[1] - s[2]) > .15]

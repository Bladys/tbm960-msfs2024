# Lecture seule : noms, os, triangles, UV gauche/droite ; compare mon essai au fuselage precedent.
import sys, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; IN = .0254
def lit(f):
    bpy.ops.wm.open_mainfile(filepath=f); d = {}
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        me = o.data; me.calc_loop_triangles(); uv = None
        if me.uv_layers:
            u = np.zeros(len(me.loops) * 2); me.uv_layers.active.data.foreach_get("uv", u); uv = u.reshape(-1, 2)
        c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
        d[o.name] = dict(os=o.get("os", ""), mod=o.get("module", ""), n=len(me.loop_triangles), uv=uv, lo=c.min(0), hi=c.max(0), piv=np.array(o.matrix_world.translation))
    return d
a = lit(A[1]); b = lit(A[0])
za = {n: v for n, v in a.items() if v["mod"] in ("empennage", "equipements")}
zb = {n: v for n, v in b.items() if v["mod"] in ("empennage", "equipements")}
print("AVANT", len(za), "objets ; APRES", len(zb))
print("DISPARUS", sorted(set(za) - set(zb))); print("NOUVEAUX", sorted(set(zb) - set(za)))
for n in sorted(set(za) & set(zb)):
    x, y = za[n], zb[n]
    if x["os"] != y["os"]: print("OS CHANGE", n, x["os"], "->", y["os"])
    if x["os"] and np.abs(x["piv"] - y["piv"]).max() > .001: print("PIVOT CHANGE", n, np.round((y["piv"] - x["piv"]) / IN, 3))
print("-- paires gauche/droite (UV)")
for n, v in sorted(zb.items()):
    m = n.replace("_G_", "_D_") if "_G_" in n else (n[:-2] + "_D" if n.endswith("_G") else None)
    if m and m in zb and v["uv"] is not None and zb[m]["uv"] is not None:
        u1, u2 = v["uv"], zb[m]["uv"]
        s = lambda u: u[np.lexsort((np.round(u[:, 1], 4), np.round(u[:, 0], 4)))]
        same = len(u1) == len(u2) and float(np.abs(s(u1) - s(u2)).max()) < 2e-3
        print("%-30s %-30s boucles %d/%d  UV identiques=%s  boite G u %.3f-%.3f v %.3f-%.3f | D u %.3f-%.3f v %.3f-%.3f" % (n, m, len(u1), len(u2), same, u1[:,0].min(), u1[:,0].max(), u1[:,1].min(), u1[:,1].max(), u2[:,0].min(), u2[:,0].max(), u2[:,1].min(), u2[:,1].max()))
print("-- objets de la zone (apres)")
for n, v in sorted(zb.items()):
    print("%-32s %-12s os=%-18s tris=%6d x %7.1f %7.1f y %6.1f %6.1f z %7.1f %7.1f" % (n, v["mod"], v["os"], v["n"], v["lo"][0], v["hi"][0], v["lo"][1], v["hi"][1], v["lo"][2], v["hi"][2]))

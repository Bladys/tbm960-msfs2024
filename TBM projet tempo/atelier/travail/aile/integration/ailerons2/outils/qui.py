# quelle piece et quelle finition sous un pixel d'une vue de mes_vues.py : <blend> <dossier> <vues.json> pix=nom:x,y;x,y ... (pixels du rendu en vraie grandeur)
import sys, os
i = sys.argv.index("--"); PX = [a[4:] for a in sys.argv[i + 1:] if a.startswith("pix=")]; sys.argv = [a for a in sys.argv if not a.startswith("pix=")] + ["vues=" + ",".join(p.split(":")[0] for p in PX)]
F = {p.split(":")[0]: [tuple(float(v) for v in q.split(",")) for q in p.split(":")[1].split(";")] for p in PX}
src0 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mes_vues.py"), encoding="utf-8").read()
tete, corps = src0.split("GRIS = None"); exec(compile(tete, "tete", "exec"))
import bpy
def rend(chemin, W, H):
    nom = os.path.splitext(os.path.basename(chemin))[0]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = int(W), int(H), 100; c = cam.evaluated_get(dg) if hasattr(cam, "evaluated_get") else cam; fr = [c.matrix_world @ v for v in c.data.view_frame(scene=sc)]; a, b, d = fr[0], fr[1], fr[2]; hd, bd, bg = a, b, d; hg = fr[3]
    for x, y in F[nom]:
        u, v = (x + .5) / W, (y + .5) / H; p = hg + (hd - hg) * u + (bg - hg) * v; o = c.matrix_world.translation.copy()
        if c.data.type == "ORTHO": z = -(c.matrix_world.to_3x3().col[2]); o = p - z * 5; k = z
        else: k = (p - o).normalized()
        T = []
        for _ in range(40):
            ok, loc, n, f, ob, M = sc.ray_cast(dg, o, k)
            if not ok: break
            if not ob.hide_render:
                me = ob.evaluated_get(dg).data; m = me.materials[me.polygons[f].material_index]; T.append("%s [%s] (%.2f, %.2f, %.2f)%s" % (ob.name, m.name if m else "-", loc.x / IN, loc.z / IN, -loc.y / IN, " DOS" if n.dot(k) > 0 else ""))
                if len(T) == 3: break
            o = loc + k * 1e-5
        print("QUI", nom, (int(x), int(y)), " | ".join(T))
exec(compile("GRIS = None" + corps, "corps", "exec"))

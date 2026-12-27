# essaie plusieurs reglages du rangement de Blender sur une planche : essai_rangement.py <ens1.blend> <lettre>
import bpy, sys, numpy as np, time
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); lt = A[1]; O = [o for o in bpy.data.objects if o.type == "MESH" and o.get("atlas") == lt and "UVMap" in o.data.uv_layers]
def plein():
    s = 0.0; lo, hi = 9, -9
    for o in O:
        me = o.data; me.calc_loop_triangles(); u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", u); u = u.reshape(-1, 2); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("loops", t); T = u[t.reshape(-1, 3)]; lo, hi = min(lo, u.min()), max(hi, u.max()); s += float(np.abs((T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0])).sum() / 2)
    return s, lo, hi
print("pieces", len(O), "au depart", plein()); bpy.ops.object.select_all(action="DESELECT")
for o in O: o.hide_set(False); o.select_set(True); o.data.polygons.foreach_set("select", np.ones(len(o.data.polygons), bool)); o.data.update()
bpy.context.view_layer.objects.active = O[0]; ts = bpy.context.scene.tool_settings; ts.use_uv_select_sync = True; ts.mesh_select_mode = (False, False, True)
for forme in ("CONCAVE", "CONVEX", "AABB"):
    for rot in ("CARDINAL", "AXIS_ALIGNED", "ANY"):
        t = time.time(); bpy.ops.object.mode_set(mode="EDIT")
        try: bpy.ops.uv.pack_islands(rotate=True, scale=True, merge_overlap=True, margin_method="FRACTION", margin=4 / 4096, shape_method=forme, rotate_method=rot)
        except Exception as x: print(forme, rot, x)
        bpy.ops.object.mode_set(mode="OBJECT"); print("%-8s %-13s rempli %.4f  (%.2f %.2f)  %.0f s" % (forme, rot, *plein(), time.time() - t), flush=True)

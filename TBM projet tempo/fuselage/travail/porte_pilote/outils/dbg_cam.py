import sys, os
sys.argv = [sys.argv[0], "--"] + sys.argv[sys.argv.index("--") + 1:]
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; f = W + "/fuselage/travail/porte_pilote/outils/vues_pp.py"
import bpy
import numpy as np
exec(compile(open(f, encoding="utf8").read().replace('g["rend"](os.path.join(g["OUT"], p[1] + ".png"), w, h)', 'import bpy; print("CAM lens", cam.data.lens, "shift", cam.data.shift_x, cam.data.shift_y, "sensor", cam.data.sensor_width, cam.data.sensor_fit, "type", cam.data.type); bpy.context.scene.render.resolution_x = w; bpy.context.scene.render.resolution_y = h; bpy.context.view_layer.update(); from bpy_extras.object_utils import world_to_camera_view as wv; [print("PT", q, [round(v, 1) for v in (lambda r: (r.x * w, (1 - r.y) * h))(wv(bpy.context.scene, cam, (VB3 @ Vector(q)) * IN))]) for q in ((23.3, 20.0, -123.5), (23.5, 12.5, -117.0), (24.5, -9.7, -118.0))]'), f, "exec"), {"__name__": "x", "__file__": f})

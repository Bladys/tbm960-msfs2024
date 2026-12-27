# vues rapides du bouchon pose en plusieurs endroits, porte gauche absente : Workbench, couleurs par objet
import bpy, sys, numpy as np, math
sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, A[1]); bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
from mathutils import Vector, Matrix
import articulations as AR
b = bpy.data.objects["BOUCHON_HUILE"]; M0 = AR.pose_bouchon(0); rot = AR.pose_bouchon(AR.IMAGES).to_3x3().to_4x4(); b0 = b.matrix_world.copy(); sc = bpy.context.scene
for o in bpy.data.objects:
    if o.type == "MESH":
        o.hide_render = o.name.startswith(("PORTE_G", "VIS_PORTE_G", "TIRANT_G", "TIGE_G", "FERRURE_TIRANT_G", "CAPOT_AV_SUP", "VIS_CAPOT_AV")); h = hash(o.name) % 997; o.color = (.35 + .4 * ((h * 7) % 97) / 97, .35 + .4 * ((h * 13) % 89) / 89, .35 + .4 * ((h * 29) % 83) / 83, 1)
b.color = (1, .85, 0, 1)
sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "OBJECT"; sh.show_cavity = True; sh.show_shadows = True; sc.render.resolution_x, sc.render.resolution_y = 900, 640; sc.render.image_settings.file_format = "JPEG"
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .01; cam.data.lens = 60
def H(x, y, a): return Vector((x, -a, y)) * IN
for k, (nom, pos) in enumerate([l.split("=") for l in A[3:]]):
    x, y, a = map(float, pos.split(",")); b.matrix_world = (Matrix.Translation(H(x, y, a)) @ rot) @ M0.inverted() @ b0
    for v, (d, large) in dict(loin=((1, .55, .35), 34), pres=((1, .45, .1), 13)).items():
        c = H(x, y, a) if v == "pres" else H(14, 5, -62); D = Vector((d[0], -d[2], d[1])).normalized(); cam.location = c + D * large * IN * cam.data.lens / 36; cam.rotation_euler = (-D).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = A[2] + "/b_%s_%s.jpg" % (nom, v); bpy.ops.render.render(write_still=True)

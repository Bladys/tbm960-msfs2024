"""Vue de dessus de mon capot au cadrage de la vue officielle (colonnes 2190-2530, lignes 215-420 de of_top.png). blender --python dessus_modele.py -- fichier.blend sortie.png [c0 c1 l0 l1] [D en pouces]"""
import bpy, sys, math
from mathutils import Matrix
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); c0, c1, l0, l1 = map(float, A[2:6]) if len(A) > 5 else (2190, 2530, 215, 420); D = float(A[6]) if len(A) > 6 else 2300.0; IN = .0254; k = 5.781
S = bpy.context.scene; cam = bpy.data.cameras.new("C"); o = bpy.data.objects.new("C", cam); S.collection.objects.link(o); S.camera = o
# image officielle : centre optique (2362, 1328.5), a = 21.95 - (ligne - 77.5) / k ; objectif decale pour garder la meme perspective
cx, cy = (c0 + c1) / 2, (l0 + l1) / 2; a0 = 21.95 - (1328.5 - 77.5) / k; x0 = (2359.6 - 2362) / k
# Blender = (x, -a, y) : la camera regarde vers le bas, haut de l'image = +a = -Y Blender
o.matrix_world = Matrix(((-1, 0, 0, x0 * IN), (0, -1, 0, -a0 * IN), (0, 0, 1, D * IN), (0, 0, 0, 1)))
cam.type = "PERSP"; cam.sensor_fit = "HORIZONTAL"; W, H = (c1 - c0) / k, (l1 - l0) / k; cam.sensor_width = 36; cam.lens = 36 * D / W; cam.shift_x = (cx - 2362) / (c1 - c0); cam.shift_y = -(cy - 1328.5) / (c1 - c0); cam.clip_start = 1; cam.clip_end = 1000
for q in bpy.data.objects:
    if q.type == "MESH" and (q.name.endswith("_INT") or q.name.split("_")[0] in ("PALE", "CONE")): q.hide_render = True
g = bpy.data.materials.new("G"); g.diffuse_color = (.6, .6, .6, 1)
S.render.engine = "BLENDER_WORKBENCH"; S.display.shading.light = "STUDIO"; S.display.shading.color_type = "SINGLE"; S.display.shading.single_color = (.65, .65, .65); S.display.shading.show_cavity = True; S.display.shading.show_object_outline = True; S.render.film_transparent = True; S.display.render_aa = "16"
S.render.resolution_x = int((c1 - c0) * 5); S.render.resolution_y = int((l1 - l0) * 5); S.render.resolution_percentage = 100; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"; S.render.filepath = A[1]; bpy.ops.render.render(write_still=True); print("ok", W, H)

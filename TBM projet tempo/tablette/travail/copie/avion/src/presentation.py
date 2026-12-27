# -*- coding: utf-8 -*-
"""Lumieres, camera et fond de presentation des fichiers maitres."""
import math
import bpy
from mathutils import Vector, Matrix


def camera(cam, pos, cible, focale=42):
    pos = Vector(pos); z = (pos - Vector(cible)).normalized(); x = Vector((0, 0, 1)).cross(z).normalized(); y = z.cross(x)
    cam.data.lens = focale; cam.matrix_world = Matrix.Translation(pos) @ Matrix((x, y, z)).transposed().to_4x4()


def installe(pos, cible, focale=42, centre=(0, 0, 0), echelle=1.0):
    """Trois panneaux lumineux, un ciel en degrade, Cycles avec debruitage."""
    SC = bpy.context.scene; pres = bpy.data.collections.new("PRESENTATION"); SC.collection.children.link(pres); c = Vector(centre)
    for n, p, e, t in (("LUMIERE_CLE", (-2.5, -3, 3.5), 170, 1.6), ("LUMIERE_CONTRE", (3.5, -1.5, 1.0), 80, 2.0), ("LUMIERE_ARRIERE", (0, 3.5, 2.0), 90, 1.5)):
        l = bpy.data.lights.new(n, "AREA"); l.energy = e * echelle ** 2; l.size = t * echelle; o = bpy.data.objects.new(n, l); pres.objects.link(o)
        o.location = c + Vector(p) * echelle; o.rotation_euler = (-Vector(p)).to_track_quat("-Z", "Y").to_euler()
    cam = bpy.data.objects.new("CAMERA", bpy.data.cameras.new("CAMERA")); pres.objects.link(cam); SC.camera = cam; cam.data.clip_start = .005; cam.data.clip_end = 200; camera(cam, pos, cible, focale)
    if SC.world is None:
        SC.world = bpy.data.worlds.new("MONDE")
    w = SC.world; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); tc = nt.nodes.new("ShaderNodeTexCoord"); s = nt.nodes.new("ShaderNodeSeparateXYZ")
    r = nt.nodes.new("ShaderNodeValToRGB"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1
    e = r.color_ramp.elements; e[0].color = (.10, .10, .10, 1); e[1].position = 1; e[1].color = (.95, 1, 1.1, 1)
    for p, col in ((.49, (.16, .155, .15, 1)), (.52, (.75, .8, .85, 1))):
        k = e.new(p); k.color = col
    nt.links.new(tc.outputs["Generated"], s.inputs[0]); nt.links.new(s.outputs["Z"], mr.inputs[0]); nt.links.new(mr.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .7
    SC.render.engine = "CYCLES"; SC.cycles.samples = 64; SC.cycles.use_denoising = True; SC.render.resolution_x, SC.render.resolution_y = 1920, 1200; SC.view_settings.view_transform = "AgX"; return cam


def enregistre(fichier):
    """Purge, enregistre en chemins relatifs, sans copie de sauvegarde."""
    for o in bpy.data.objects:
        o.select_set(False)
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=fichier, compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile()
    print("enregistre :", fichier, sorted(i.filepath for i in bpy.data.images)[:20])

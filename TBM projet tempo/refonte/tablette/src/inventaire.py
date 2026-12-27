# -*- coding: utf-8 -*-
"""Inventaire du fichier Blender de la tablette (lecture seule) : pieces, modificateurs, sommets avant et apres, matieres."""
import bpy, sys
d = bpy.context.evaluated_depsgraph_get()
print("OBJETS", len(bpy.data.objects), "MATIERES", len(bpy.data.materials), "TEXTES", [t.name for t in bpy.data.texts], "VERSION", bpy.data.version)
for o in bpy.data.objects:
    e = o.evaluated_get(d); n0 = n1 = f1 = 0
    if o.type in ("MESH", "FONT", "CURVE"):
        m = e.to_mesh(); m.calc_loop_triangles(); f1 = len(m.loop_triangles); n1 = len(m.vertices); e.to_mesh_clear(); n0 = len(o.data.vertices) if o.type == "MESH" else 0
    print("%-46s | %-6s | v %5d -> %5d | tri %5d | %s | %s | parent %s | cache %s" % (o.name, o.type, n0, n1, f1, ", ".join("%s(%s)" % (k.type, "seg=%d larg=%.5f" % (k.segments, k.width) if k.type == "BEVEL" else "niv=%d" % k.render_levels if k.type == "SUBSURF" else "") for k in o.modifiers), ",".join(s.material.name if s.material else "-" for s in o.material_slots)[:60], o.parent.name if o.parent else "-", o.hide_render))

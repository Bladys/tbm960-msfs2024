# -*- coding: utf-8 -*-
"""triangles par piece et par niveau dans le fichier d'export. bl lod_pieces.py -- <EXPORT.blend> <sortie.json>"""
import sys, json, re, bpy
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); D = {}
for c in bpy.data.collections:
    m = re.match(r"TBM960_AILE_(GAUCHE|DROITE)_LOD(\d)", c.name)
    if not m: continue
    for o in c.all_objects:
        if o.type == "MESH": o.data.calc_loop_triangles(); D.setdefault(m.group(1), {}).setdefault(o.name.split(".")[0], {})[m.group(2)] = len(o.data.loop_triangles)
json.dump(D, open(a[1], "w")); print({k: len(v) for k, v in D.items()})

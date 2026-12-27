# -*- coding: utf-8 -*-
"""Proposition de REGLAGES pour famille.py : quelles etiquettes restent a quel niveau de detail (essai, hors livraison). Premier debut de nom qui convient, comme dans exporter.py."""
import bpy, sys
REGLAGES = ((("ETIQUETTE_GB23_MAR_LOGO",), dict(loin=4)),
            (("ETIQUETTE_GB23_MAR_BLANCHE", "ETIQUETTE_GB23_MAR_NOIRE", "ETIQUETTE_GB23_MAR_WARNING", "ETIQUETTE_GB23_MAR_28V", "ETIQUETTE_GB23_MAR_115V", "ETIQUETTE_GB23_MAR_BATTERIE", "ETIQUETTE_GB23_MAR_RESERVOIR", "ETIQUETTE_GB23_MAR_CONSTRUCTEUR", "ETIQUETTE_GB23_FACE", "ETIQUETTE_GB23_CADRAN", "ETIQUETTE_GB23_CAB_400HZ", "ETIQUETTE_GB23_CAB_28V"), dict(loin=3)),
            (("ETIQUETTE_GB23",), dict(loin=2)))
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); L = {}
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith("ETIQUETTE_"): continue
    d = next((d for debuts, d in REGLAGES if o.name.startswith(tuple(debuts))), None); o.data.calc_loop_triangles(); L.setdefault(d["loin"] if d else 0, []).append((o.name[10:], len(o.data.loop_triangles), o.get("module")))
for k in sorted(L, reverse=True): print("loin=%d : %d etiquettes, %d triangles" % (k, len(L[k]), sum(t for _, t, _ in L[k])), [n for n, _, _ in L[k]])
for q in range(5): print("niveau %d : %d triangles d'etiquettes" % (q, sum(t for k, v in L.items() for _, t, _ in v if q < k or q == 0)))

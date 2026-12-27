# -*- coding: utf-8 -*-
"""triangles par objet d'un fichier de module ou de l'ensemble, a cote de l'etat de depart. bl compte.py -- <x.blend> <sortie.json> [tout] [cote=G]"""
import bpy, sys, json, os, collections
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); tout = "tout" in A
av = {d["nom"]: d for d in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mesures", "tri_avant.json"), encoding="utf-8"))}
R = []; T = collections.Counter(); TA = collections.Counter()
for o in bpy.data.objects:
    if o.type != "MESH": continue
    n = sum(len(p.vertices) - 2 for p in o.data.polygons); a = str(o.get("atlas", "?")); base = o.name; k = base if base in av else base + "_G" if base + "_G" in av else None; t0 = av[k]["tri"] if k else 0; R.append(dict(nom=o.name, atlas=a, tri=n, avant=t0, vus_avant=(av[k]["tri"] - av[k]["jamais"]) if k else 0)); T[a] += n; TA[a] += t0
json.dump(R, open(A[1], "w", encoding="utf-8"), indent=0, ensure_ascii=False)
print("PAR PLANCHE", {k: (T[k], TA[k]) for k in sorted(T)}, "(maintenant, avant)")
for d in sorted(R, key=lambda d: -d["tri"])[:None if tout else 60]: print("%-32s %s %5d <- %5d (vus avant %5d)" % (d["nom"], d["atlas"], d["tri"], d["avant"], d["vus_avant"]))

# combien de pièces bougent, et de combien au plus, par clé : preuve que les états ne sont pas vides. bouge.py <blend>
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, famille as FA, bpy, collections, inspect, mouvement as K
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1]); C = collections.Counter(o["os"] for o in bpy.data.objects if o.type == "MESH" and "os" in o and o.get("cote", "") in ("", "g"))
print("GROUPES", {k: n for k, n in C.items() if k != FA.RACINE}, "; fixes", C.get(FA.RACINE, 0)); print("MES", collections.Counter(o["os"] for o in bpy.data.objects if o.type == "MESH" and o.get("module") in ("peau", "equipement")))

"""ouvre le module construit en brut, applique les normales pondérées de l'assemblage à toutes les pièces, enregistre moteur_n.blend : l'aperçu a alors le même ombrage que le modèle final"""
import sys, os
sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, os.environ["CO"] if "CO" in os.environ else A[2])
import chemin, file_attente
import bpy, atlas as AT
bpy.ops.wm.open_mainfile(filepath=A[0]); n = 0
for o in bpy.data.objects:
    if o.type == "MESH" and "os" in o and len(o.data.polygons):
        if o.get("normales") == "champ" : continue
        AT.normales_ponderees(o); n += 1
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=A[1], compress=True); print("ponderees", n)

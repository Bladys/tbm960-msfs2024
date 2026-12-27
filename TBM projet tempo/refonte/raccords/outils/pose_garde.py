import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from remplace import change
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")) + "/"
A = 'print("export", bpy.ops.msfs2024.multi_export_gltf(export_mode="COLLECTIONS", called_in_subprocess=True))\n'
B = 'import fiches_textures\nwith fiches_textures.garde(PROJET): ' + A
change(R + "avion/src/exporter_moteur.py", [("\n" + A, "\n" + B)])
change(R + "avion/src/exporter.py", [("\n" + A, "\n" + B),
  ('for n in sorted(os.listdir(MODEL)):\n    if n.endswith(".gltf"):\n', 'for n in sorted(os.listdir(MODEL)):\n    if n.endswith(".gltf") and n.startswith("TBM960_HELICE_LOD"):      # seulement les modeles de cet export : reecrire les autres changerait leur empreinte\n'),
  ('if n.endswith(".png") and os.path.exists(os.path.join(TEX, n + ".xml")):', 'if n.endswith(".png") and os.path.exists(os.path.join(TEX, n + ".xml")) and not os.path.exists(os.path.join(NOIR, n + ".xml")):')])
A = 'E.termine({"TBM960_TRAIN": NIV["seuils"]}, '
change(R + "avion/src/exporter_train.py", [("\n" + A, "\nimport fiches_textures\nwith fiches_textures.garde(PROJET): " + A)])
A = 'E.termine({m: d.get("seuils", NIV["seuils"]) for m, d in MODELES.items()}, '
change(R + "atelier/commun/exporter.py", [("\n" + A, "\nimport fiches_textures\nwith fiches_textures.garde(PROJET): " + A)])

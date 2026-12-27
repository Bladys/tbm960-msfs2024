import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("exporter_train.py", [
('            bpy.data.meshes.remove(s)\n        return out\n', '            bpy.data.meshes.remove(s)\n        self.BILAN[q][nom] = sum(len(tris(x.data)) for x in out); return out\n'),
('    LIBRES = [0, 0]\n', '    LIBRES = [0, 0]; BILAN = {q: {} for q in range(1, 5)}\n'),
('Niveaux.TOL = {"PHARE_OPTIQUES": .30, "ROUE_": .75}      # facettes', 'Niveaux.TOL = {"PHARE_OPTIQUES": .40, "ROUE_": .75, "PUITS_": 1.8, "VERIN_FLEXIBLES": 1.6, "TRAPPE_POUTRE": 1.6}      # le fond du puits ne se voit pas a moins de deux fois la distance de la jambe ; facettes'),
('ECART = (0, .062,', 'ECART = (0, .066,'),
('PLI = (0, 38, 45, 55, 65)', 'PLI = (0, 48, 52, 58, 65)'),
('releve_seuils(os.path.join(PROJET, "model", "TBM960_TRAIN.xml"))', 'releve_seuils(os.path.join(PROJET, "model", "TBM960_TRAIN.xml"))\nfor q in (1, 2): print("niveau %d, pieces les plus lourdes :" % q, ", ".join("%s %d" % (n, k) for n, k in sorted(E.BILAN[q].items(), key=lambda x: -x[1])[:45]))'),
])

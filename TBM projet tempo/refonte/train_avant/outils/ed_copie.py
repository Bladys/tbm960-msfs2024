import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("construire_train.py", [
('            AT.normales_ponderees(o)\n    tailles()\n', '            AT.normales_ponderees(o)\n    if OPT.get("copie") == "1": bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SORTIE, "brut.blend"), compress=True, copy=True)          # pieces entieres, fermees : pour controle_train.py et collisions_train.py\n    tailles()\n'),
('[nom=train0.blend] [cachees=1] [reprise=0]\n', '[nom=train0.blend] [cachees=1] [reprise=0] [copie=1]\n'),
('reprise=0 refait tout.\n', 'reprise=0 refait tout. copie=1 : garde aussi brut.blend, les pieces entieres avant le retrait des faces cachees, pour controle_train.py et collisions_train.py.\n'),
])

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from remplace import change
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")) + "/"
change(R + "avion/src/champ_peaux.py", [('''        assert not [q for h in j["meshes"] for q in h["primitives"] if q is not p and q["indices"] == ii]; refait(''',
'''        if [q for h in j["meshes"] for q in h["primitives"] if q is not p and q["indices"] == ii]:      # l'exportateur ecrit une seule fois la liste de triangles de deux pieces de meme maillage (les deux cables de porte de la refonte) : la piece elargie recoit la sienne
            j["accessors"].append(dict(j["accessors"][ii])); ii = p["indices"] = len(j["accessors"]) - 1
        refait(''')])

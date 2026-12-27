f = "pause_2412/retour_2512/scene.py"; t = open(f, encoding="utf-8").read()
a = 'from gltf_np import Modele\n'; assert t.count(a) == 1
t = t.replace(a, a + 'sys.path.append(T + "atelier/commun"); import file_attente                          # deux rendus a la fois au plus, tous agents confondus\n')
b = '    try:\n        p = subprocess.run([EXE'; assert t.count(b) == 1
t = t.replace(b, '    place = file_attente.prend("rayon", 2, 300)\n    try:\n        p = subprocess.run([EXE')
c = '    finally:\n        for e in (".tri"'; assert t.count(c) == 1
t = t.replace(c, '    finally:\n        file_attente.rend(place)\n        for e in (".tri"')
open(f, "w", encoding="utf-8", newline="\n").write(t); print("ok")

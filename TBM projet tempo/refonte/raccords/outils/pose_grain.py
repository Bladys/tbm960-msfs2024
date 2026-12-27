import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from remplace import change
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")) + "/"
change(R + "avion/src/paquet.py", [
 ("champ_peaux, baie_issue, seuils, decoupe\n", "champ_peaux, baie_issue, seuils, decoupe, grain_force\n"),
 ('    ressorts.tout(PROJET)\n', '    grain_force.pose(os.path.join(PROJET, "model"))                              # force des grains fins, que l\'exportateur officiel n\'ecrit pas : apres les etapes qui touchent aux modeles, avant les copies de model_jeu\n    ressorts.tout(PROJET)\n'),
 ('    D = sorted(int(os.path.getmtime(b)) for a, b in A.items()', '    for n_, d_ in (("dossier model", os.path.join(PROJET, "model")), ("paquet", os.path.join(RACINE, "attachments"))): c_, i_ = grain_force.pose(d_, False); dit(not c_ and not i_, "force des grains fins posee partout, %s %s" % (n_, i_ or ""))\n    D = sorted(int(os.path.getmtime(b)) for a, b in A.items()'),
])

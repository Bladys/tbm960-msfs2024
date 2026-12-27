import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from remplace import change
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")) + "/"
change(R + "avion/src/retouches.py", [
 ('MODELES = tuple(C.MODELES)\n', 'MODELES = tuple(m for m in C.MODELES if m != "TBM960_TRAIN")      # le train avant n\'a que les retouches de ressorts.py, que paquet.py refait\n'),
 ('if __name__ == "__main__":\n    q, J', 'def manquants(projet):\n    """composants gardes qui ne sont plus dans les .xml en service"""\n    return ["%s:%s" % (m, n) for m in modeles(projet, None) if os.path.exists(os.path.join(GARDE, m + ".pose.xml")) for n, _ in blocs(lit(os.path.join(GARDE, m + ".pose.xml"))) if not n.startswith("_") and n not in dict(blocs(lit(os.path.join(projet, "model", m + ".xml"))))]\n\n\nif __name__ == "__main__":\n    q, J')])
change(R + "avion/src/comportements.py", [("50 a 100 % = amortisseur detendu a comprime -->", "50 a 100 % = amortisseur detendu a comprime.\n\t\t     La jambe part vite, comme sur l'avion, et ralentit avant de se verrouiller -->")])
change(R + "avion/src/paquet.py", [("seuils, decoupe, grain_force\n", "seuils, decoupe, grain_force, retouches\n"),
 ('    D = sorted(int(os.path.getmtime(b)) for a, b in A.items()', '    m_ = retouches.manquants(PROJET); dit(not m_, "comportements poses a la main (depart de l\'helice, usure, efforts, vibrations) presents %s" % (("; perdus : %s ; lancer src/retouches.py pose" % ", ".join(m_)) if m_ else ""))\n    D = sorted(int(os.path.getmtime(b)) for a, b in A.items()')])

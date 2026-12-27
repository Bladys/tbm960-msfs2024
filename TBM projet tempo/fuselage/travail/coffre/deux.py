# porte pilote et porte du coffre ouvertes ensemble (et trappe de parc ouverte) : collisions_fus.py avec un jeu d'etats croises
import sys, os
S = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src")); sys.path.insert(0, S); f = os.path.join(S, "collisions_fus.py"); s = open(f, encoding="utf-8").read(); m = 'JEUX["gouvernes"] = '
assert s.count(m) == 1; s = s.replace(m, 'JEUX["deux"] = [("pilote %.2f coffre %.2f" % (a, b), dict(pilote=a, soute=b, gpu=1)) for a in (.3, .5, .7, 1) for b in (.3, .5, .7, 1)]\n' + m); __file__ = f; exec(compile(s, f, "exec"))

"""triangles par matiere et par appel, pour une fonction d'un module"""
from atelier import *
import sys, importlib
m = importlib.import_module(sys.argv[1])
for f in sys.argv[2:]:
    p = getattr(m, f)(); p = p if isinstance(p, tuple) else (p,)
    for q in p:
        d = {}
        for a, b in zip(q.f, q.m): d[b] = d.get(b, 0) + len(a) - 2
        print(f, compte(q), sorted(d.items(), key=lambda z: -z[1])[:14])

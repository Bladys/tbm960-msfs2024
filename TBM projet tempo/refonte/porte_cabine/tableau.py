# -*- coding: utf-8 -*-
"""Tableau avant / apres par piece, en Markdown.  python tableau.py <compte_avant.txt> <journal contenant la sortie de compte.py>"""
import sys, re
def lit(f):
    D = {}; t = None
    for l in open(f, encoding="utf-8", errors="replace"):
        m = re.match(r"^(PC_\S+|KARMAN_\S+|VERIN_\S+)\s+(\d+) tri\s+(\d+) som ([\d.]+)\s*(\S*)", l)
        if m: D[m[1]] = (int(m[2]), int(m[3]), m[5])
        if l.startswith("TOTAL"): t = l.strip()
    return D, t
a, ta = lit(sys.argv[1]); b, tb = lit(sys.argv[2]); print("Avant : %s\nApres : %s\n" % (ta, tb)); print("| Pièce | Triangles avant | après | Sommets avant | après | Planche |\n|---|---:|---:|---:|---:|---|")
for n in sorted(set(a) | set(b), key=lambda n: -(b.get(n, (0,))[0] or a.get(n, (0,))[0])):
    x, y = a.get(n), b.get(n); f = lambda v: format(v, ",").replace(",", " "); print("| %s | %s | %s | %s | %s | %s |" % (n, f(x[0]) if x else "nouvelle", f(y[0]) if y else "retirée", f(x[1]) if x else "", f(y[1]) if y else "", (y or x)[2]))

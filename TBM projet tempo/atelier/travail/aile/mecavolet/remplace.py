# -*- coding: utf-8 -*-
"""remplace.py module.py neuf.py : chaque fonction ou affectation de premier niveau de neuf.py prend la place de celle du meme nom ; une nouvelle fonction se met apres la precedente"""
import ast, sys
m, n = sys.argv[1:3]; T = open(m, encoding="utf-8").read().split("\n"); N = open(n, encoding="utf-8").read(); L = N.split("\n")
def noms(e):
    if isinstance(e, (ast.FunctionDef, ast.ClassDef)): return e.name
    if isinstance(e, ast.Assign) and isinstance(e.targets[0], ast.Name): return e.targets[0].id
    return None
avant = None
for e in ast.parse(N).body:
    k = noms(e)
    if k is None: continue
    bloc = L[e.lineno - 1:e.end_lineno]; vieux = {noms(x): x for x in ast.parse("\n".join(T)).body if noms(x)}
    if k in vieux: x = vieux[k]; T[x.lineno - 1:x.end_lineno] = bloc; print("remplace", k)
    else:
        i = vieux[avant].end_lineno if avant else None; T[i:i] = (["", ""] if isinstance(e, ast.FunctionDef) else []) + bloc; print("ajoute", k, "apres", avant)
    avant = k
open(m, "w", encoding="utf-8", newline="\n").write("\n".join(T))

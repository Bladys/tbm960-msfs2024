# -*- coding: utf-8 -*-
"""Pose de nouvelles fonctions dans un module : chaque `def` (ou affectation) du premier niveau trouve dans le fichier neuf remplace celle du meme nom ; ce qui n'existe pas est ajoute avant `# FIN_NEUF` ou juste apres la fonction indiquee.
python pose.py <module.py> <neuf.py> [apres=nom_de_fonction] [ote=nom1,nom2]"""
import ast, sys, os, tempfile
m, n = sys.argv[1:3]; O = dict(a.split("=", 1) for a in sys.argv[3:]); S = open(m, encoding="utf-8").read(); N = open(n, encoding="utf-8").read()


def blocs(s):
    L = s.split("\n"); R = {}; ordre = []
    for x in ast.parse(s).body:
        if isinstance(x, ast.FunctionDef): k = x.name
        elif isinstance(x, ast.Assign): k = "=" + ast.unparse(x.targets[0])
        else: continue
        a = min([x.lineno] + [d.lineno for d in getattr(x, "decorator_list", [])]) - 1; R[k] = (a, x.end_lineno); ordre.append(k)
    return L, R, ordre


LN, BN, on = blocs(N); neufs = []
for k in on:
    L, B, _ = blocs(S); t = LN[BN[k][0]:BN[k][1]]
    if k in B: a, b = B[k]; L[a:b] = t; S = "\n".join(L); print("remplace", k)
    else: neufs.append((k, t))
if neufs:
    L, B, _ = blocs(S); a = B[O["apres"]][1]; T = []
    for k, t in neufs: T += ["", ""] * (not k.startswith("=")) + t; print("ajoute", k)
    L[a:a] = T; S = "\n".join(L)
for k in [q for q in O.get("ote", "").split(",") if q]:
    L, B, _ = blocs(S); a, b = B[k]
    while b < len(L) and not L[b].strip(): b += 1
    del L[a:b]; S = "\n".join(L); print("ote", k)
ast.parse(S); f = tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="\n", delete=False, dir=os.path.dirname(os.path.abspath(m)), suffix=".tmp"); f.write(S); f.close(); os.replace(f.name, m)

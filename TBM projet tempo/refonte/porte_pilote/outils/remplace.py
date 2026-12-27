# -*- coding: utf-8 -*-
"""Remplace dans un module les definitions de premier niveau (fonctions, classes, affectations) par celles d'un fichier : python remplace.py <module.py> <neuf.py>.
Une definition nouvelle se pose apres la precedente du fichier, ou apres celle que nomme un commentaire « # APRES: nom » place juste au-dessus d'elle. « # RETIRE: nom » en retire une."""
import ast, re, sys
sys.dont_write_bytecode = True
M, N = sys.argv[1:3]; S = open(M, encoding="utf-8").read(); T = open(N, encoding="utf-8").read()


def noms(n):
    if isinstance(n, (ast.FunctionDef, ast.ClassDef)): return {n.name}
    if isinstance(n, ast.Assign): return {e.id for t in n.targets for e in (t.elts if isinstance(t, ast.Tuple) else [t]) if isinstance(e, ast.Name)}
    return set()


def bornes(src, nom):
    for n in ast.parse(src).body:
        if nom in noms(n): return n.lineno - 1, n.end_lineno
    return None


for nom in re.findall(r"^# RETIRE: (\w+)", T, re.M):
    b = bornes(S, nom); L = S.split("\n")
    if b: del L[b[0]:b[1]]; S = "\n".join(L); print("retire", nom)
TL = T.split("\n"); prec = None
for n in ast.parse(T).body:
    q = noms(n)
    if not q: continue
    txt = TL[n.lineno - 1:n.end_lineno]; nom = sorted(q)[0]; b = next((x for x in (bornes(S, k) for k in sorted(q)) if x), None); L = S.split("\n")
    if b: L[b[0]:b[1]] = txt; print("remplace", nom, "%d -> %d lignes" % (b[1] - b[0], len(txt)))
    else:
        i = n.lineno - 2; ap = None
        while i >= 0 and (TL[i].startswith("#") or not TL[i].strip()):
            m = re.match(r"# APRES: (\w+)", TL[i])
            if m: ap = m.group(1); break
            i -= 1
        ap = ap or prec
        if not ap or not bornes(S, ap): raise SystemExit("ou poser %s ?" % nom)
        c = bornes(S, ap); L[c[1]:c[1]] = ["", ""] + txt if isinstance(n, (ast.FunctionDef, ast.ClassDef)) else txt; print("ajoute", nom, "apres", ap)
    S = "\n".join(L); ast.parse(S); prec = nom
open(M, "w", encoding="utf-8", newline="\n").write(S)

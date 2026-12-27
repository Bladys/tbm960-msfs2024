# remplace des fonctions ou des lignes de premier niveau d'un fichier Python par celles d'un fichier de retouches (memes noms) ; les nouvelles sont ajoutees avant la ligne « # === assemblage »
import re, sys, ast
f, g = sys.argv[1:3]; S = open(f, encoding="utf8").read(); N = open(g, encoding="utf8").read()
def blocs(s):
    t = ast.parse(s); L = s.split("\n"); R = {}
    for n in t.body:
        nom = n.name if isinstance(n, ast.FunctionDef) else ("=" + ast.unparse(n.targets[0]) if isinstance(n, ast.Assign) else None)
        if nom: R[nom] = (n.lineno - 1, n.end_lineno, "\n".join(L[n.lineno - 1:n.end_lineno]))
    return R
for nom, (_, _, txt) in blocs(N).items():
    B = blocs(S); L = S.split("\n")
    if nom in B: a, b, _ = B[nom]; L[a:b] = txt.split("\n"); print("remplace", nom)
    else:
        i = next(i for i, l in enumerate(L) if "assemblage" in l and l.startswith("# ==")); L[i:i] = txt.split("\n") + ["", ""]; print("ajoute  ", nom)
    S = "\n".join(L)
ast.parse(S); open(f, "w", encoding="utf8", newline="\n").write(S)

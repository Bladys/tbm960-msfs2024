# rempl.py fichier.json : remplacements exacts dans pieces_fus_cabine.py ; [[ancien, nouveau, nombre attendu], ...]
import sys, os, json, ast
ICI = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(ICI, "..", "..", "src", "pieces_fus_cabine.py"); s = open(MOD, encoding="utf8").read()
for a, b, n in json.load(open(sys.argv[1], encoding="utf8")):
    k = s.count(a)
    if k != n: raise SystemExit("attendu %d, trouve %d : %s" % (n, k, a[:90]))
    s = s.replace(a, b)
ast.parse(s); open(MOD, "w", encoding="utf8", newline="\n").write(s); print("ok")

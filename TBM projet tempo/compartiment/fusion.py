"""Remplace dans pieces_alentour.py les fonctions et constantes que redefinissent neuf/nouveau_a.py et neuf/nouveau_b.py."""
import ast, sys, os
SP = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.join(SP, "..", "train", "travail", "capot", "src", "pieces_alentour.py"); CIBLE = os.path.join(SP, "src", "pieces_alentour.py")
base = open(BASE, encoding="utf-8").read(); neuf = open(os.path.join(SP, "neuf", "nouveau_a.py"), encoding="utf-8").read().rstrip() + "\n\n\n" + open(os.path.join(SP, "neuf", "nouveau_b.py"), encoding="utf-8").read().rstrip() + "\n"
noms = lambda n: [n.name] if isinstance(n, ast.FunctionDef) else [x.id for t in n.targets for x in ast.walk(t) if isinstance(x, ast.Name)] if isinstance(n, ast.Assign) else []
N = {x for n in ast.parse(neuf).body for x in noms(n)}; RETIRE = N | {"_corps_caisson", "S_COURROIE"}
L = base.split("\n"); ot = set(); lieu = None; faits = []
for n in ast.parse(base).body:
    q = noms(n)
    if q and set(q) & RETIRE:
        ot |= set(range(n.lineno - 1, n.end_lineno)); faits += q
        if isinstance(n, ast.FunctionDef) and lieu is None:
            lieu = n.lineno - 1
while L[lieu - 1].startswith("#") or not L[lieu - 1].strip():
    lieu -= 1
out = []
for i, l in enumerate(L):
    if i == lieu:
        out += ["", ""] + neuf.rstrip().split("\n") + ["", ""]
    if i not in ot:
        out.append(l)
t = "\n".join(out)
def r(a, b, k=1):
    global t
    assert t.count(a) == k, (t.count(a), a[:70]); t = t.replace(a, b)
i = t.index("for x, y, r_ in ((12.4, -3.4, 1.45)"); j = t.index(" + tuple((*q, .30) for q in PASSAGES_HARNAIS)", i); t = t[:i] + "for x, y, r_ in CLOISON_TUBES" + t[j:]
while "\n\n\n\n" in t: t = t.replace("\n\n\n\n", "\n\n\n")
ast.parse(t); open(CIBLE, "w", encoding="utf-8", newline="\n").write(t); print("remplaces :", sorted(set(faits))); print("nouveaux :", sorted(N - set(faits))); print(len(t.split("\n")), "lignes")

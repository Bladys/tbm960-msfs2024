# -*- coding: utf-8 -*-
"""Remplace ou s'arrete.  python remplace.py <fichier commun> <sortie>
Prend chaque fonction ou ligne a moi dans le fichier commun, verifie que l'ancien texte est exactement celui de ma copie de depart (refonte/tuyaux/avant) et n'y est qu'une fois, met le neuf, verifie la syntaxe, ecrit la sortie."""
import ast, sys, re, os, py_compile
ICI = os.path.dirname(os.path.abspath(__file__)); lire = lambda p: open(p, encoding="utf-8").read()
src, sortie = sys.argv[1:3]; S = lire(src).replace("\r\n", "\n"); A = lire(os.path.join(ICI, "..", "avant", "pieces_alentour.py")).replace("\r\n", "\n")


def neuf(f):
    t = lire(os.path.join(ICI, f)); return t[t.index("# >>> debut\n") + 12:t.index("# <<< fin")].strip("\n") + "\n"


def fonctions(t):
    L = t.split("\n"); d = {}
    for n in ast.parse(t).body:
        if isinstance(n, ast.FunctionDef): d[n.name] = "\n".join(L[n.lineno - 1:n.end_lineno])
    return d


def une(t, a, quoi):
    k = t.count(a)
    if k != 1: raise SystemExit("ARRET : %s trouve %d fois" % (quoi, k))


FA, FS = fonctions(A), fonctions(S); MODULES = [m for m in ("neuf1.py", "neuf2.py", "neuf3.py", "neuf4.py") if os.path.exists(os.path.join(ICI, m))]; faits = []
# lignes : (debut de la ligne ancienne, nouveau texte) dans les fonctions partagees et les constantes
import remplace_lignes as RL
for quoi, a0, a1, b in RL.LIGNES:                                 # a0 : debut unique du morceau ancien, a1 : fin (comprise) ou None pour la ligne entiere
    une(A, a0, "[copie] " + quoi); i = A.index(a0); i = A.rfind("\n", 0, i) + 1 if a1 is None else i; j = A.index("\n", i) if a1 is None else A.index(a1, i) + len(a1); vieux = A[i:j]
    if RL.OPTION.get(quoi) and vieux not in S: print("  deja change par un autre, laisse :", quoi); continue
    une(S, vieux, quoi); S = S.replace(vieux, b); faits.append(quoi)
FS = fonctions(S)
for m in MODULES:
    t = neuf(m); F = fonctions(t); plus = []; L = t.split("\n"); nd = [n for n in ast.parse(t).body]
    for n in nd:
        if not isinstance(n, ast.FunctionDef): print("  hors fonction, laisse :", m, type(n).__name__, n.lineno); continue
        v = "\n".join(L[n.lineno - 1:n.end_lineno])
        if n.name in RL.SAUTE: continue
        if n.name in FS:
            if n.name in RL.LIBRE: pass
            elif FS[n.name] != FA.get(n.name): raise SystemExit("ARRET : %s a change dans le fichier commun depuis ma copie" % n.name)
            une(S, FS[n.name] + "\n", n.name); S = S.replace(FS[n.name] + "\n", v + "\n"); faits.append(n.name)
        else: plus.append(v)
    if plus:                                                      # fonctions nouvelles : avant la premiere fonction du module deja presente, sinon avant l'ancre
        a = RL.ANCRE[m]; une(S, a, "ancre " + m); S = S.replace(a, "\n\n\n".join(plus) + "\n\n\n" + a); faits += ["+ " + re.match(r"def (\w+)", v).group(1) for v in plus]
if "def _sans_bord(" in S: raise SystemExit("ARRET : deja pose")
S = S.rstrip("\n") + "\n\n\n" + neuf("neuf5.py"); faits.append("+ _sans_bord, _fermees")
ast.parse(S); open(sortie, "w", encoding="utf-8", newline="\n").write(S); py_compile.compile(sortie, cfile=sortie + "c", doraise=True); os.remove(sortie + "c")
print("%d changements, %d lignes -> %s" % (len(faits), S.count("\n"), sortie)); print("  " + ", ".join(faits))

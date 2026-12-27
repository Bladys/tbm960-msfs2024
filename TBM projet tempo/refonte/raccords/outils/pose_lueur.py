"""Regle de lumiere de la tablette, dans la copie de travail et dans la source du module. Sans effet si elle y est deja."""
import ast, os, sys
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(R, "..", "cockpit_d", "g3000", "outils")); import lueur_tablette as L
f = os.path.join(R, "tablette", "src", "comportement.py"); t = open(f, encoding="utf-8", newline="").read(); u = L.pose(t); ast.parse(u.replace("\r\n", "\n"))
if u == t: print("deja fait :", f)
else: open(f + ".neuf", "w", encoding="utf-8", newline="").write(u); os.replace(f + ".neuf", f); print("regle posee :", f)

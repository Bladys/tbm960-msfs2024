# arbre d'essai : copie des sources communes a jour + mes fichiers + mes retouches ; rien n'est ecrit dans refonte/avion. usage : python arbre.py <refonte/avion/src> <arbre/src>
import sys, os, shutil, py_compile
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rustines as R
A, B = sys.argv[1:3]; n = 0
for d in ("", "fuselage"):
    a, b = os.path.join(A, d), os.path.join(B, d); os.makedirs(b, exist_ok=True)
    for f in os.listdir(a):
        x, y = os.path.join(a, f), os.path.join(b, f)
        if not os.path.isfile(x) or not f.endswith((".py", ".json", ".npz", ".npy", ".html", ".mjs")) or (d and (f in R.MIENS or f in R.FICHIERS)): continue
        if not os.path.exists(y) or os.path.getmtime(x) != os.path.getmtime(y) or os.path.getsize(x) != os.path.getsize(y): shutil.copy2(x, y); n += 1
for f in R.FICHIERS:
    s = R.applique(f, R.lis(os.path.join(A, "fuselage", f))); s = R.harmonise(s) if f == "finitions.py" else s; y = os.path.join(B, "fuselage", f); open(y, "w", encoding="utf-8", newline="\n").write(s); compile(s, f, "exec")
for f in R.MIENS:
    x = os.path.join(R.SRC, f)
    if os.path.exists(x): s = R.lis(x); compile(s, f, "exec"); shutil.copy2(x, os.path.join(B, "fuselage", f))
print("arbre a jour :", n, "fichiers copies")

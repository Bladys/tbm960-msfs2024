# -*- coding: utf-8 -*-
"""Nombre de cotes des pieces rondes, lu et change dans les sources (arbre syntaxique).
liste(fichier) : [(ligne, fonction Python, appel, nombre, position)] ; change(fichier, {fonction: {ancien: nouveau} ou facteur}, sauf=lignes) reecrit les nombres."""
import ast, os, py_compile, sys
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/avion/src/"
RANG = dict(revolution=1, revx=3, balaye=2, tige=3, tube=4, rond=3, bague=4, bout_tige=3, rondelle=3, cercle=3)


def liste(nom):
    s = open(S + nom, encoding="utf8").read(); L = s.split("\n"); arbre = ast.parse(s); R = []
    for f in arbre.body:
        if not isinstance(f, (ast.FunctionDef, ast.Assign, ast.Expr, ast.For, ast.If)): continue
        for n in ast.walk(f):
            if isinstance(n, ast.Call):
                q = n.func.id if isinstance(n.func, ast.Name) else n.func.attr if isinstance(n.func, ast.Attribute) else None
                if q in RANG:
                    c = n.args[RANG[q]] if len(n.args) > RANG[q] else next((k.value for k in n.keywords if k.arg == "n"), None)
                    if isinstance(c, ast.Constant) and isinstance(c.value, int): R.append((c.lineno, getattr(f, "name", "-"), q, c.value, c.col_offset, c.end_col_offset))
    return s, L, sorted(set(R))


def change(nom, regle, dit=True):
    """regle(fonction, appel, nombre, ligne) -> nouveau nombre."""
    s, L, R = liste(nom); n = 0
    for l, f, q, v, c0, c1 in sorted(R, key=lambda r: (r[0], r[4]), reverse=True):
        w = regle(f, q, v, l)
        if w is None or w == v: continue
        b = L[l - 1].encode("utf8"); assert b[c0:c1] == str(v).encode(), (nom, l, b[c0:c1], v); L[l - 1] = (b[:c0] + str(int(w)).encode() + b[c1:]).decode("utf8"); n += 1
        if dit: print("  %s:%d %s %s %d -> %d" % (nom, l, f, q, v, w))
    f_ = S + nom; open(f_ + ".neuf", "w", encoding="utf8", newline="\n").write("\n".join(L)); py_compile.compile(f_ + ".neuf", cfile=f_ + ".c_", doraise=True); os.remove(f_ + ".c_"); os.replace(f_ + ".neuf", f_); print("fait", nom, n, "nombres")


if __name__ == "__main__":
    for l, f, q, v, _, _ in liste(sys.argv[1])[2]: print(l, f, q, v)

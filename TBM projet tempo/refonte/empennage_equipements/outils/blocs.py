# -*- coding: utf-8 -*-
"""remplace des fonctions entieres d'un module python par celles d'un fichier de retouche.
python blocs.py <module.py> <retouche.py>
Dans la retouche, chaque fonction, classe ou affectation de premier niveau remplace celle du meme nom. Commentaires de commande :
  # @avant nom   le bloc qui suit est nouveau, a poser avant <nom> ;   # @apres nom ;   # @ote nom nom ..."""
import ast, sys, os, py_compile


def blocs(src):
    t = ast.parse(src); L = src.split("\n"); R = []
    for n in t.body:
        d = min([n.lineno] + [x.lineno for x in getattr(n, "decorator_list", [])]); noms = [n.name] if hasattr(n, "name") else [e.id for c in getattr(n, "targets", [getattr(n, "target", None)]) for e in (c.elts if isinstance(c, ast.Tuple) else [c]) if isinstance(e, ast.Name)] if isinstance(n, (ast.Assign, ast.AnnAssign)) else [x.asname or x.name for x in n.names] if isinstance(n, ast.Import) else []
        R.append((noms, d - 1, n.end_lineno))
    return L, R


def main(f, r):
    src = open(f, encoding="utf-8").read(); pat = open(r, encoding="utf-8").read(); L, B = blocs(src); PL, PB = blocs(pat); ou = {n: (a, b) for ns, a, b in B for n in ns}; rem = {}; ins = {}; fait = []
    for i, l in enumerate(PL):
        if l.startswith("# @ote "):
            for n in l[7:].split(): assert n in ou, ("absent", n); a, b = ou[n]; rem[(a, b)] = []; fait.append("- " + n)
    prec = 0
    for ns, a, b in PB:
        cmd = [l for l in PL[prec:a] if l.startswith(("# @avant ", "# @apres "))]; tete = [l for l in PL[prec:a] if l.startswith("#") and not l.startswith("# @")]; txt = PL[a:b]; prec = b
        if not ns: raise SystemExit("bloc sans nom, ligne %d" % (a + 1))
        if cmd:
            c, n = cmd[-1][2:].split(); assert n in ou, ("ancre absente", n); assert not any(x in ou for x in ns), ("existe deja", ns); x, y = ou[n]; ins.setdefault(x if c == "@avant" else y, []).append((c, tete + txt)); fait.append("+ " + ",".join(ns))
        else:
            assert all(x in ou for x in ns), ("inconnu", [x for x in ns if x not in ou]); k = {ou[x] for x in ns}; assert len(k) == 1, ("plusieurs blocs", ns); rem.setdefault(k.pop(), []).extend(txt); fait.append("= " + ",".join(ns))
    out = []; i = 0; R = {a: (b, t) for (a, b), t in rem.items()}
    while i <= len(L):
        for c, t in ins.get(i, []): out += (["", ""] if c == "@apres" else []) + t + (["", ""] if c == "@avant" else [])
        if i == len(L): break
        if i in R:
            b, t = R[i]; out += t; i = b; continue
        out.append(L[i]); i += 1
    s = "\n".join(out)
    while "\n\n\n\n" in s: s = s.replace("\n\n\n\n", "\n\n\n")
    tmp = f + ".neuf.py"; open(tmp, "w", encoding="utf-8", newline="\n").write(s); py_compile.compile(tmp, doraise=True, cfile=tmp + "c"); os.remove(tmp + "c"); os.replace(tmp, f); print("; ".join(fait))


main(*sys.argv[1:3])

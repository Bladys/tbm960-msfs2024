# -*- coding: utf-8 -*-
"""Pose mes fonctions dans un fichier de pieces, « remplace ou s'arrete ».
pose.py <fichier de base> <neuf_X.py> <sortie> [reference=<copie de depart>] [deja=<ma derniere version posee>]
Directives lues dans neuf_X.py, sur la ligne au-dessus d'une definition :  # @avant NOM (insere devant NOM si la definition est nouvelle)   # @tete (apres les import)
Listes facultatives dans neuf_X.py : OTE = [noms a supprimer] ; LIGNES = [(ancien texte, nouveau texte)] a remplacer, chacun present exactement une fois."""
import sys, ast, re
O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); B, N, S = [a for a in sys.argv[1:] if "=" not in a][:3]
lit = lambda f: open(f, encoding="utf-8").read().replace("\r\n", "\n")


def morceaux(t):
    """nom -> (premiere ligne, derniere ligne) des definitions du plus haut niveau (0 = premiere ligne)."""
    D = {}
    for n in ast.parse(t).body:
        noms = [n.name] if isinstance(n, (ast.FunctionDef, ast.ClassDef)) else [x.id for c in n.targets for x in ([c] if isinstance(c, ast.Name) else c.elts if isinstance(c, ast.Tuple) else []) if isinstance(x, ast.Name)] if isinstance(n, ast.Assign) else []
        for m in noms: D.setdefault(m, (n.lineno - 1 - len(getattr(n, "decorator_list", [])), n.end_lineno - 1))
    return D


def pose(base, neuf, ref=None, deja=None):
    b, n = base.split("\n"), neuf.split("\n"); DB, DN = morceaux(base), morceaux(neuf); DR = [(r.split("\n"), morceaux(r)) for r in (ref, deja) if r]; G = {}; exec(compile("\n".join(l for l in n if re.match(r"\s*#|$", l)) + "\n", "x", "exec"), G)
    ote, lignes = [], []
    for x in ast.parse(neuf).body:
        if isinstance(x, ast.Assign) and isinstance(x.targets[0], ast.Name) and x.targets[0].id in ("OTE", "LIGNES"):
            v = ast.literal_eval(x.value); ote, lignes = (v, lignes) if x.targets[0].id == "OTE" else (ote, v)
    ops, tete, fait, vu = [], [], [], set()
    for m, (i, j) in DN.items():
        if m in ("OTE", "LIGNES") or (i, j) in vu: continue
        vu.add((i, j)); txt = n[i:j + 1]
        if m in DB:
            a, c = DB[m]; vieux = "\n".join(b[a:c + 1])
            if vieux == "\n".join(txt): continue
            if DR and not any(m in d and "\n".join(l[d[m][0]:d[m][1] + 1]) == vieux for l, d in DR): sys.exit("ARRET : %s a ete change par un autre depuis ma copie" % m)
            ops.append((a, c + 1, txt)); fait.append(m)
        else:
            d = n[i - 1].strip() if i else ""
            if d.startswith("# @avant"):
                q = d.split()[2]
                if q not in DB: sys.exit("ARRET : ancre %s absente" % q)
                a = DB[q][0]
                while a and b[a - 1].startswith("#"): a -= 1
                ops.append((a, a, txt + ["", ""]))
            else: tete.append(txt)
            fait.append("+" + m)
    for m in ote:
        if m in DB: a, c = DB[m]; c += 1; ops.append((a, c + (2 if c + 1 < len(b) and not b[c].strip() and not b[c + 1].strip() else 0), [])); fait.append("-" + m)
    if tete:
        k = max(x.end_lineno for x in ast.parse(base).body if isinstance(x, (ast.Import, ast.ImportFrom))); ops.append((k, k, ["", ""] + [l for t in tete for l in t + ["", ""]][:-2]))
    for a, c, t in sorted(ops, key=lambda o: (o[0], o[1]), reverse=True): b[a:c] = t
    r = "\n".join(b)
    for v, w in lignes:
        if w and r.count(w) == 1 and r.count(v) == 0: continue
        if not w and deja and r.count(v) == 0: continue      # suppression deja faite
        if r.count(v) != 1: sys.exit("ARRET : ancien texte trouve %d fois : %s" % (r.count(v), v[:110]))
        r = r.replace(v, w); fait.append("~" + v.strip()[:28])
    compile(r, S, "exec"); return r, fait


if __name__ == "__main__":
    r, fait = pose(lit(B), lit(N), lit(O["reference"]) if "reference" in O else None, lit(O["deja"]) if "deja" in O else None); open(S, "w", encoding="utf-8", newline="\n").write(r); print(S.replace("\\", "/").split("/")[-1], len(fait), "changements :", " ".join(fait))

# greffe.py fragment.py [apres=nom] : remplace dans pieces_fus_cabine.py les fonctions et constantes de meme nom que celles du fragment ;
# les nouvelles sont inserees apres `apres` (ou avant l'assemblage). Les commentaires qui precedent un bloc du fragment suivent le bloc.
import ast, sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(ICI, "..", "..", "src", "pieces_fus_cabine.py")
opt = dict(a.split("=", 1) for a in sys.argv[2:]); frag = open(sys.argv[1], encoding="utf8").read(); mod = open(MOD, encoding="utf8").read()


def blocs(txt):
    """[(nom, debut, fin)] des definitions de premier niveau, lignes 0-based, commentaires precedents compris"""
    L = txt.split("\n"); R = []
    for n in ast.parse(txt).body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)): nom = n.name
        elif isinstance(n, ast.Assign): t = n.targets[0]; nom = t.id if isinstance(t, ast.Name) else ",".join(e.id for e in getattr(t, "elts", []) if isinstance(e, ast.Name))
        else: continue
        d = n.lineno - 1
        while d > 0 and L[d - 1].startswith("#") and not L[d - 1].startswith("# ====="): d -= 1
        R.append((nom, d, n.end_lineno))
    return R


Lf = frag.split("\n"); neufs = []; rempl = 0
for nom, d, f in blocs(frag):
    texte = "\n".join(Lf[d:f]); Lm = mod.split("\n"); B = [b for b in blocs(mod) if b[0] == nom]
    if B:
        if len(B) > 1 and texte.startswith("def"): raise SystemExit("double : " + nom)
        _, a, b = B[-1]; Lm[a:b] = [texte]; mod = "\n".join(Lm); rempl += 1
    else: neufs.append((nom, texte, d))
if neufs:
    Lm = mod.split("\n"); titre = [l for l in Lf if l.startswith("# =====")]
    if "apres" in opt: k = [b for b in blocs(mod) if b[0] == opt["apres"]][-1][2]
    else: k = [i for i, l in enumerate(Lm) if l.startswith("# =====") and "assemblage" in l][0]
    S = []
    for i, (nom, t, d) in enumerate(neufs):
        court = not t.lstrip("#").strip().startswith("def") and "\n" not in t and i and "\n" not in neufs[i - 1][1]
        S += ([] if court else ["", ""]) + [t]
    if titre and titre[0] not in mod: S = ["", ""] + [titre[0]] + S[2:]
    if "apres" not in opt: S = S[2:] + ["", ""]
    Lm[k:k] = S; mod = "\n".join(Lm)
ast.parse(mod); open(MOD, "w", encoding="utf8", newline="\n").write(mod); print("remplaces", rempl, "neufs", [n[0] for n in neufs], len(mod.split("\n")), "lignes")

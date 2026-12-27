# -*- coding: utf-8 -*-
"""Remplace des definitions entieres (fonctions, affectations du premier niveau) dans un module de la zone : ecrit a cote, compile, met en place d'un coup.
change(chemin, {"peaux": texte, ...}, apres={"trou_spoiler": texte a ajouter juste apres}, retire=("refends", ...))"""
import ast, os, py_compile


def _bornes(s):
    B = {}
    for n in ast.parse(s).body:
        d = min([n.lineno] + [x.lineno for x in getattr(n, "decorator_list", [])])
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)): B[n.name] = (d, n.end_lineno)
        elif isinstance(n, ast.Assign):
            for t in n.targets:
                for e in (t.elts if isinstance(t, (ast.Tuple, ast.List)) else [t]):
                    if isinstance(e, ast.Name): B.setdefault(e.id, (d, n.end_lineno))
    return B


def change(chemin, neufs=None, apres=None, retire=(), textes=(), essai=False):
    chemin = os.path.abspath(chemin); brut = open(chemin, "rb").read(); crlf = b"\r\n" in brut; s = brut.decode("utf-8").replace("\r\n", "\n"); B = _bornes(s); L = s.split("\n"); E = []
    for k, t in (neufs or {}).items():
        if k not in B: raise SystemExit("ARRET : %s absent de %s" % (k, os.path.basename(chemin)))
        E.append((B[k][0], B[k][1], t.strip("\n").split("\n")))
    for k, t in (apres or {}).items():
        if k not in B: raise SystemExit("ARRET : %s absent de %s" % (k, os.path.basename(chemin)))
        E.append((B[k][1] + 1, B[k][1], t.strip("\n").split("\n")))
    for k in retire:
        if k not in B: raise SystemExit("ARRET : %s absent de %s" % (k, os.path.basename(chemin)))
        E.append((B[k][0], B[k][1], []))
    E.sort(key=lambda e: (e[0], e[1]))
    for a, b in zip(E, E[1:]):
        if b[0] <= a[1]: raise SystemExit("ARRET : definitions qui se chevauchent, lignes %s et %s" % (a[:2], b[:2]))
    for d, f, t in E[::-1]: L[d - 1:f] = t
    s = "\n".join(L)
    for i, (a, b) in enumerate(textes):
        if s.count(a) != 1: raise SystemExit("ARRET : texte %d present %d fois dans %s\n%s" % (i, s.count(a), os.path.basename(chemin), a[:200]))
        s = s.replace(a, b)
    t = chemin + ".ailes_tmp.py"; open(t, "wb").write((s.replace("\n", "\r\n") if crlf else s).encode("utf-8"))
    try: py_compile.compile(t, cfile=t + "c", doraise=True)
    except Exception as e: os.remove(t); raise SystemExit("ARRET : ne compile pas, rien n'est change\n%s" % e)
    os.remove(t + "c")
    if essai: os.remove(t); print("essai bon", os.path.basename(chemin), len(E), "definitions", len(textes), "textes"); return
    if open(chemin, "rb").read() != brut: os.remove(t); raise SystemExit("ARRET : %s a change pendant ce temps, recommencer" % os.path.basename(chemin))
    os.replace(t, chemin); print("change", os.path.basename(chemin), len(E), "definitions", len(textes), "textes")

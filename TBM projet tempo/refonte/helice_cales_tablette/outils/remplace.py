# -*- coding: utf-8 -*-
"""Remplace ou s'arrete, sans jamais laisser un fichier casse : l'ancien texte doit etre exactement une fois dans le fichier.
    from remplace import remplace ; remplace(fichier, [(ancien, nouveau), ...])
Relit juste avant d'ecrire, ecrit a cote, compile, puis os.replace. Si quelqu'un a change le fichier entre-temps, recommence sur le nouveau texte."""
import os, py_compile, time


def remplace(f, L, essais=5):
    for k in range(essais):
        b = open(f, "rb").read(); t = b.decode("utf-8"); crlf = "\r\n" in t; t = t.replace("\r\n", "\n"); fait = 0
        for a, n in L:
            c = t.count(a)
            if c == 0 and n and t.count(n) == 1: fait += 1; continue                      # deja fait
            if c != 1: raise SystemExit("ARRET %s : %d fois : %r" % (f, c, a[:120]))
            t = t.replace(a, n)
        if fait == len(L): print("deja fait", os.path.basename(f)); return
        if crlf: t = t.replace("\n", "\r\n")
        p = f + ".neuf_hct.py" if f.endswith(".py") else f + ".neuf_hct"; open(p, "wb").write(t.encode("utf-8"))
        if f.endswith(".py"): py_compile.compile(p, cfile=p + "c", doraise=True); os.remove(p + "c")
        if open(f, "rb").read() != b: os.remove(p); time.sleep(.5); continue              # change pendant ce temps : on recommence
        os.replace(p, f); print("change", f, len(L), "endroit(s)"); return
    raise SystemExit("ARRET : %s change sans arret" % f)

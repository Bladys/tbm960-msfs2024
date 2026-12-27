# -*- coding: utf-8 -*-
"""Remplacement sur dans un fichier partage : « remplace ou s'arrete ». python remplace.py <fichier> <ancien.txt> <nouveau.txt>  (ou import : remplace(fichier, [(ancien, nouveau), ...]))
Relit juste avant, l'ancien texte doit y etre exactement une fois, ecrit a cote, verifie la syntaxe, puis os.replace."""
import sys, os, py_compile, tempfile
sys.dont_write_bytecode = True


def remplace(f, paires, compte=1):
    t = open(f, "rb").read(); crlf = b"\r\n" in t; s = t.decode("utf-8")
    if crlf: s = s.replace("\r\n", "\n")
    for a, n in paires:
        k = s.count(a)
        if k != compte: raise SystemExit("ARRET : %d fois au lieu de %d dans %s : %r" % (k, compte, os.path.basename(f), a[:90]))
        s = s.replace(a, n)
    b = (s.replace("\n", "\r\n") if crlf else s).encode("utf-8"); g = f + ".q%d" % os.getpid(); open(g, "wb").write(b)
    if f.endswith(".py"):
        try: py_compile.compile(g, cfile=os.path.join(tempfile.gettempdir(), "q%d.pyc" % os.getpid()), doraise=True)
        except py_compile.PyCompileError as e: os.remove(g); raise SystemExit("ARRET, syntaxe : %s" % e)
    if open(f, "rb").read() != t: os.remove(g); raise SystemExit("ARRET : le fichier a change pendant l'ecriture")
    os.replace(g, f); print("ecrit", os.path.basename(f), len(b))


if __name__ == "__main__":
    f, a, n = sys.argv[1:4]; L = lambda q: open(q, encoding="utf-8").read().rstrip("\n"); remplace(f, [(L(a), L(n))])

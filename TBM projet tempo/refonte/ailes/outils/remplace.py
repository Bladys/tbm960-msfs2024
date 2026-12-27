# -*- coding: utf-8 -*-
"""Remplace un texte dans un fichier partage, ou s'arrete : l'ancien texte doit y etre exactement une fois.
Relit le fichier juste avant, ecrit a cote, compile, puis met en place d'un seul coup (os.replace).
usage dans un autre script :  from remplace import remplace ; remplace(chemin, [(ancien, nouveau), ...])"""
import os, py_compile, sys


def remplace(chemin, paires, essai=False):
    chemin = os.path.abspath(chemin); brut = open(chemin, "rb").read(); crlf = b"\r\n" in brut; s = brut.decode("utf-8").replace("\r\n", "\n")
    for i, (a, b) in enumerate(paires):
        n = s.count(a)
        if n != 1: raise SystemExit("ARRET %s : le texte %d est present %d fois, rien n'est ecrit\n%s" % (os.path.basename(chemin), i, n, a[:200]))
        s = s.replace(a, b)
    if essai: print("essai bon", os.path.basename(chemin), len(paires)); return
    t = chemin + ".ailes_tmp.py"; open(t, "wb").write((s.replace("\n", "\r\n") if crlf else s).encode("utf-8"))
    try: py_compile.compile(t, cfile=t + "c", doraise=True)
    except Exception as e: os.remove(t); raise SystemExit("ARRET : ne compile pas, rien n'est change\n%s" % e)
    os.remove(t + "c")
    if open(chemin, "rb").read() != brut: os.remove(t); raise SystemExit("ARRET : %s a change pendant ce temps, recommencer" % os.path.basename(chemin))
    os.replace(t, chemin); print("remplace", os.path.basename(chemin), len(paires), "texte(s)")

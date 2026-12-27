# -*- coding: utf-8 -*-
"""Remplace ou s'arrete : rem.py <fichier source> <fichier de remplacements>. Le second contient des blocs  <<<<\nancien\n====\nnouveau\n>>>>. Verifie que chaque ancien texte y est une seule fois, verifie la syntaxe, puis ecrit d'un coup."""
import sys, os, py_compile, re
S, C = sys.argv[1:3]; t = open(S, "rb").read().decode("utf-8"); crlf = "\r\n" in t; t = t.replace("\r\n", "\n"); B = re.findall(r"<<<<\n(.*?)\n====\n(.*?)\n?>>>>", open(C, encoding="utf-8").read().replace("\r\n", "\n"), re.S); assert B, "aucun bloc"
for i, (a, b) in enumerate(B):
    n = t.count(a); assert n == 1, "bloc %d : %d fois : %s" % (i, n, a[:110]); t = t.replace(a, b)
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "travail"); tmp = os.path.join(D, os.path.basename(S) + ".neuf"); open(tmp, "w", encoding="utf-8", newline="\r\n" if crlf else "\n").write(t); py_compile.compile(tmp, doraise=True, cfile=os.path.join(D, "x.pyc")); os.replace(tmp, S); print("ecrit :", os.path.basename(S), len(B), "remplacements")

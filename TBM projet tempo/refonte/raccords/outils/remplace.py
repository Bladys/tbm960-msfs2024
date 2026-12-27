# -*- coding: utf-8 -*-
"""change(fichier, [(ancien, neuf)]) : chaque ancien texte doit etre la une seule fois, sinon rien n'est ecrit. Garde les fins de ligne."""
import os
def change(f, L):
    t = open(f, encoding="utf-8", newline="").read(); crlf = "\r\n" in t; u = t.replace("\r\n", "\n")
    for a, b in L:
        if b in u and (a not in u or a in b): print("deja fait", os.path.basename(f)); continue
        assert u.count(a) == 1, (f, u.count(a), a[:90]); u = u.replace(a, b)
    if crlf: u = u.replace("\n", "\r\n")
    if u != t: open(f + ".neuf", "w", encoding="utf-8", newline="").write(u); os.replace(f + ".neuf", f); print("corrige", f)

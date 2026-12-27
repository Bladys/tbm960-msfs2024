# -*- coding: utf-8 -*-
"""Donne à la vitre de la tablette la règle de lumière des autres écrans. Sans elle, la vitre éclaire à 20 000 cd/m² jour et nuit.
   lueur_tablette.py TBM960_TABLETTE.xml […]   pose config/tablette_lueur.xml après la règle TABLETTE_ECRAN_VISIBLE ; sans effet si elle y est déjà. Le fichier est relu avant d'être remplacé.
   Dans un programme : import lueur_tablette ; texte = lueur_tablette.pose(texte)"""
import os, sys, xml.dom.minidom
ICI = os.path.dirname(os.path.abspath(__file__)); BLOC = open(os.path.join(ICI, "..", "config", "tablette_lueur.xml"), encoding="utf-8", newline="").read().replace("\r\n", "\n")
MARQUE = '<Component ID="TABLETTE_ECRAN_LUEUR">'; APRES = '<Component ID="TABLETTE_ECRAN_VISIBLE">'


def pose(t):
    if MARQUE in t: return t
    assert t.count(APRES) == 1, "regle TABLETTE_ECRAN_VISIBLE absente ou en double"; assert t.count("<NODE_ID>TBM960_ECRAN_T</NODE_ID>") == 1, "la vitre a deja une autre regle"
    crlf = "\r\n" in t; u = t.replace("\r\n", "\n"); i = u.index("</Component>", u.index(APRES)) + len("</Component>\n"); u = u[:i] + BLOC + u[i:]
    return u.replace("\n", "\r\n") if crlf else u


if __name__ == "__main__":
    for f in sys.argv[1:]:
        t = open(f, encoding="utf-8", newline="").read(); u = pose(t); xml.dom.minidom.parseString(u.encode("utf-8")); assert u.count(MARQUE) == 1
        if u == t: print("déjà fait :", f); continue
        open(f + ".neuf", "w", encoding="utf-8", newline="").write(u); os.replace(f + ".neuf", f); print("règle posée :", f)

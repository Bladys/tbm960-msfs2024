# -*- coding: utf-8 -*-
"""Composants des quatre modeles contre ceux du modele d'un seul bloc : meme texte, commentaire compris, chacun une seule fois. python compare_comportements.py [dossier des xml ; sans lui : le texte que le script ecrirait]"""
import os, re, sys
ICI = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(ICI, "..", "avion"); sys.path[:0] = [os.path.join(A, "src", "fuselage"), os.path.join(A, "src")]; sys.dont_write_bytecode = True
import decoupe as DC


def composants(x):
    """(commentaire qui precede, identifiant, texte) dans l'ordre"""
    x = x.split("</LODS>")[-1]; L, note = [], None
    for m in re.finditer(r"[ \t]*<!--(.*?)-->|[ \t]*<Component ID=\"(\w+)\">.*?</Component>|[ \t]*(<Include[^>]*/>)", x, re.S):
        if m.group(1) is not None: note = m.group(1).strip()
        else: L.append((note, m.group(2) or m.group(3), m.group(0).strip())); note = None
    return L


ref = composants(open(os.path.join(A, "reference_model", "TBM960_FUSELAGE.xml"), encoding="utf-8").read())
if len(sys.argv) > 1: N = {m: composants(open(os.path.join(sys.argv[1], m + ".xml"), encoding="utf-8").read()) for m in DC.MODELES}
else: import comportements as C, comportements_fus; N = {m: composants(C.TETE + C.MODELES[m]) for m in DC.MODELES}
R = {n: (a, t) for a, n, t in ref if not n.startswith("<")}; vus, faux = {}, []
for m in DC.MODELES:
    print("%-17s %2d composants : %s" % (m, sum(not n.startswith("<") for _, n, _ in N[m]), ", ".join(n for _, n, _ in N[m] if not n.startswith("<"))))
    if [n for _, n, _ in N[m] if n.startswith("<")] != [n for _, n, _ in ref if n.startswith("<")]: faux.append(m + " : en-tete different")
    for a, n, t in N[m]:
        if n.startswith("<"): continue
        vus.setdefault(n, []).append(m)
        if n not in R: faux.append("%s en trop dans %s" % (n, m))
        elif R[n] != (a, t): faux.append("%s different : %s" % (n, m))
faux += ["%s perdu" % n for n in R if n not in vus] + ["%s dans %s" % (n, l) for n, l in vus.items() if len(l) > 1 and n != "CONFIG"]
print("COMPORTEMENTS :", "identiques a la reference, %d composants repartis" % len(R) if not faux else "\n  ".join(["differences"] + faux)); sys.exit(bool(faux))

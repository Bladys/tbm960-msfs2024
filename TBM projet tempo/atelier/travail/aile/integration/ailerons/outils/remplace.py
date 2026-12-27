# remplace des passages exacts dans un fichier source, ou s'arrete : chaque ancien texte doit s'y trouver une seule fois ; ecriture dans un fichier voisin puis echange
import os, sys
def applique(fichier, couples):
    s = open(fichier, encoding="utf-8").read(); t = s
    for i, (a, b) in enumerate(couples):
        n = t.count(a)
        if n != 1: raise SystemExit("ARRET : passage %d trouve %d fois dans %s\n%s" % (i, n, fichier, a[:200]))
        t = t.replace(a, b)
    if open(fichier, encoding="utf-8").read() != s: raise SystemExit("ARRET : le fichier a change pendant le travail")
    open(fichier + ".tmp_ailerons", "w", encoding="utf-8", newline="").write(t); os.replace(fichier + ".tmp_ailerons", fichier); print("ecrit", os.path.basename(fichier), len(couples), "passages")

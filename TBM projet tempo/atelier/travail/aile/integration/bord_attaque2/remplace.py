"""remplace ou s'arrete : python remplace.py fichier modifs.py   (modifs.py definit M = [(ancien, nouveau), ...]) ; relit juste avant d'ecrire, chaque ancien texte doit y etre une seule fois, verifie que le resultat se compile, ecrit a cote puis os.replace"""
import sys, os, runpy
f, m = sys.argv[1:3]; M = runpy.run_path(m)["M"]
def fait(s):
    for i, (a, b) in enumerate(M):
        n = s.count(a)
        if n != 1: sys.exit("ARRET, rien d'ecrit : modification %d, l'ancien texte est present %d fois : %r" % (i, n, a[:160]))
        s = s.replace(a, b)
    return s
s = open(f, encoding="utf-8", newline="").read(); r = fait(s); compile(r, f, "exec"); t = f + ".neuf_ba2"
with open(t, "w", encoding="utf-8", newline="") as h: h.write(r)
if open(f, encoding="utf-8", newline="").read() != s: os.remove(t); sys.exit("ARRET : le fichier a change pendant l'operation, relancer")
os.replace(t, f); print("%s : %d modification(s)" % (os.path.basename(f), len(M)))

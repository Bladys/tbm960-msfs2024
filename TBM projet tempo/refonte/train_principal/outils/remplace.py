# -*- coding: utf-8 -*-
"""remplace.py <fichier> <regles.py> [essai] : « remplace ou s'arrete ».
regles.py definit R = [(ancien, nouveau), ...] ; chaque ancien texte doit etre exactement une fois dans le fichier relu a l'instant (ou deja remplace : alors rien).
Ecrit a cote, py_compile, puis os.replace. essai : verifie sans ecrire."""
import sys, os, py_compile, runpy, tempfile, time
f, regles = sys.argv[1], sys.argv[2]; essai = "essai" in sys.argv[3:]
R = runpy.run_path(regles)["R"]
octets = open(f, "rb").read(); crlf = b"\r\n" in octets; t = octets.decode("utf-8").replace("\r\n", "\n"); n0 = t; fait = deja = 0
for i, (a, b) in enumerate(R):
    k = t.count(a)
    if k == 1 and not (b and a in b and t.count(b) == 1): t = t.replace(a, b); fait += 1
    elif b and t.count(b) >= 1: deja += 1
    else: print("ARRET : regle %d, ancien texte present %d fois : %r" % (i, k, a[:110])); sys.exit(1)
if t == n0: print("rien a changer (%d deja faites)" % deja); sys.exit(0)
if essai: print("essai : %d a faire, %d deja faites" % (fait, deja)); sys.exit(0)
tmp = "%s.tp_%d.py" % (f, os.getpid())
open(tmp, "wb").write((t.replace("\n", "\r\n") if crlf else t).encode("utf-8"))
try: py_compile.compile(tmp, cfile=tmp + "c", doraise=True)
except Exception as x: os.remove(tmp); print("ARRET : ne compile pas :", x); sys.exit(2)
os.remove(tmp + "c")
if open(f, "rb").read() != octets: os.remove(tmp); print("ARRET : le fichier a change pendant le travail, recommencer"); sys.exit(3)
for _ in range(20):
    try: os.replace(tmp, f); break
    except PermissionError: time.sleep(.3)
else: os.remove(tmp); print("ARRET : fichier occupe"); sys.exit(4)
print("ecrit : %s ; %d remplacements, %d deja faits" % (os.path.basename(f), fait, deja))

# -*- coding: utf-8 -*-
"""Met en place mes fonctions dans pieces_alentour.py et mes etiquettes dans decors.py : remplace ou s'arrete.  python installe.py <src commun> <src du banc, deja construit et verifie>"""
import sys, os, subprocess, py_compile, shutil, time
C, B = sys.argv[1:3]; ICI = os.path.dirname(os.path.abspath(__file__)); lire = lambda p: open(p, "rb").read().replace(b"\r\n", b"\n")
for nom, outil in (("pieces_alentour.py", "remplace.py"), ("decors.py", "pose_decors.py")):
    p = os.path.join(C, nom); v = p + ".tuyaux_neuf"; avant = lire(p)
    if avant == lire(os.path.join(B, nom)): print(nom, "deja en place"); continue
    r = subprocess.run([sys.executable, "-X", "utf8", "-B", os.path.join(ICI, outil), p, v], capture_output=True, text=True, encoding="utf-8"); print(r.stdout[-400:], r.stderr[-800:])
    if r.returncode: sys.exit("ARRET : %s non applique" % nom)
    if lire(v) != lire(os.path.join(B, nom)): os.remove(v); sys.exit("ARRET : le fichier commun %s a change depuis la construction du banc ; reconstruire" % nom)
    py_compile.compile(v, cfile=v + "c", doraise=True); os.remove(v + "c")
    if lire(p) != avant: os.remove(v); sys.exit("ARRET : %s vient de changer" % nom)
    shutil.copy2(p, os.path.join(ICI, "..", "avant", nom + time.strftime(".%d_%H%M%S"))); os.replace(v, p); print(nom, "en place", time.strftime("%H:%M:%S"))

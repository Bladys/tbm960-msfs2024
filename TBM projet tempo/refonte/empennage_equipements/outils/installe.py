# -*- coding: utf-8 -*-
"""installe mes modules dans le dossier partagé : « remplace ou s'arrête ».  installe.py <dossier de ma zone> <dossier partagé> empennage|equipements|atlas|dessins ...
Un module n'est remplacé que si le fichier partagé est encore celui du départ (avant/) ou la dernière version que j'ai posée (posee/)."""
import sys, os, shutil, py_compile, tempfile, filecmp
sys.dont_write_bytecode = True; Z, S = sys.argv[1:3]; P = os.path.join(Z, "posee"); os.makedirs(P, exist_ok=True); sys.path.insert(0, os.path.join(Z, "outils")); from remplace import remplace
lit = lambda f: open(f, "rb").read().replace(b"\r\n", b"\n")
for q in sys.argv[3:]:
    if q in ("empennage", "equipements"):
        n = "pieces_fus_%s.py" % q; neuf, but = os.path.join(Z, "src", "fuselage", n), os.path.join(S, n); a = lit(but); connus = [f for f in (os.path.join(Z, "avant", n), os.path.join(P, n)) if os.path.exists(f)]
        if a == lit(neuf): print(n, "déjà posé"); continue
        if not any(a == lit(f) for f in connus): raise SystemExit("ARRÊT : %s a été changé par quelqu'un d'autre" % n)
        g = but + ".q%d" % os.getpid(); shutil.copyfile(neuf, g); py_compile.compile(g, cfile=os.path.join(tempfile.gettempdir(), "qi%d.pyc" % os.getpid()), doraise=True)
        if lit(but) != a: os.remove(g); raise SystemExit("ARRÊT : le fichier a changé pendant l'écriture")
        os.replace(g, but); shutil.copyfile(neuf, os.path.join(P, n)); print("posé", n, os.path.getsize(but))
    elif q == "atlas":
        f = os.path.join(S, "atlas.py"); t = open(f, encoding="utf-8").read()
        if "paires.setdefault" in t: print("atlas.py déjà prêt"); continue
        remplace(f, [("etir = []; part = {}; minces = 0\n", "etir = []; part = {}; minces = 0; paires = {}      # paires : places deja prises par la premiere piece d'une paire symetrique (propriete « miroir », meme nom pour les deux cotes)\n"), ("/ np.maximum(AU, 1e-9)); cle = {}\n", "/ np.maximum(AU, 1e-9)); cle = paires.setdefault(o[\"miroir\"], {}) if o.get(\"miroir\") else {}\n")])
    elif q == "dessins":
        f = os.path.join(S, "dessins_fus_equipements.py"); t = open(f, encoding="utf-8").read()
        if "police(B, .270)" in t: print("dessins déjà prêts"); continue
        remplace(f, [("police(B, .235), blanc, 0, -.985, 1.285, 59)", "police(B, .270), blanc, 0, -.985, 1.300, 62)")])
    else: raise SystemExit("inconnu : " + q)

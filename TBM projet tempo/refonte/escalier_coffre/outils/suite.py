# -*- coding: utf-8 -*-
"""Enchaine plusieurs scripts dans un seul Blender : une seule place dans la file commune.
bl suite.py <liste.txt> [cle=valeur ...]      une ligne par script : <script> <arguments> ; '#' : ligne ignoree ; {cle} est remplace par sa valeur ; chaque sortie est aussi rangee dans <liste>.log"""
import types, sys, os, shlex, runpy, time, traceback, datetime
A = sys.argv[sys.argv.index("--") + 1:]; D = dict(a.split("=", 1) for a in A[1:]); _f = types.ModuleType('file_attente'); _f.entre = lambda *a, **k: 0; sys.modules['file_attente'] = _f; T0 = time.time(); chemin0 = list(sys.path); mods0 = set(sys.modules)
for l in open(A[0], encoding="utf-8").read().splitlines():
    l = l.strip()
    if not l or l.startswith("#"): continue
    for k, v in D.items(): l = l.replace("{" + k + "}", v)
    a = shlex.split(l); sys.path[:] = [os.path.dirname(a[0])] + chemin0; sys.argv = ["blender", "--background", "--python", a[0], "--"] + a[1:]; t = time.time(); print("=== %s %s" % (os.path.basename(a[0]), " ".join(a[1:])[:200]), datetime.datetime.now().strftime("%H:%M:%S"), flush=True)
    for m in [m for m in sys.modules if m not in mods0]:                          # modules du projet : relus a chaque script, rien ne reste d'un fichier ferme
        f = getattr(sys.modules[m], "__file__", None) or ""
        if "refonte" in f.replace("\\", "/"): del sys.modules[m]
    try: runpy.run_path(a[0], run_name="__main__")
    except SystemExit as e: print("fin demandee :", e, flush=True)
    except BaseException: traceback.print_exc(); print("ECHEC de", a[0], flush=True)
    sys.stdout.flush(); print("--- %.0f s" % (time.time() - t), flush=True)
print("SUITE FINIE en %.0f s" % (time.time() - T0), flush=True)

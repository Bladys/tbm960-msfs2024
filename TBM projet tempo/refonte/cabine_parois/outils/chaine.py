# -*- coding: utf-8 -*-
"""Plusieurs scripts a la suite dans UN seul Blender (une seule attente dans la file). bl chaine.py <plan.json> <dossier des journaux>
plan : [["nom", "script.py", "arg", ...], ["!nom", "programme.exe", "arg", ...], ["env", "ATLAS=1024"], ...] ; il est relu apres chaque etape : on peut y ajouter la suite. « ! » = programme exterieur. « ?nom » : un echec n'arrete pas la suite.
Chaque etape ecrit directement dans <dossier>/<nom>.log ; l'avancement est dans <plan>.log."""
import faulthandler, sys, os, json, time, runpy, subprocess, traceback, bpy
PLAN, J = sys.argv[sys.argv.index("--") + 1:][:2]; M0 = set(sys.modules); P0 = list(sys.path); fait = 0; LOG = open(PLAN[:-5] + ".log", "a", encoding="utf-8")
def dit(t): LOG.write("%s %s\n" % (time.strftime("%H:%M:%S"), t)); LOG.flush()
PILE = open(os.path.join(J, "pile.txt"), "w"); dit("=== depart")
while True:
    L = json.load(open(PLAN, encoding="utf-8"))
    if fait >= len(L): break
    q = [str(x) for x in L[fait]]; fait += 1; nom = q[0].strip("!?")
    if nom == "env": os.environ.update(a.split("=", 1) for a in q[1:]); continue
    sys.stdout.flush(); sys.stderr.flush(); d = os.open(os.path.join(J, nom + ".log"), os.O_WRONLY | os.O_CREAT | os.O_TRUNC); os.dup2(d, 1); os.dup2(d, 2); os.close(d); t = time.time(); r = "ok"; PILE.write("\n##### %s\n" % nom); PILE.flush(); faulthandler.dump_traceback_later(150, repeat=True, file=PILE)
    try:
        if q[0].startswith("!"): p = subprocess.run(q[1:], stdin=subprocess.DEVNULL, stdout=1, stderr=2); r = "ok" if p.returncode == 0 else "ECHEC %d" % p.returncode
        else:
            for m in [m for m, x in list(sys.modules.items()) if m not in M0 and "/refonte/" in str(getattr(x, "__file__", None) or "").replace("\\", "/").lower()]: del sys.modules[m]
            sys.path[:] = [os.path.dirname(q[1])] + P0; sys.argv = ["blender", "--background", "--python", q[1], "--", *q[2:]]; runpy.run_path(q[1], run_name="__main__")
    except SystemExit as e: r = "ok" if e.code in (None, 0) else "ECHEC sortie %s" % str(e.code)[:300]
    except BaseException: traceback.print_exc(); r = "ECHEC"
    faulthandler.cancel_dump_traceback_later(); sys.stdout.flush(); sys.stderr.flush(); dit("%s : %s en %.0f s" % (nom, r, time.time() - t))
    if r != "ok" and "?" not in q[0]: 
        dit("ARRET : 5 minutes pour corriger, puis toucher au plan"); m = os.path.getmtime(PLAN); q = 0
        while os.path.getmtime(PLAN) == m and q < 300: time.sleep(3); q += 3
        if q >= 300: break
        fait -= 1; dit("reprise")
dit("=== fin"); os._exit(0)

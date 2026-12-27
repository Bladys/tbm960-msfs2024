# -*- coding: utf-8 -*-
"""Plusieurs etapes dans un seul Blender : une seule place dans la file d'attente au lieu de quatre.   bl enchaine.py <plan.json>
plan : liste de {journal, script, args, python (etape lancee par le python du projet, hors de Blender), env}. S'arrete a la premiere erreur, sauf si l'etape porte "libre"."""
import sys, os, json, time, runpy, subprocess, traceback
PLAN = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8")); PY = os.environ.get("PY_PROJET", ""); garde = set(sys.modules) | {"file_attente"}; chemin = list(sys.path); ecran = os.dup(1); dit = lambda s: os.write(ecran, (s + "\n").encode())
for e in PLAN:
    t = time.time(); os.makedirs(os.path.dirname(e["journal"]), exist_ok=True); sys.stdout.flush(); f = os.open(e["journal"], os.O_CREAT | os.O_TRUNC | os.O_WRONLY); os.dup2(f, 1); os.dup2(f, 2); os.close(f); ok = True; os.environ.update(e.get("env", {}))
    if e.get("python"): ok = subprocess.run([PY, "-X", "utf8", "-B", e["script"]] + e["args"], stdout=1, stderr=2, stdin=subprocess.DEVNULL).returncode == 0
    else:
        for m in [m for m in sys.modules if m not in garde and (getattr(sys.modules[m], "__file__", None) or "").replace("\\", "/").lower().find("refonte/") >= 0]: del sys.modules[m]      # chaque etape recharge les fichiers du projet
        sys.path[:] = [os.path.dirname(e["script"])] + chemin; sys.argv = ["blender", "--"] + e["args"]
        try: runpy.run_path(e["script"], run_name="__main__")
        except SystemExit as x: ok = not x.code
        except BaseException: traceback.print_exc(); ok = False
    sys.stdout.flush(); sys.stderr.flush(); dit("%s %s en %.0f s, %s" % (time.strftime("%H:%M:%S"), os.path.basename(e["journal"]), time.time() - t, "bien" if ok else "ERREUR"))
    if not ok and not e.get("libre"): dit("ARRET"); break
dit("TOUR FINI")

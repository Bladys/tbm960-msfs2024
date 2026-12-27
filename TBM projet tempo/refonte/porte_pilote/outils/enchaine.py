# -*- coding: utf-8 -*-
"""Plusieurs etapes dans un seul Blender : une seule place dans la file d'attente au lieu d'une par etape.   bl enchaine.py <etapes.json>
etapes.json : liste de {"nom", "script" ou "commande" (liste, programme sans Blender), "args", "log", "stop" : 1 si une erreur arrete tout}. Entre deux etapes, attend la fin d'un essai en jeu (PAUSE_JEU)."""
import sys, os, json, time, runpy, contextlib, traceback, subprocess, tempfile
sys.dont_write_bytecode = True
import bpy
REF = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); E = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8")); VIDE = os.path.join(REF, "essais", "porte_pilote", "vide.blend")
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=VIDE, check_existing=False); base, chemin = set(sys.modules), list(sys.path); ici = os.getcwd()
for e in E:
    while os.path.exists(os.path.join(REF, "PAUSE_JEU")): time.sleep(5)
    t = time.time(); code = 0; log = open(e["log"], "w", encoding="utf-8", errors="replace"); os.environ.update(e.get("env", {}))
    if "commande" in e: code = subprocess.run(e["commande"], stdout=log, stderr=subprocess.STDOUT).returncode
    else:
        for m in [m for m in sys.modules if m not in base and m != "file_attente"]:
            f = getattr(sys.modules[m], "__file__", None) or ""
            if "refonte" in f.replace("\\", "/"): del sys.modules[m]
        bpy.ops.wm.open_mainfile(filepath=VIDE); sys.path[:] = chemin; sys.argv = ["blender", "--background", "--", *e.get("args", [])]; os.chdir(ici)
        with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
            try: runpy.run_path(e["script"], run_name="__main__")
            except SystemExit as x: code = x.code if isinstance(x.code, int) else (0 if x.code is None else 1); print("" if isinstance(x.code, int) or x.code is None else x.code)
            except BaseException: traceback.print_exc(); code = 9
    log.close(); print("%s : code %s, %.0f s, %s" % (e["nom"], code, time.time() - t, time.strftime("%H:%M:%S")), flush=True)
    if code and e.get("stop"): print("ARRET"); break

# -*- coding: utf-8 -*-
"""Plusieurs scripts Blender a la suite dans UN seul Blender (la machine n'en laisse tourner que six : chaque lancement attend sa place). Le plan est relu apres chaque etape : on peut y ajouter la suite.
bl chaine_cm.py <plan.json>     plan : [["nom", "script.py", "arg", ...], ["py:nom", "script.py", ...], ["env", "ATLAS=4096", "FACES=1"], ...] ; journaux : essais/cables_moteur/journaux/<n>_<nom>.log et chaine.log"""
import sys, os, json, time, runpy, subprocess, traceback, bpy
PLAN = sys.argv[sys.argv.index("--") + 1]; Z = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); E = os.path.normpath(Z + "/../../essais/cables_moteur").replace("\\", "/"); J = E + "/journaux"; PY = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/venv/Scripts/python.exe"
base = set(sys.modules); chemin0 = list(sys.path); VIDE = E + "/vide.blend"; bpy.ops.wm.save_as_mainfile(filepath=VIDE); LOG = open(J + "/chaine.log", "a", encoding="utf-8"); fait = 0
def dit(t): LOG.write("%s %s\n" % (time.strftime("%H:%M:%S"), t)); LOG.flush()
dit("=== depart, " + os.path.basename(PLAN))
while True:
    L = json.load(open(PLAN, encoding="utf-8"))
    if fait >= len(L): break
    q = [str(x) for x in L[fait]]; fait += 1
    if q[0] == "env":
        for a in q[1:]:
            k, v = a.split("=", 1); os.environ.pop(k, None) if v == "" else os.environ.__setitem__(k, v)
        continue
    sys.stdout.flush(); sys.stderr.flush(); f = "%s/%02d_%s.log" % (J, fait, q[0].replace("py:", "")); d = os.open(f, os.O_WRONLY | os.O_CREAT | os.O_TRUNC); os.dup2(d, 1); os.dup2(d, 2); os.close(d); t = time.time(); r = "ok"
    try:
        if q[0].startswith("py:"):
            p = subprocess.run([PY, "-X", "utf8", "-B", *q[1:]], stdout=1, stderr=2, cwd=Z); r = "ok" if p.returncode == 0 else "ECHEC %d" % p.returncode
        else:
            for m in [m for m, x in list(sys.modules.items()) if m not in base and "/refonte/" in str(getattr(x, "__file__", None) or "").replace("\\", "/").lower()]: del sys.modules[m]
            sys.path[:] = chemin0; bpy.ops.wm.open_mainfile(filepath=VIDE); sys.argv = ["blender", "--background", "--python", q[1], "--", *q[2:]]
            runpy.run_path(q[1], run_name="__main__")
    except SystemExit as e: r = "ok" if e.code in (None, 0) else "ECHEC sortie %s" % e.code
    except BaseException: traceback.print_exc(); r = "ECHEC"
    sys.stdout.flush(); sys.stderr.flush(); dit("%s : %s en %.0f s" % (q[0], r, time.time() - t))
dit("=== fin")

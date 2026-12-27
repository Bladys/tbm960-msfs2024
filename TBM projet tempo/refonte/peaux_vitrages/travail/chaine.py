# -*- coding: utf-8 -*-
"""enchaine plusieurs programmes dans UN seul Blender (une seule place dans la file).  bl chaine.py <etapes.json>
etapes : [["b", "script.py", "arg", ...], ["p", "python.exe", "script", ...], ...]   b = dans ce Blender ; p = programme a part. S'arrete a la premiere erreur, sauf etape "b?" ou "p?"."""
import sys, json, time, runpy, subprocess, traceback, os, gc
sys.dont_write_bytecode = True
E = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf8")); tete = sys.argv[:sys.argv.index("--") + 1]; ch = list(sys.path)
for e in E:
    k, s, a = e[0], e[1], e[2:]; t = time.time(); print("=== %s %s" % (time.strftime("%H:%M:%S"), os.path.basename(s if k[0] == "b" else next(x for x in a if x.endswith(".py")))), flush=True); ok = True
    if k[0] == "p": ok = subprocess.run([s] + a, stdin=subprocess.DEVNULL).returncode == 0
    else:
        [sys.modules.pop(n) for n, m in list(sys.modules.items()) if n != "__main__" and "/refonte/" in (getattr(m, "__file__", None) or "").replace(os.sep, "/").lower() and "site-packages" not in m.__file__]      # modules corriges depuis : les relire
        sys.argv = tete + a; sys.path[:] = [os.path.dirname(s)] + ch
        try: runpy.run_path(s, run_name="__main__")
        except SystemExit as x: ok = not x.code; print("sortie", x.code)
        except BaseException: traceback.print_exc(); sys.stderr.flush(); ok = False
        gc.collect()
    print("--- %s en %.0f s %s" % (time.strftime("%H:%M:%S"), time.time() - t, "" if ok else "ECHEC"), flush=True)
    if not ok and not k.endswith("?"): break
print("CHAINE FINIE", flush=True); sys.stdout.flush(); os._exit(0)

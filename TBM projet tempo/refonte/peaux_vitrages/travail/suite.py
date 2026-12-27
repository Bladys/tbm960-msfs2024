# crochet lu en tete de vues_pv.py : si travail/suite.json existe, ses etapes passent d'abord, dans le Blender deja ouvert (une seule place dans la file) ; journal travail/journaux/suite.log, ecrit au fur et a mesure
import os, sys, json, time, runpy, subprocess, traceback, gc
def oublie():
    """un Blender qui reste ouvert garde en memoire les modules deja lus : sans cet oubli, une piece corrigee entre deux constructions n'est pas prise en compte."""
    for n, m in list(sys.modules.items()):
        f = (getattr(m, "__file__", None) or "").replace(os.sep, "/").lower()
        if "/refonte/" in f and "site-packages" not in f and n not in ("suite", "__main__"): del sys.modules[n]


def passe(W):
    s = os.path.join(W, "suite.json")
    if not os.path.exists(s): return
    E = json.load(open(s, encoding="utf8")); os.replace(s, s + ".fait"); av, pa = list(sys.argv), list(sys.path); tete = av[:av.index("--") + 1]; sys.stdout.flush(); f = open(os.path.join(W, "journaux", "suite.log"), "ab", 0); vieux = [os.dup(1), os.dup(2)]; os.dup2(f.fileno(), 1); os.dup2(f.fileno(), 2)
    try:
        for e in E:
            k, p, a = e[0], e[1], e[2:]; t = time.time(); print("=== %s %s %s" % (time.strftime("%H:%M:%S"), os.path.basename(p), " ".join(os.path.basename(x) for x in a)[:150]), flush=True); ok = True
            if k[0] == "p": ok = subprocess.run([p] + a, stdin=subprocess.DEVNULL).returncode == 0
            else:
                oublie(); sys.argv = tete + a; sys.path[:] = [os.path.dirname(p)] + pa
                try: runpy.run_path(p, run_name="__main__")
                except SystemExit as x: ok = not x.code; print("sortie", x.code)
                except BaseException: traceback.print_exc(); ok = False
                gc.collect()
            sys.stdout.flush(); sys.stderr.flush(); print("--- %s en %.0f s %s" % (time.strftime("%H:%M:%S"), time.time() - t, "" if ok else "ECHEC"), flush=True)
            if not ok and not k.endswith("?"): break
        print("SUITE FINIE", flush=True)
    finally: os.dup2(vieux[0], 1); os.dup2(vieux[1], 2); sys.argv = av; sys.path[:] = pa

# -*- coding: utf-8 -*-
"""suite.py <etapes.json> : plusieurs etapes de l'atelier dans UN seul Blender (une seule place dans la file d'attente de la machine).
etapes = [["nom", "script.py", "arg", ...], ...] ; "copie" : ["nom", "copie", "source", "destination"] ; un journal par etape, <dossier du json>/<nom>.log ; s'arrete a la premiere erreur."""
import sys, os, json, time, runpy, traceback, shutil, glob, io
import bpy
sys.dont_write_bytecode = True; F = sys.argv[sys.argv.index("--") + 1]; L = json.load(open(F, encoding="utf-8")); D = os.path.dirname(os.path.abspath(F)); PROG = sys.argv[0]; VRAI = os._exit; T0 = time.time()
class Fin(BaseException): pass
def _fin(code=0): raise Fin(code)
os._exit = _fin; import atexit; FINAL = atexit._run_exitfuncs; atexit._run_exitfuncs = lambda: None      # les programmes de l'atelier finissent par la : cela detruirait le contexte de Blender pour l'etape suivante
def vide():      # pas de open_mainfile ici : relu deux fois dans un meme script, il fait tomber Blender
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "vide.blend"), compress=True)      # le fichier courant ne doit plus etre un module : on ne peut pas relire le fichier courant comme bibliotheque
bpy.context.preferences.filepaths.save_version = 0; GARDE = set(sys.modules); CHEMINS = list(sys.path); ok = True
class Deux(io.TextIOBase):
    def __init__(s, a, b): s.a, s.b = a, b
    def write(s, t): s.a.write(t); s.b.write(t); s.b.flush(); return len(t)
    def flush(s): s.a.flush(); s.b.flush()
for E in L:
    nom, script, args = E[0], E[1], E[2:]; t = time.time(); vrai = sys.stdout; j = open(os.path.join(D, nom + ".log"), "w", encoding="utf-8"); sys.stdout = Deux(vrai, j); code = 0; print("### %s %s" % (nom, time.strftime("%H:%M:%S")), flush=True)
    try:
        if script == "copie":
            for f in glob.glob(args[0]): shutil.copy2(f, args[1])
        elif script == "env": os.environ.update(a.split("=", 1) for a in args)
        elif script == "efface":
            for g in args: [os.remove(f) for f in glob.glob(g)]
        elif script == "python":      # programme sans Blender : dans le Python du projet, pendant que ce Blender garde la place
            vide(); r = __import__("subprocess").run([os.environ["PY"], "-X", "utf8", "-B", *args], capture_output=True, text=True, encoding="utf-8", errors="replace"); print(r.stdout[-6000:], r.stderr[-3000:]); code = r.returncode
        else:
            while os.path.exists("H:/TBM 980/TBM 960/TBM projet tempo/refonte/PAUSE_JEU"): time.sleep(3)
            vide(); sys.path[:] = CHEMINS; sys.argv = [PROG, "--"] + args; runpy.run_path(script, run_name="__main__")
    except (Fin, SystemExit) as x: code = x.args[0] if x.args else 0; code = code or 0
    except BaseException: traceback.print_exc(file=sys.stdout); code = 1
    print("### %s %s, %.0f s" % (nom, "ERREUR %s" % code if code else "fait", time.time() - t), flush=True); sys.stdout = vrai; j.close()
    for m in set(sys.modules) - GARDE:
        f = getattr(sys.modules[m], "__file__", None) or ""
        if "refonte" in f.replace("\\", "/") and m != "file_attente": del sys.modules[m]      # chaque etape relit ses propres modules
    if code: ok = False; break
print("SUITE %s, %.0f s" % ("finie" if ok else "ARRETEE", time.time() - T0), flush=True); sys.stdout.flush(); FINAL(); VRAI(0 if ok else 9)

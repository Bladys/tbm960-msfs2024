# -*- coding: utf-8 -*-
"""suite.py <etapes.json> : plusieurs etapes de l'atelier dans UN seul Blender (une seule place dans la file d'attente de la machine).
etapes = [["nom", "script.py", "arg", ...], ...] ; "copie" : ["nom", "copie", "source", "destination"] ; un journal par etape, <dossier du json>/<nom>.log ; s'arrete a la premiere erreur."""
import sys, os, json, time, runpy, traceback, shutil, glob, io
import bpy
sys.dont_write_bytecode = True; F = sys.argv[sys.argv.index("--") + 1]; L = json.load(open(F, encoding="utf-8")); D = os.path.dirname(os.path.abspath(F)); PROG = sys.argv[0]; VRAI = os._exit; T0 = time.time()
class Fin(BaseException): pass
def _fin(code=0): raise Fin(code)
os._exit = _fin
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True); VIDE = os.path.join(D, "vide_%d.blend" % os.getpid()); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=VIDE, compress=True); GARDE = set(sys.modules); CHEMINS = list(sys.path); ok = True
class Deux(io.TextIOBase):
    def __init__(s, a, b): s.a, s.b = a, b
    def write(s, t): s.a.write(t); s.b.write(t); s.b.flush(); return len(t)
    def flush(s): s.a.flush(); s.b.flush()
for E in L:
    nom, script, args = E[0], E[1], E[2:]; t = time.time(); vrai = sys.stdout; j = open(os.path.join(D, nom + ".log"), "w", encoding="utf-8"); sys.stdout = Deux(vrai, j); code = 0; print("### %s %s" % (nom, time.strftime("%H:%M:%S")), flush=True)
    try:
        if script == "cmd":
            import subprocess; r = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT); print(r.stdout.decode("utf-8", "replace")[-6000:]); code = r.returncode
        elif script == "copie":
            for f in glob.glob(args[0]): shutil.copy2(f, args[1])
        else:
            bpy.ops.wm.open_mainfile(filepath=VIDE); sys.path[:] = CHEMINS; sys.argv = [PROG, "--"] + args; runpy.run_path(script, run_name="__main__")
    except (Fin, SystemExit) as x: code = x.args[0] if x.args else 0; code = code or 0
    except BaseException: traceback.print_exc(file=sys.stdout); code = 1
    print("### %s %s, %.0f s" % (nom, "ERREUR %s" % code if code else "fait", time.time() - t), flush=True); sys.stdout = vrai; j.close()
    for m in set(sys.modules) - GARDE:
        f = getattr(sys.modules[m], "__file__", None) or ""
        if "refonte" in f.replace("\\", "/") and m != "file_attente": del sys.modules[m]      # chaque etape relit ses propres modules
    if code: ok = False; break
try: os.remove(VIDE)
except OSError: pass
print("SUITE %s, %.0f s" % ("finie" if ok else "ARRETEE", time.time() - T0), flush=True); sys.stdout.flush(); VRAI(0 if ok else 9)

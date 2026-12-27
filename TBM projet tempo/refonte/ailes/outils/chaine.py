# -*- coding: utf-8 -*-
"""Toute la suite d'un essai des ailes dans UN SEUL Blender (une seule place dans la file d'attente) : modules, reunion, cuisson, peinture, etiquettes, fichier fini, export, vues.
bl chaine.py -- <dossier d'essai> etape etape ...
  d:peau,saumon   dessins des etiquettes de ces modules        m:peau,saumon   construit ces modules        c   reunit la famille et range les planches
  u:WYX  cuit      p:WYX  peint      e  etiquettes      f  TBM960_AILES.blend      x[:tout]  export dans projet/model      v:repos,pres@<dossier>  vues (voir_z.py)      s:prog.py|arg|arg  un programme de controle ($TR = dossier d'essai)
Chaque etape lance le programme de l'atelier tel quel. Les programmes sans Blender (peindre, etiquettes, dessiner) tournent dans le Python du projet pendant que ce Blender attend, vide."""
import sys, os, time, subprocess, glob, traceback
import bpy
A = sys.argv[sys.argv.index("--") + 1:]; TR = A[0].rstrip("/"); ICI = os.path.dirname(os.path.abspath(__file__)); RAC = os.path.abspath(os.path.join(ICI, "..", "..")); W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; CO = W + "/refonte/atelier/commun"; PY = W + "/venv/Scripts/python.exe"; PAUSE = os.path.join(RAC, "PAUSE_JEU")
os.makedirs(TR + "/journaux", exist_ok=True); SU = open(TR + "/journaux/suite.log", "a", encoding="utf-8", buffering=1); T0 = time.time()
def dit(*a): s = " ".join(map(str, a)); print(s, flush=True); SU.write(s + "\n")
def h(x): dit("%s %s" % (x, time.strftime("%H:%M:%S")))


def lance(script, *args):
    """le programme tel quel, comme s'il etait lance seul"""
    while os.path.exists(PAUSE): time.sleep(5)
    s = open(script, encoding="utf-8").read().replace("import atexit; atexit._run_exitfuncs(); os._exit(0)", "raise SystemExit(0)"); av = sys.argv; sys.argv = ["blender", "--", *args]
    try: exec(compile(s, script, "exec"), {"__name__": "__main__", "__file__": script})
    except SystemExit as e:
        if e.code: raise RuntimeError("%s : code %s" % (script, e.code))
    finally: sys.argv = av


def vide():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.data.orphans_purge(do_recursive=True)
    if '/modules/' in bpy.data.filepath.replace('\\', '/'): bpy.ops.wm.save_as_mainfile(filepath=TR + '/vide.blend')      # un module reste ouvert ne peut plus etre relu par la reunion


def python(*args):
    while os.path.exists(PAUSE): time.sleep(5)
    r = subprocess.run([PY, "-X", "utf8", "-B", *args], capture_output=True, text=True, encoding="utf-8", errors="replace"); print(r.stdout[-6000:], r.stderr[-3000:], flush=True)
    for l in [l for l in r.stdout.split("\n") if l.strip()][-2:]: dit("  " + l[:220])
    if r.returncode: raise RuntimeError("%s : code %d\n%s" % (args[0], r.returncode, r.stderr[-1500:]))


dit("=== chaine", TR.split("/")[-1], *A[1:], "ATLAS=" + os.environ.get("ATLAS", "?"), time.strftime("%H:%M:%S")); TEX = TR + "/projet/texture"; os.makedirs(TEX, exist_ok=True); os.makedirs(TR + "/modules", exist_ok=True)
sys.path.insert(0, CO); import chemin, famille as FA
try:
    for e in A[1:]:
        c, _, r = e.partition(":")
        if c == "d":
            for m in r.split(","): python(CO + "/dessiner.py", m)
            h("dessine")
        elif c == "m":
            for m in r.split(","):
                f = TR + "/modules/mod_%s.blend" % m; t = time.time(); lance(CO + "/construire.py", TR, "module=" + m, "dans=" + TR + "/modules"); vide()
                if not os.path.exists(f) or os.path.getmtime(f) < t - 2: raise RuntimeError("module pas range : " + m)
                h("module %s %.0f s" % (m, time.time() - t))
        elif c == "c": lance(CO + "/construire.py", TR, "pieces=" + TR + "/modules"); [dit("  %s %.2f px/po" % (k, bpy.context.scene[k])) for k in bpy.context.scene.keys() if k.startswith("ppi_")]; h("reuni"); vide()
        elif c == "u": lance(CO + "/cuire.py", TR, r); h("cuit"); vide()
        elif c == "p":
            for l, n, t in FA.ATLAS:
                if l in r:
                    for q in ("ALBD", "COMP", "NORM"): [os.remove(f) for f in glob.glob(TEX + "/TBM960_%s_%s.png" % (n, q))]
            python(CO + "/peindre.py", TR, TEX, r); h("peint")
        elif c == "e": [os.remove(f) for f in glob.glob(TEX + "/TBM960_*ETIQUETTES_*.png")]; python(CO + "/etiquettes.py", TR, TEX); h("etiquettes")
        elif c == "f": lance(CO + "/finaliser.py", TR, TR + "/projet"); h("fini"); vide()
        elif c == "x":                                                              # x:vu garde les faces vues de l'essai precedent (memes pieces, memes nombres de faces : une heure de rayons evitee)
            import numpy as np; garde = np.load
            if r == "vu":
                class Meme(str):
                    __hash__ = str.__hash__
                    def __eq__(self, o): return True
                    def __str__(self): return self
                class Vieux(dict): files = property(lambda self: list(self))
                def charge(f, *k, **o):
                    z = garde(f, *k, **o)
                    if "visibles_" not in str(f): return z
                    d = Vieux({n: z[n] for n in z.files}); d["signature"] = Meme("vieux"); return d
                np.load = charge; r = ""
            try: lance(CO + "/exporter.py", TR + "/projet", TR + "/cache", *([r] if r else []))
            finally: np.load = garde
            h("exporte"); vide()
        elif c == "v":
            l, _, dos = r.partition("@"); lance(ICI + "/voir_z.py", TR + "/projet/TBM960_AILES.blend", dos or (RAC + "/ailes/images/essai"), "lots=" + l, "taille=1300", "ech=32", "avec=" + chemin.DOSSIER.replace("\\", "/") + "/references/avion.blend"); h("vues " + l); vide()
        elif c == "s":                                                              # un de mes programmes de controle, arguments separes par des barres ; un echec n'arrete pas la suite
            q = r.split("|"); print("--- " + r[:300], flush=True)
            try: lance(q[0].replace("CO/", CO + "/") if q[0].startswith("CO/") or ":" in q[0] else ICI + "/" + q[0], *[x.replace("$TR", TR) for x in q[1:]])
            except Exception as x: traceback.print_exc(); dit("  controle rate", q[0], str(x)[:160])
            h("controle " + q[0]); vide()
        else: raise RuntimeError("etape inconnue " + e)
    h("FIN en %.0f min" % ((time.time() - T0) / 60))
except BaseException as e:
    traceback.print_exc(); dit("ECHEC", type(e).__name__, str(e)[:300], time.strftime("%H:%M:%S")); sys.stdout.flush(); os._exit(1)

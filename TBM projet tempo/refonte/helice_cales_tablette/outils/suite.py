# -*- coding: utf-8 -*-
"""Plusieurs scripts Blender a la file dans un seul Blender : une seule attente dans la file commune au lieu d'une par etape.
blender ... --python suite.py -- <liste.json>      liste = [{"nom", "groupe", "py": script Blender, "args": [...]} ou {"nom", "groupe", "cmd": [programme, ...]}, avec "env": {...}, "journal": fichier]
Chaque etape repart du fichier de demarrage et de modules neufs. Une etape en echec arrete son groupe, pas les autres groupes."""
import sys, os, json, runpy, subprocess, tempfile, time, traceback
import bpy
L = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8")); T0 = time.time(); BIN = sys.argv[0]; CHEMINS = list(sys.path); ENV = dict(os.environ); DEP = os.path.join(tempfile.gettempdir(), "depart_hct_%d.blend" % os.getpid()); bpy.ops.wm.save_as_mainfile(filepath=DEP, copy=True); ORI = [os.dup(1), os.dup(2)]; rates = set()
ICI = ("tbm projet tempo", "scratchpad/refonte", "scratchpad\\refonte")


def sortie(c=0): raise SystemExit(c)


import atexit; atexit._run_exitfuncs = lambda: None      # appele par un script avant os._exit : effacerait les fonctions internes de Blender
os._exit = sortie      # plusieurs scripts finissent par os._exit : ils ne doivent finir que leur etape
def dit(*a): sys.stdout.flush(); sys.stderr.flush(); os.write(ORI[0], (" ".join(str(x) for x in a) + "\n").encode("utf-8", "replace"))


ETAT = sys.argv[sys.argv.index("--") + 1] + ".fait"; FAIT = json.load(open(ETAT)) if os.path.exists(ETAT) else {}      # etapes deja faites : une suite relancee reprend apres elles ; un arret brutal deux fois sur la meme etape condamne son groupe
def note(): json.dump(FAIT, open(ETAT, "w"))


for i, e in enumerate(L):
    k = str(i)
    if FAIT.get(k) == "fait": continue
    if FAIT.get(k) in ("echec", "commence2"): rates.add(e["groupe"])
    if e["groupe"] in rates: dit("saute", e["nom"]); continue
    while os.path.exists("H:/TBM 980/TBM 960/TBM projet tempo/refonte/PAUSE_JEU"): time.sleep(3)
    FAIT[k] = "commence2" if FAIT.get(k) == "commence" else "commence"; note(); t = time.time(); f = open(e["journal"], "wb"); sys.stdout.flush(); sys.stderr.flush(); os.dup2(f.fileno(), 1); os.dup2(f.fileno(), 2); ok = True; os.environ.clear(); os.environ.update(ENV); os.environ.update(e.get("env", {})); os.environ["SANS_FILE"] = "1"
    try:
        if "cmd" in e: r = subprocess.run(e["cmd"], stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT); ok = r.returncode == 0
        else:
            bpy.ops.wm.open_mainfile(filepath=DEP); sys.path[:] = CHEMINS
            for m in [m for m, v in list(sys.modules.items()) if any(k in str(getattr(v, "__file__", "") or "").lower() for k in ICI)]: del sys.modules[m]
            sys.argv = [BIN, "--background", "--python", e["py"], "--"] + e.get("args", []); runpy.run_path(e["py"], run_name="__main__")
    except SystemExit as x: ok = x.code in (None, 0)
    except BaseException: traceback.print_exc(); ok = False
    sys.stdout.flush(); sys.stderr.flush(); os.dup2(ORI[0], 1); os.dup2(ORI[1], 2); f.close(); dit("%s %-22s %5.0f s, %s" % ("fait " if ok else "ECHEC", e["groupe"] + "/" + e["nom"], time.time() - t, time.strftime("%H:%M:%S")))
    FAIT[k] = "fait" if ok else "echec"; note()
    if not ok: rates.add(e["groupe"])
os.remove(DEP); dit("suite finie en %.0f s" % (time.time() - T0), "echecs : %s" % sorted(rates) if rates else "sans echec")

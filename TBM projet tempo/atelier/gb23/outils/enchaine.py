# -*- coding: utf-8 -*-
"""Exécute plusieurs outils de l'atelier l'un après l'autre dans le même Blender : une seule attente dans la file de la machine.
    blender --background --python enchaine.py -- <dossier des journaux> <nom> <script.py> [arguments] --- <nom> <script.py> [arguments] --- ...
Un journal <nom>.log par outil. Une erreur arrête la suite, sauf avec le nom précédé de « - ». env:NOM=valeur devant le script : variable d'environnement pour cet outil seul. etc:<texte> après : le journal doit contenir ce texte, sinon c'est une erreur. gpu:1 : l'outil calcule sur la carte graphique, il attend que le jeu soit fermé et garde.sh arrête ce Blender si le jeu s'ouvre pendant ce temps. cmd:<programme> à la place du script : programme extérieur (peinture). argv:nu : l'outil lit ses arguments comme un programme Python ordinaire."""
import sys, os, io, time, traceback, contextlib, subprocess
ICI = os.path.dirname(os.path.abspath(__file__)); CO = os.path.normpath(os.path.join(ICI, "..", "..", "commun")); sys.path.insert(0, CO); sys.dont_write_bytecode = True
import atexit, bpy, chemin, file_attente                                                      # la place est prise une fois pour toutes
A = sys.argv[sys.argv.index("--") + 1:]; J = A[0]; os.makedirs(J, exist_ok=True); L = [[]]; tete = sys.argv[:sys.argv.index("--") + 1]; chemins = list(sys.path); racine = os.path.normcase(os.path.normpath(os.path.join(CO, "..")))
for x in A[1:]:
    if x == "---": L.append([])
    else: L[-1].append(x)
def jeu(): return b"flightsimulator" in subprocess.run(["C:/Windows/System32/tasklist.exe"], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL).stdout.lower()
GPU = os.path.join(J, "gpu_en_cours.txt")
GARDES = {"chemin", "file_attente", "__main__"}
def sort(c=0): raise SystemExit(c)


atexit._run_exitfuncs = lambda: None                                              # construire.py les appelle avant de finir : elles démontent Blender
bpy.context.preferences.filepaths.save_version = 0; VIDE = os.path.join(J, "vide_%d.blend" % os.getpid()); bpy.ops.wm.save_as_mainfile(filepath=VIDE, copy=True)      # fichier de départ, rouvert avant chaque outil
os._exit = sort                                                                  # certains outils finissent brutalement : ici la suite doit continuer
for q in [q for q in L if q]:
    nom, q = q[0], q[1:]; ENV = [x[4:].split("=", 1) for x in q if x.startswith("env:")]; DOIT = [x[4:] for x in q if x.startswith("etc:")]; script, *args = [x for x in q if not x.startswith(("env:", "etc:", "gpu:")) and x != "argv:nu"]; libre, nom = nom.startswith("-"), nom.lstrip("-")
    t0 = time.time(); avant = {k: os.environ.get(k) for k, _ in ENV}; os.environ.update(dict(ENV)); sys.path[:] = [os.path.dirname(os.path.abspath(script))] + chemins; sys.argv = ([script] if "argv:nu" in q else tete) + args; f = os.path.join(J, nom + ".log"); etat = "fini"
    for k in [k for k, m in list(sys.modules.items()) if k not in GARDES and os.path.normcase(os.path.normpath(getattr(m, "__file__", None) or "")).startswith(racine)]: del sys.modules[k]      # chaque outil relit ses modules : aucun état laissé par le précédent
    if "gpu:1" in q:
        if jeu(): print("le jeu tourne :", nom, "attend sa fermeture", flush=True)
        while jeu() and time.time() - t0 < 600: time.sleep(12)
        if jeu(): print("ARRET avant %s : le jeu tourne encore, la place est rendue" % nom, flush=True); break
        open(GPU, "w").write(str(os.getpid()))
    if script.startswith("cmd:"):
        with open(f, "w", encoding="utf-8") as s: c = subprocess.run([script[4:]] + args, stdin=subprocess.DEVNULL, stdout=s, stderr=subprocess.STDOUT).returncode
        print("%s : %s, %.0f s" % (nom, "fini" if c == 0 else "ERREUR %d" % c, time.time() - t0), flush=True)
        if c and not libre: print("ARRET", flush=True); break
        continue
    with open(f, "w", encoding="utf-8", buffering=1) as s, contextlib.redirect_stdout(s), contextlib.redirect_stderr(s):
        try:
            bpy.ops.wm.open_mainfile(filepath=VIDE); exec(compile(open(script, encoding="utf-8").read(), script, "exec"), {"__name__": "__main__", "__file__": script, "__builtins__": __builtins__})
        except SystemExit as e: etat = "sorti (%s)" % e.code
        except BaseException: traceback.print_exc(); etat = "ERREUR"
    os.path.exists(GPU) and os.remove(GPU)
    for k, v in avant.items(): os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
    texte = open(f, encoding="utf-8").read(); etat = "ERREUR, texte attendu absent" if etat != "ERREUR" and not all(x in texte for x in DOIT) else etat; print("%s : %s, %.0f s, %d lignes" % (nom, etat, time.time() - t0, texte.count("\n")), flush=True)
    if etat.startswith("ERREUR") and not libre: print("ARRET : " + " | ".join(texte.strip().splitlines()[-3:])[:400], flush=True); break
else: print("FIN enchaine", flush=True)
os.path.exists(VIDE) and os.remove(VIDE)

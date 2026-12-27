# -*- coding: utf-8 -*-
"""bl lot.py <liste.txt> : enchaine plusieurs scripts dans une seule ouverture de Blender. Une ligne : script argument argument... ; py script ... : python ordinaire ; @ remplace le dossier barre_capot, & le dossier refonte."""
import sys, os, runpy, traceback, time
sys.dont_write_bytecode = True
if os.environ.get("LOT_LOG"):                             # la fonction bl retient la sortie jusqu'a la fin : on l'ecrit ici directement
    _f = os.open(os.environ["LOT_LOG"], os.O_WRONLY | os.O_CREAT | os.O_TRUNC); os.dup2(_f, 1); os.dup2(_f, 2)
ICI = os.path.dirname(os.path.abspath(__file__)); Z = os.path.dirname(ICI); R = os.path.dirname(Z); i = sys.argv.index("--"); base, L = sys.argv[:i + 1], open(sys.argv[i + 1], encoding="utf-8").read().splitlines()
for l in L:
    a = [x.replace("@", Z).replace("&", R) for x in l.split("#")[0].split()]
    if not a: continue
    print("=== %s" % " ".join(os.path.basename(x) for x in a), flush=True); t = time.time(); sys.argv = base + a[1:]
    if a[0] == "py":                                    # py script arguments : python ordinaire (peinture des planches), PY du fichier env.sh
        import subprocess; r = subprocess.run([os.environ["PYW"], "-X", "utf8", "-B"] + a[1:], capture_output=True, text=True, encoding="utf-8", errors="replace"); print(("\n".join((r.stdout + r.stderr).splitlines()[-4:]))[:1500], "code", r.returncode, "%.0f s" % (time.time() - t), flush=True)
        if r.returncode: print("ARRET DU LOT", flush=True); break
        continue
    try: runpy.run_path(a[0], run_name="__main__")
    except SystemExit as e:
        print("sortie", e.code)
        if e.code: print("ARRET DU LOT"); break
    except BaseException: traceback.print_exc(); print("ARRET DU LOT", flush=True); break                 # une etape ratee rendrait fausses toutes les suivantes
    print("--- %.0f s" % (time.time() - t), flush=True)

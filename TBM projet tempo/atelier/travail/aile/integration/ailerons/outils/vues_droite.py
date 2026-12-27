# l'aile DROITE comme finaliser.py la fabrique : copie retournee de chaque piece commune ou propre a la droite (commun/miroir.py), vue a sa vraie place, x < 0 ; arguments : <blend> <dossier> <vues.json> [vues=...]
import sys, os, json
CO = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path[:0] = [CO, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
a = sys.argv[sys.argv.index("--") + 1:]; VS = json.load(open(a[2], encoding="utf-8")); choix = [x[5:].split(",") for x in a[3:] if x.startswith("vues=")]; choix = choix[0] if choix else None
sys.argv = sys.argv[:sys.argv.index("--") + 1] + a[:2] + [x for x in a[3:] if not x.startswith("vues=")]
__file__ = os.path.join(CO, "voir.py"); src = open(__file__, encoding="utf-8").read(); exec(compile(src, __file__, "exec"))
import miroir as MI
GRIS = None; pose(K.lit("")); N = []
for o in list(PIECES):
    c = o.get("cote", ""); o.hide_render = True
    if c == "g": continue
    d = o.copy(); d.data = o.data.copy(); bpy.context.scene.collection.objects.link(d); d.parent = None; d.matrix_world = o.matrix_world.copy(); r = MI.maillage(d.data, o["atlas"] == "E"); d.hide_render = False; N.append((r, d.name))
print("copies", len(N), "pire part de normales a l'envers", max(N))
for v in VS:
    if choix and v["nom"] not in choix: continue
    for k in ("ortho", "taille", "ech", "focale", "ratio"):
        if k in v: Q[k] = v[k]
        else: Q.pop(k, None)
    vue(v["nom"], v["centre"], v["dir"], v["large"])
print("FIN", flush=True); import atexit; atexit._run_exitfuncs(); os._exit(0)

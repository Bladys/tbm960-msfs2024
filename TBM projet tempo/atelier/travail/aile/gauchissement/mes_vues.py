# plusieurs vues libres dans une seule ouverture de Blender : reprend commun/voir.py ; arguments : <blend> <dossier> <vues.json> [avec=...]
import sys, os, json
CO = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path[:0] = [CO, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
a = sys.argv[sys.argv.index("--") + 1:]; VS = json.load(open(a[2], encoding="utf-8")); choix = [x[5:].split(",") for x in a[3:] if x.startswith("vues=")]; choix = choix[0] if choix else None
sys.argv = sys.argv[:sys.argv.index("--") + 1] + a[:2] + [x for x in a[3:] if not x.startswith("vues=")]
__file__ = os.path.join(CO, "voir.py"); src = open(__file__, encoding="utf-8").read(); exec(compile(src, __file__, "exec"))
GRIS = None
for v in VS:
    if choix and v["nom"] not in choix: continue
    COTE = v.get("cote", "g"); seul, cache = v.get("seul"), v.get("cache", "")
    for o in PIECES:
        o.hide_render = bool(seul and not choisi(o, seul.split(","))) or bool(cache and choisi(o, cache.split(","))) or o.get("cote", "") not in ("", COTE); o["vu"] = 0 if o.hide_render else 1
    pose(K.lit(v.get("etat", "")))
    for k in ("ortho", "taille", "ech", "focale", "ratio"):
        if k in v: Q[k] = v[k]
        else: Q.pop(k, None)
    if "photo" in v:      # camera calee sur une photo : photo=cam_x.json, cadre=[x0, y0, x1, y1] en pixels de la photo ; symetrique : l'aile droite de la photo, vue comme si elle etait a gauche (image a retourner)
        c = json.load(open(os.path.join(os.path.dirname(a[2]), v["photo"]))); x0, y0, x1, y1 = v["cadre"]; w, h = x1 - x0, y1 - y0; W = int(Q.get("taille", 1600)); H = int(round(W * h / w)); k = w / W; R = Matrix(c["R"]); pos = Vector(c["pos"]); f = c["f"]; cx, cy = c["w"] / 2, c["h"] / 2
        N = (VB3 @ R.transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); N.translation = (VB3 @ pos) * IN; cam.matrix_world = N; cam.data.type = "PERSP"; cam.data.clip_end = 1e4
        cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = f / w * 36; cam.data.shift_x = .5 - (cx - x0) / w; cam.data.shift_y = ((cy - y0) - H * k / 2) / w; ce = Vector(v["centre"]); lumiere(ce, Vector(v["jour"]) if "jour" in v else (pos - ce).normalized(), v["large"]); rend(os.path.join(OUT, v["nom"] + ".png"), W, H); continue
    vue(v["nom"], v["centre"], v["dir"], v["large"])
print("FIN", flush=True); import atexit; atexit._run_exitfuncs(); os._exit(0)

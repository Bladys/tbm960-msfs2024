# plusieurs vues libres en une seule ouverture : liste dans un fichier texte, une vue par ligne : nom | centre | dir | large | etat | seul= | cache= | taille | ortho
import sys, os
CO = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path.insert(0, CO); A_ = sys.argv[sys.argv.index("--") + 1:]; LISTE = A_[2]; EXTRA = A_[3:]
sys.argv = sys.argv[:sys.argv.index("--")] + ["--", A_[0], A_[1]] + EXTRA
__file__ = os.path.join(CO, "voir.py"); src = open(__file__, encoding="utf8").read(); exec(compile(src, __file__, "exec"), globals())
VU0 = {o.name: o["vu"] for o in PIECES}
for l in open(LISTE, encoding="utf8"):
    l = l.strip()
    if not l or l.startswith("#"): continue
    c = [z.strip() for z in l.split("|")] + [""] * 9; nom, ce, di, la, et, seul, cache, taille, ort = c[:9]
    for o in PIECES: o["vu"] = 0 if (VU0[o.name] == 0 or (seul and not choisi(o, seul.split(","))) or (cache and choisi(o, cache.split(",")))) else 1; o.hide_render = not o["vu"]
    pose(K.lit(et)); Q["taille"] = taille or "900"; Q.pop("ortho", None)
    if ort: Q["ortho"] = "1"
    vue(nom, [float(x) for x in ce.split(",")], [float(x) for x in di.split(",")], float(la))

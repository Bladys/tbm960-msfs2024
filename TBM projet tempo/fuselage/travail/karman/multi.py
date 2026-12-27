# plusieurs vues libres en un seul chargement : -- <blend> <dossier> [options voir_fus] V nom:x,y,a:dx,dy,da:large[:etat[:cache]] ...
import sys, os
A = sys.argv[sys.argv.index("--") + 1:]; i = A.index("V"); VUES = A[i + 1:]; f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/voir_fus.py"; sys.argv = sys.argv[:sys.argv.index("--") + 1] + A[:i]; __file__ = f
exec(compile(open(f, encoding="utf-8").read(), f, "exec"))
for v in VUES:
    q = v.split(":"); c, d = ([float(x) for x in s.split(",")] for s in q[1:3]); et = q[4].replace("=", ":") if len(q) > 4 else ""
    pose(K.lit(et)); ca = q[5].split(",") if len(q) > 5 and q[5] else []; se = q[6].split(",") if len(q) > 6 and q[6] else []
    for o in PIECES: o.hide_render = bool((ca and choisi(o, ca)) or (se and not choisi(o, se)))
    vue(q[0], c, d, float(q[3]), ratio=float(Q.get("ratio", .72)))

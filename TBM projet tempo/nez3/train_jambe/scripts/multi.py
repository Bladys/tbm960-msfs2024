# -*- coding: utf-8 -*-
"""Plusieurs vues libres en un seul lancement de Blender, avec les reglages de voir_train.py.
blender --python multi.py -- <blend> <dossier> taille=1172 ech=40 [photos=...] V=nom|cx,cy,cz|dx,dy,dz|large|caches(noms separes par des virgules)|etat ; ...   (centre et direction dans le repere T de la jambe)"""
import sys
SRC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/train_jambe/src/voir_train.py"
G = globals(); G["__file__"] = SRC
exec(compile(open(SRC, encoding="utf-8").read(), SRC, "exec"), G)
FIN0 = {o.name: o.hide_render for o in PIECES}
for a in Q.get("V", "").split(";"):
    a = a.strip()
    if not a:
        continue
    p = a.split("|") + ["", "", ""]; c, d = ([float(x) for x in p[i].split(",")] for i in (1, 2)); L = [n for n in p[4].split(",") if n]
    e = [x for x in p[5].split(",") if x] or ["1", "0", "0", "0"]; pose((float(e[0]), None if e[1] == "air" else float(e[1]), float(e[2]), float(e[3])))
    for o in PIECES:
        o.hide_render = FIN0[o.name] or (bool(L) and choisi(o, L))
    vue(p[0], K.t(*c), K.dt(*d), float(p[3]))

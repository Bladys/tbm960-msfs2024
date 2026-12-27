# -*- coding: utf-8 -*-
"""plusieurs vues rapprochees en une fois : pres.py -- fichier.blend dossier v=nom:cx:cy:ca:dx:dy:da:large[:etat[:piece+piece cachees]],... [options de voir.py]"""
import sys
CO = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"
sys.path.insert(0, CO); g = globals(); g["__file__"] = CO + "/voir.py"; exec(compile(open(CO + "/voir.py", encoding="utf8").read(), CO + "/voir.py", "exec"), g)
for spec in Q["v"].split(","):
    k = spec.split(":"); n = k[0]; x = list(map(float, k[1:8])); et = k[8].replace("=", ":").replace("+", ",") if len(k) > 8 else ""; ca = k[9].split("+") if len(k) > 9 else []
    for o in PIECES:
        o.matrix_world = REPOS[o.name]; o["vu"] = 0 if (o.get("cote", "") not in ("", COTE) or (ca and choisi(o, ca))) else 1; o.hide_render = not o["vu"]
    pose(K.lit(et)); vue("p_" + n, x[:3], x[3:6], x[6])
if "rayons" in Q:                                                              # objets rencontres le long de la visee de quelques pixels de la derniere vue : rayons=px:py+px:py (pixels de l'image rendue)
    dg = bpy.context.evaluated_depsgraph_get(); W, H = SC.render.resolution_x, SC.render.resolution_y; fr = cam.data.view_frame(scene=SC); m = cam.matrix_world; o0 = m.translation; tl, tr, bl = [next(v for v in fr if (v.x > 0) == sx and (v.y > 0) == sy) for sx, sy in ((False, True), (True, True), (False, False))]
    for s in Q["rayons"].split("+"):
        px, py = map(float, s.split(":")); d = (m.to_3x3() @ (tl + (tr - tl) * (px / W) + (bl - tl) * (py / H))).normalized(); p = o0.copy(); L = []
        for _ in range(4):
            ok, loc, nn, fi, ob, _m = SC.ray_cast(dg, p, d)
            if not ok: L.append("rien"); break
            q = loc / IN; L.append("%s (%.2f, %.2f, %.2f)%s" % (ob.name, q.x, q.z, -q.y, " dos" if nn.dot(d) > 0 else "")); p = loc + d * 2e-5
        print("RAYON", s, " -> ", " | ".join(L))

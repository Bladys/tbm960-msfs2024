import os
f = "refonte/train_avant/outils/voir.py"; s = open(f, encoding="utf8").read()
R = [
('  gris=1  taille=1200  ech=48', '  niveau=1                 le fichier est TBM960_TRAIN_EXPORT.blend : montre ce niveau de detail, train pose\n  loin=8,10,13             a ces distances (m), exactement a l\'echelle de l\'ecran du joueur (1440 points de haut), 3/4 avant gauche puis droit ; loin_large=640\n  gris=1  taille=1200  ech=48'),
('PIECES = [o for o in SC.objects if o.type == "MESH" and "os" in o]\n', '''PIECES = [o for o in SC.objects if o.type == "MESH" and "os" in o] if "niveau" not in Q else []
if "niveau" in Q:                                                                   # un niveau du fichier d'export : poses lues dans ses animations, avion pose et roue droite
    import mouvement_train as MV
    from squelette import courbes
    garde = {o.name for c in bpy.data.collections if c.name.startswith("TBM960_TRAIN_LOD" + Q["niveau"]) for o in c.all_objects}
    for o in SC.objects:
        if o.type == "MESH": o.hide_render = o.name not in garde or o.name.startswith(("ROUE_FLOUE", "ROUE_COLLISION"))
        an = o.animation_data
        if o.name in garde and an and an.action:
            im = MV.STATIQUE if an.action.name == "TRAIN_AVANT" else 0; L = {(c.data_path, c.array_index): c.evaluate(im) for c in courbes(an.action, an.action_slot) } if False else None
            SC.frame_set(int(round(im))); m = (o.location.copy(), o.rotation_quaternion.copy()); o["pose"] = [*m[0], *m[1]]
    for o in SC.objects:
        if "pose" in o: p = list(o["pose"]); o.animation_data_clear(); o.location = p[:3]; o.rotation_quaternion = p[3:]
    n = sum(len(o.data.loop_triangles) for o in SC.objects if o.type == "MESH" and not o.hide_render and (o.data.calc_loop_triangles() or 1)); print("niveau %s : %d triangles montres" % (Q["niveau"], n), flush=True)
'''),
('if "photos" in Q:\n', '''for d in Q.get("loin", "").split(","):
    if d:
        pose(ETAT); L = int(Q.get("loin_large", 640)); F = 1590.0                        # un pixel a la distance d vaut d / F metres (champ de vision du joueur, mesure sur sa capture)
        for cote, s in (("g", 1), ("d", -1)):
            c = np.array([0, -36., -52.]); v = np.array([s * .62, .19, .76]); v /= np.linalg.norm(v); place(c + v * float(d) / IN, c, 36 * F / L); lumiere(c, v, 60); rend(os.path.join(OUT, PRE + "loin%s_%s.png" % (d, cote)), L, int(L * .8))
if "photos" in Q:
'''),
]
for a, b in R:
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
s = s.replace(' L = {(c.data_path, c.array_index): c.evaluate(im) for c in courbes(an.action, an.action_slot) } if False else None\n', '\n').replace("    from squelette import courbes\n", "")
import py_compile
open(f + ".neuf", "w", encoding="utf8", newline="\n").write(s); py_compile.compile(f + ".neuf", cfile=f + ".c_", doraise=True); os.remove(f + ".c_"); os.replace(f + ".neuf", f); print("voir.py a jour")

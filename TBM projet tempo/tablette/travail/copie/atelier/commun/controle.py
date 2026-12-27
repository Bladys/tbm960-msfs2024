# -*- coding: utf-8 -*-
"""Controle des pieces d'une famille. blender --background --python controle.py -- <fichier.blend> [module]
Rend une ligne par defaut trouve, puis RESULTAT. Un maillage doit etre ferme (sauf plaques), sans face nulle, normales vers l'exterieur, avec une couche UV et des finitions connues."""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chemin, famille as FA
import file_attente                                                             # quelques programmes a la fois, selon la memoire libre
import bpy, bmesh, numpy as np
import mouvement as K
from finitions import F
F.update(getattr(FA, "FINITIONS", {}))
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); MOD = A[1] if len(A) > 1 else None
BUDGET = FA.BUDGET; faute = 0; total = {}


def dit(*a):
    global faute
    faute += 1; print("DEFAUT", *a)


for o in sorted((o for o in bpy.data.objects if o.type == "MESH" and "os" in o and (MOD is None or o.get("module") == MOD)), key=lambda o: o.name):
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); T_ = total.setdefault(o.get("module"), {"": 0, "g": 0, "d": 0}); T_[o.get("cote", "")] += n; plaque = o.name.startswith("ETIQUETTE_")
    if o["os"] not in K.GROUPES and o["os"] not in K.CHAINES: dit(o.name, "articulation inconnue", o["os"])
    if n == 0: dit(o.name, "vide"); continue
    if not me.uv_layers: dit(o.name, "sans UV")
    for m in me.materials:
        if m is None or (m.name.split(".")[0] not in F and not m.name.startswith("decor_")): dit(o.name, "finition inconnue", m and m.name)
    if not str(o.get("libelle", "")).strip(): dit(o.name, "sans libelle")
    if any(abs(v - (1 if i == j else 0)) > 1e-6 for i, r in enumerate(o.matrix_world) for j, v in enumerate(r)): dit(o.name, "transformation non appliquee")
    b = bmesh.new(); b.from_mesh(me); ouv = sum(1 for e in b.edges if len(e.link_faces) == 1); multi = sum(1 for e in b.edges if len(e.link_faces) > 2); seuls = sum(1 for v in b.verts if not v.link_faces); nul = sum(1 for f in b.faces if f.calc_area() < 1e-12)
    if not plaque and not o.get("ouvert"):
        if ouv: dit(o.name, "bord ouvert :", ouv, "aretes (mettre o['ouvert']=1 et le justifier si c'est voulu)")
    if multi: dit(o.name, "aretes partagees par plus de deux faces :", multi)
    if seuls: dit(o.name, "sommets seuls :", seuls)
    if nul: dit(o.name, "faces nulles :", nul)
    if not ouv and not multi:
        reste = set(b.faces)                                                    # volume signe de chaque coque
        while reste:
            pile = [reste.pop()]; coque = [pile[0]]
            while pile:
                f = pile.pop()
                for e in f.edges:
                    for g in e.link_faces:
                        if g in reste: reste.discard(g); pile.append(g); coque.append(g)
            c0 = coque[0].verts[0].co; v = 0.0
            for f in coque:
                p = [q.co - c0 for q in f.verts]
                for i in range(1, len(p) - 1): v += p[0].dot(p[i].cross(p[i + 1])) / 6
            if v < 0 and not o.get("creux"): dit(o.name, "coque de %d faces retournee (normales vers l'interieur)" % len(coque)); break
    b.free()
for m, T_ in total.items():
    n = T_[""] + max(T_["g"], T_["d"])                                              # triangles d'un cote : pieces communes et le plus lourd des deux cotes
    print("module %-10s %7d triangles (budget %s)" % (m, n, BUDGET.get(m, "-")))
    if n > BUDGET.get(m, 1e9): dit("module", m, "au-dessus du budget")
print("RESULTAT :", "conforme" if not faute else "%d defaut(s)" % faute)

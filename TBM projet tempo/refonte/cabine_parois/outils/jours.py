# -*- coding: utf-8 -*-
"""Aucun jour, aucun appret visible : des rayons partent des yeux des passagers et du joueur dans toutes les directions ; on releve la premiere piece touchee.
bl jours.py <essai.blend> <contexte.blend> <modules remplaces, separes par des virgules> [pas=0.35] [image=<fichier.png>]
Une peau, une structure ou le vide touches en premier (sauf a travers une vitre) sont un jour : le programme donne la place (x, y, a) et la direction de chaque groupe.
image : carte des premiers objets touches vus du milieu de la cabine."""
import sys, os, math
sys.dont_write_bytecode = True
import bpy, numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; F, CTX, SAUF = A[0], A[1], tuple(A[2].split(",")); O = dict(a.split("=", 1) for a in A[3:]); IN = .0254; PAS = float(O.get("pas", .35))
bpy.ops.wm.open_mainfile(filepath=F); SC = bpy.context.scene; base = lambda n: n[:-4] if len(n) > 4 and n[-4] == "." and n[-3:].isdigit() else n
MIENS = {o.name for o in bpy.data.objects if o.type == "MESH"}
with bpy.data.libraries.load(CTX, link=False) as (a, b): b.objects = a.objects
for o in b.objects:
    if o is None or o.type not in ("MESH", "EMPTY", "ARMATURE"): continue
    if o.type == "MESH" and (o.get("module") in SAUF or base(o.name).startswith("ETIQUETTE_")): continue
    SC.collection.objects.link(o)
for o in list(SC.objects):
    if o.type == "MESH" and (o.hide_get() or base(o.name).startswith(("ETIQUETTE_", "decor_"))): bpy.data.objects.remove(o)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
VITRES = ("VITRAGE", "HUBLOT", "PARE_BRISE", "VERRE", "GLACE", "VITRE"); B = lambda p: Vector((p[0], -p[2], p[1])) * IN; H = lambda v: (v.x / IN, v.z / IN, -v.y / IN)
STRUCT = ("FUSELAGE_MESH", "FUSELAGE_PEAU", "COCKPIT_COQUE", "STRUCTURE", "CADRES", "CLOISON", "PEAU_", "PC_TOLE", "PC_FEUILLE", "KARMAN", "ISSUE_PEAU")
OEILS = dict(gauche_av=(8, 29.7, -186), droite_av=(-8, 29.7, -186), gauche_ar=(8, 29.0, -222), droite_ar=(-8, 29.0, -222), milieu=(0, 22, -200), debout=(0, 26, -168), sol=(0, -6, -205), poste=(0, 26, -140), porte=(30, 24, -214))
lum = {}; T_ = {}; JOURS = {}
for nom, p in OEILS.items():
    o0 = B(p); n = int(180 / PAS); t = {}
    for i in range(n):
        v = math.pi * (i + .5) / n - math.pi / 2; m = max(1, int(2 * n * math.cos(v)))
        for j in range(m):
            u = 2 * math.pi * (j + .5) / m; d = Vector((math.cos(v) * math.cos(u), math.cos(v) * math.sin(u), math.sin(v))); q = o0; vu = None; face = 0.0
            for _ in range(8):                                                     # les vitres se traversent
                ok, x, nr, _, ob, _ = SC.ray_cast(dg, q, d)
                if not ok: vu = "(ciel)"; break
                b_ = base(ob.name)
                if any(k in b_ for k in VITRES) and "CADRE" not in b_:
                    m_ = ob.material_slots[0].material.name.lower() if ob.material_slots and ob.material_slots[0].material else ""
                    if any(k in m_ for k in ("vitr", "verre", "glace", "teint")) or "VITRAGE" in b_: q = x + d * 1e-4; vu = "vitre"; continue
                vu = b_; face = nr.dot(d); break
            if vu == "(ciel)" and q is not o0: vu = "(ciel par une vitre)"
            t[vu] = t.get(vu, 0) + 1
            if vu == "(ciel)" or (vu or "").startswith(STRUCT): JOURS.setdefault((nom, vu), []).append((H(x) if vu != "(ciel)" else None, (round(d.x, 2), round(d.z, 2), round(-d.y, 2)), round(face, 2)))
    T_[nom] = t
tot = {}
for t in T_.values():
    for k, v in t.items(): tot[k] = tot.get(k, 0) + v
print("RESULTAT premiers objets touches :", ", ".join("%s %d" % kv for kv in sorted(tot.items(), key=lambda kv: -kv[1])[:70]))
for (nom, vu), L in sorted(JOURS.items()):
    P = np.array([q[0] for q in L if q[0] is not None])
    if len(P):                                                                     # groupes de points proches
        reste = np.ones(len(P), bool); g = []
        while reste.any() and len(g) < 12: c = P[np.nonzero(reste)[0][0]]; m = reste & (np.linalg.norm(P - c, axis=1) < 5); g.append("%d vers (%.1f, %.1f, %.1f)" % ((int(m.sum()),) + tuple(P[m].mean(0)))); reste &= ~m
        print("JOUR oeil %-10s %-22s %4d rayons : %s" % (nom, vu, len(L), " ; ".join(g)))
    else: print("JOUR oeil %-10s %-22s %4d rayons, directions %s" % (nom, vu, len(L), [q[1] for q in L[:6]]))

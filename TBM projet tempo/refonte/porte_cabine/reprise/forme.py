# -*- coding: utf-8 -*-
"""Forme seule, en argile : reconstruit quelques pieces du module (fonctions de L_) et les rend avec le reste de la porte prise dans un essai.
bl forme.py <sortie> pieces=garniture_basse,retour,... base=<fus1.blend> vues=nom1,nom2 [larg=1000] [couleur=1] [dos=1]"""
import sys, os, math, time
sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index("--") + 1:]; O = dict(a.split("=", 1) for a in A[1:]); SF = O.get("sf") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "avion", "src", "fuselage"); sys.path.insert(0, os.path.abspath(SF))
import bpy, numpy as np
from mathutils import Matrix, Vector
T0 = time.time(); IN = .0254; Bv = lambda p: Vector((p[0] * IN, -p[2] * IN, p[1] * IN))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
import pieces_fus_porte_cabine as P
from geo import objet
import atlas as AT
print("module lu en %.0f s" % (time.time() - T0), flush=True)
voulu = [q for q in O.get("pieces", "").split(",") if q]; neufs = []
import inspect
src = inspect.getsource(P.pieces)
class Arret(Exception): pass
# on rejoue pieces() en ne construisant que les fonctions voulues : les autres rendent None et leurs lignes sont ignorees
class Vide:
    def __getitem__(s, i): return s
    def __add__(s, o): return s
    __radd__ = __add__
    def __iter__(s): return iter([s] * 6)
V_ = Vide(); garde = set(voulu) | {"dict"}
g = P.__dict__; vrais = {}
for n, f in list(g.items()):
    if inspect.isfunction(f) and f.__module__ == P.__name__ and n not in ("pieces", "etiquettes") and n not in voulu and ("(%s(" % n in src or " %s(" % n in src): vrais[n] = f
def faux(n): return lambda *a, **k: V_
code = src
espace = dict(g); espace.update({n: faux(n) for n in vrais}); lisse0 = P.lisse; espace["lisse"] = lambda p, *a: V_ if p is V_ else lisse0(p, *a); espace["_garde"] = (lambda p, *a: V_ if p is V_ else P._garde(p, *a)); espace["etiquettes"] = lambda: None
RB0 = P.RB
class RBx:
    def __getattr__(s, n): return getattr(RB0, n)
    def dict_ruban(s, nom, os_, p, *a, **k): return dict(p=V_, nom=nom) if p is V_ else RB0.dict_ruban(nom, os_, p, *a, **k)
espace["RB"] = RBx()
if voulu:
    exec(code, espace); L = [d for d in espace["pieces"]() if d["p"] is not V_]
else: L = []
P._OBJ.update(espace.get("_OBJ", {}))
SC = bpy.context.scene
for d in L:
    t = time.time(); p = d["p"]; o = p if hasattr(p, "data") else objet(p, d["nom"], angle=getattr(p, "angle", 35.0)); o.name = d["nom"]
    if o.name not in SC.collection.objects: 
        for c in list(o.users_collection): c.objects.unlink(o)
        SC.collection.objects.link(o)
    if o.get("normales") != "champ": AT.normales_ponderees(o)
    o.data.calc_loop_triangles(); neufs.append(o.name); print("piece %-26s %6d triangles" % (o.name, len(o.data.loop_triangles)), flush=True)
print("pieces en %.0f s" % (time.time() - T0), flush=True)
if O.get("base"):
    with bpy.data.libraries.load(O["base"], link=False) as (a, b): b.objects = [n for n in a.objects if n not in neufs and (n.startswith("PC_") or n.startswith("VITRE_HUBLOT") and "F3" in n or n.startswith("KARMAN_COIN"))]
    ote = [q for q in O.get("ote", "").split(",") if q]
    for o in b.objects:
        if o and o.type == "MESH" and o.get("os") not in ("FUSELAGE",) and not any(o.name.startswith(q) for q in ote): SC.collection.objects.link(o)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A[0] + ".blend"), compress=False)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tir.py"), encoding="utf-8").read())

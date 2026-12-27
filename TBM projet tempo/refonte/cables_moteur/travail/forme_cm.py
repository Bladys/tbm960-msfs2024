# -*- coding: utf-8 -*-
"""Essai de FORME en quelques secondes : construit seulement quelques pieces du moteur, de l'entourage ou du capot, avec la couleur de leur finition, sans cuisson ni texture.
bl forme_moteur.py <sortie.blend> fonction=tubes_prelevement,durites      (noms de fonctions de pieces_moteur, pieces_alentour, pieces_bati, pieces_capot appelees dans construire_moteur.py ; nom:argument pour les pieces a deux cotes, tirant_porte:1 a gauche, tirant_porte:-1 a droite)
Affiche les noms des pieces construites, leurs triangles, et la ligne remplace= a donner a regarde.py :
bl regarde.py <sortie.blend> <image.png> contexte=<TBM960_MOTEUR.blend complet> remplace=NOM1,NOM2 video=865d etat=capot_g:1
Les pieces mobiles (tirant, tige, portes) suivent celles qu'elles remplacent dans le contexte."""
import sys, os, ast, time
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(os.path.dirname(os.path.dirname(ICI)), "essais", "cables_moteur", "src"); sys.path.insert(0, S)
import bpy
import geo; geo.SENS_SUIT = True
from geo import *
from finitions import F as FIN
import pieces_moteur, pieces_alentour, pieces_bati, pieces_capot
A = sys.argv[sys.argv.index("--") + 1:]; SORTIE = A[0]; O = dict(a.split("=", 1) for a in A[1:]); T0 = time.time(); D = {"M": pieces_moteur, "A": pieces_alentour, "G": pieces_capot}
NOMS = dict(plenum=("PLENUM", "PLENUM_RACCORD"), caisson=("CAISSON_ISOLE", "CAISSON_FERRURES"), conduit_admission=("CONDUIT_ADMISSION", "CONDUIT_BRIDES"), tuyere=("TUYERE_ADMISSION",), cadre_joints=("CADRE_PORTES", "JOINT_ROUGE"))
for n in ast.walk(ast.parse(open(os.path.join(S, "construire_moteur.py"), encoding="utf-8").read())):       # noms des pieces, lus dans les appels pose(P.fonction(), "NOM", ...) et poses(P.fonction(), (("NOM", ...), ...))
    if isinstance(n, ast.Call) and getattr(n.func, "id", "") in ("pose", "poses") and n.args and isinstance(n.args[0], ast.Call) and isinstance(n.args[0].func, ast.Attribute):
        f = n.args[0].func.attr; q = n.args[1]
        if isinstance(q, ast.Constant): NOMS.setdefault(f, (q.value,))
        elif isinstance(q, ast.Tuple): NOMS.setdefault(f, tuple(e.elts[0].value for e in q.elts if isinstance(e, ast.Tuple)))
        elif isinstance(q, ast.BinOp) and isinstance(q.left, ast.Constant): NOMS.setdefault(f, (q.left.value + "*",))
COTE = dict(tirant_porte=("TIRANT_*", "TIGE_*"))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
FAIT = []
for q in O["fonction"].split(","):
    f, _, arg = q.partition(":"); m = next((x for x in (pieces_moteur, pieces_alentour, pieces_bati, pieces_capot) if hasattr(x, f)), None)
    if m is None: print("fonction inconnue :", f); continue
    r = getattr(m, f)(*([int(arg)] if arg else [])); noms = [x.replace("*", "G" if arg == "1" else "D" if arg else "") for x in COTE.get(f, NOMS.get(f, (f.upper(),)))]; r = [x for x in (r if isinstance(r, (tuple, list)) else (r,)) if hasattr(x, "f") or hasattr(x, "data")]
    for p, n in zip(r, noms):
        o = p if hasattr(p, "data") else objet(p, n, angle=getattr(p, "angle", 35.0)); o.name = o.data.name = n; o["os"] = n if n.startswith(("TIRANT", "TIGE")) else "FIXE"; o["essai_de_forme"] = 1
        if not o.users_collection: bpy.context.scene.collection.objects.link(o)
        o.data.calc_loop_triangles(); FAIT.append(n); print("  %-26s %6d triangles, %6d sommets" % (n, len(o.data.loop_triangles), len(o.data.vertices)))
for m in bpy.data.materials:                                                    # couleur, rugosite et metal de la finition ; un leger grain ne s'y voit pas : la matiere se juge avec essai_moteur.sh
    q = FIN.get(m.name); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    if q: b.inputs["Base Color"].default_value = (*q[0], 1); b.inputs["Roughness"].default_value = q[1]; b.inputs["Metallic"].default_value = q[2]
    else: print("  finition inconnue de finitions.py :", m.name); b.inputs["Base Color"].default_value = (.8, 0, .8, 1)
for o in list(bpy.data.objects):
    if o.name not in FAIT: bpy.data.objects.remove(o)
os.makedirs(os.path.dirname(os.path.abspath(SORTIE)), exist_ok=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SORTIE), compress=True)
print("remplace=" + ",".join(FAIT), " %.1f s" % (time.time() - T0), flush=True)

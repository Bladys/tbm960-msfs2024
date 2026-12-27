# -*- coding: utf-8 -*-
"""Meme scene que refonte/outils/regarde.py (contexte, etat, lampes, exposition), avec les cameras de vues_m.py.
bl regarde_m.py <fichier fini> <dossier/prefixe> cams=table,gros calees=p02av,p06 [options de regarde.py]      ->  <prefixe>_<vue>.png"""
import sys, os
sys.dont_write_bytecode = True
ANCIENS = "cabine_meubles,CABINE_TABLE,CABINE_SOUTE_,CABINE_RAILS,CABINE_PLANCHER,CABINE_MUR_BAS,CABINE_FILET,CABINE_ECRAN_CONFORT,CABINE_ARMOIRES,CABINE_ACCOUDOIRS_PAROIS,ETIQUETTE_CAB_FUMER,ETIQUETTE_CAB_FILET,ETIQUETTE_CAB_CENT_KG"          # pieces de la 0.7.0 que ce module remplace (dans le fichier fini elles sont du module cabine)
if not any(x.startswith("remplace=") for x in sys.argv) and any(x.startswith("contexte=") for x in sys.argv): sys.argv.append("remplace=" + ANCIENS)
ICI = os.path.dirname(os.path.abspath(__file__)); RG = os.path.join(os.path.dirname(os.path.dirname(ICI)), "outils", "regarde.py"); sys.path.insert(0, ICI); src = open(RG, encoding="utf-8").read(); i = src.index('if "centre" in O or not ('); G = {"__file__": RG, "__name__": "__main__"}; exec(compile(src[:i], RG, "exec"), G)
import bpy
import vues_m as VM
if not bpy.app.background: print('lance avec une fenetre : arret'); sys.stdout.flush(); os._exit(0)          # la variable O d'un script avait remplace les options de Blender
O, S = G["O"], G["S"]
if "sans" in O:
    for o in bpy.data.objects:
        if o.type == "MESH" and G["base"](o.name).startswith(tuple(O["sans"].split(","))): o.hide_render = True
if O.get("table") == "1":          # preuve du mouvement propose : panneau bascule de 18 degres, table posee dessus et depliee (rien n'est anime dans le modele)
    import numpy as np, math
    from mathutils import Matrix
    sys.path.insert(0, os.path.join(ICI, "v2")); sys.path.append(os.path.normpath(os.path.join(ICI, "..", "..", "avion", "src", "fuselage"))); import pieces_fus_cabine_meubles as PM
    BM = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]) @ np.eye(4); BM[:3] *= .0254; (A0, B0), (A1, B1) = PM.pose_table(0), PM.pose_table(1); t = math.radians(-float(O.get("bascule", 18))); px, py = -21.2, -7.1; R_ = np.array([[math.cos(t), -math.sin(t), 0, 0], [math.sin(t), math.cos(t), 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]]); T_ = np.eye(4); T_[:2, 3] = px, py; bpy.context.view_layer.update(); n_ = 0
    for noms, D in ((("CABINE_TABLE_BATTANT", "CABINE_TABLE_CHARNIERES"), B1 @ np.linalg.inv(B0)), (("CABINE_TABLE_PANNEAU", "ETIQUETTE_MEU_PUSH"), T_ @ R_ @ np.linalg.inv(T_)), (("CABINE_TABLE", "CABINE_TABLE_FERRURES"), A1 @ np.linalg.inv(A0))):
        for o in bpy.data.objects:
            if o.type == "MESH" and not o.hide_render and G["base"](o.name) in noms: o.matrix_world = Matrix((BM @ D @ np.linalg.inv(BM)).tolist()) @ o.matrix_world; n_ += 1
    print("table ouverte : %d objets poses" % n_)
for v in (x for x in O.get("cams", "").split(",") if x): e, c, f, w, h = VM.VUES[v]; VM.libre("%s_%s.png" % (S, v), e, c, f, w, h)
for v in (x for x in O.get("calees", "").split(",") if x): f, n, t, k, _ = VM.CALEES[v]; VM.calee("%s_%s.png" % (S, v), f, n, t, k, 1200)

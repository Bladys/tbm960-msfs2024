# -*- coding: utf-8 -*-
"""bl serie.py <fichier fini.blend> <dossier d'images> <plan.txt> [passes=32] [large_photo=1300]
Toutes les images de controle en une seule ouverture de Blender (la file d'attente est longue). Une ligne du plan par image :
  etat ; v ; 865d            image de la video, meme camera (865d@x0:y0:x1:y1@nom : un detail)
  etat ; c ; nom ; centre ; dir ; large [; expo [; taille]]      vue libre, pouces, sans l'etirement du calage video"""
import sys, os
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
A0 = sys.argv[sys.argv.index("--") + 1:]; F, D, PLAN = A0[:3]; sys.argv = sys.argv[:sys.argv.index("--") + 1] + [F, D + "/x.png"] + [a for a in A0[3:] if "=" in a]
import vue_bc
T_ = vue_bc.T_
for a, b in (('if "video" in O:', 'def rend_video():'), ('if "centre" in O or not', 'if False and not')):
    assert T_.count(a) == 1, a; T_ = T_.replace(a, b)
G = dict(vars(vue_bc)); G.update(__file__=vue_bc.F_R, __name__="serie"); os.makedirs(D, exist_ok=True); exec(compile(T_, vue_bc.F_R, "exec"), G)
import bpy
O, SC = G["O"], G["SC"]; avant = None; W0, H0 = G["W"], G["H"]
for ligne in open(PLAN, encoding="utf-8"):
    q = [x.strip() for x in ligne.split("#")[0].split(";")]
    if len(q) < 3: continue
    if q[0] != avant: G["pose_etat"](G["lit"](q[0])); avant = q[0]
    try:
        if q[1] == "v":
            O["video"] = q[2]; G["rend_video"]()
            for e in [o for o in bpy.data.objects if o.name.startswith("ETIRE_VIDEO")]:      # rend la scene comme elle etait
                for o in [o for o in bpy.data.objects if o.parent is e]: o.parent = None
                bpy.data.objects.remove(e)
            SC.render.resolution_x, SC.render.resolution_y = W0, H0; bpy.context.view_layer.update()
        else:
            f = os.path.join(D, q[2] + ".png"); os.makedirs(os.path.dirname(f), exist_ok=True); SC.view_settings.exposure = float(q[6]) if len(q) > 6 and q[6] else 0.0
            if len(q) > 7: SC.render.resolution_x, SC.render.resolution_y = (int(x) for x in q[7].split("x"))
            G["vue"](f, q[3], q[4], q[5]); SC.view_settings.exposure = 0.0; SC.render.resolution_x, SC.render.resolution_y = W0, H0
    except Exception as x: print("ECHEC", ligne.strip(), repr(x), flush=True)
print("serie finie", flush=True)

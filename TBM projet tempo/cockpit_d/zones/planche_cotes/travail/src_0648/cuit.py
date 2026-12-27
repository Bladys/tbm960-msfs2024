# -*- coding: utf-8 -*-
"""cuit.py : ouvre travail/monte.blend (fait par construit.py), cuit les trois cartes, met la matiere finale, controle, livre la forme basse et rend les vues de la forme basse texturee.

blender -b --factory-startup -t 4 --python cuit.py -- [taille=4096] [images=oeil,gtc] [ech=64] [controle] [livre] [sans_cuisson]
Une cuisson arretee reprend ou elle en etait."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import bpy
Z_ = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes"; T_ = time.time(); a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; opt = dict(x.split("=", 1) for x in a if "=" in x); taille = int(opt.get("taille", 4096))
bpy.ops.wm.open_mainfile(filepath=Z_ + "/travail/monte.blend", load_ui=False)
import construit as K
from construit import *
import cuire
MA.habille(); tex = Z_ + "/travail/texture_%d" % taille; os.makedirs(tex, exist_ok=True)
vitres = [o for o in coll("BAS").objects if o.name.endswith("_VERRE")]      # une vitre ne doit pas faire d'ombre sur ce qu'elle couvre
if "sans_cuisson" not in a:
    for o in vitres: coll("BAS").objects.unlink(o)
    cuire.zone(ZONE, taille, sortie=tex)
    for o in vitres: coll("BAS").objects.link(o)
    print("cuisson finie en %.0f s" % (time.time() - T_), flush=True)
finalise(ZONE)
if "livre" in a:                                         # tout est pret a cote, puis change de nom d'un coup : sortie/ n'est jamais a moitie ecrit
    import shutil
    K.livre_formes((("HAUT", "haut"),)); d = Z_ + "/sortie/texture/"; os.makedirs(d, exist_ok=True); N = ["CKP_PLANCHE_B_%s.png" % x for x in ("ALBD", "COMP", "NORM")]
    for n in N: shutil.copyfile(tex + "/" + n, d + n + ".neuf")
    for n in N: os.replace(d + n + ".neuf", d + n)
    MA.texturee("CKP_PLANCHE_B", Z_ + "/sortie/texture"); K.livre_formes((("BAS", "bas"),)); print("depot complet a", time.strftime("%H:%M:%S"), flush=True)
else: MA.texturee("CKP_PLANCHE_B", tex)
K.ALLUMES |= K.SCENES.get(opt.get("allume", ""), set())
if "images" in opt: RE.prepare(opt.get("lumiere", "studio"), int(opt.get("ech", 64))); K.images(opt["images"], False, True, "_t")
if "nuit" in opt: G.matiere(Z_ + "/travail/atlas", nuit=float(opt.get("force", 1.1))); RE.prepare("nuit", int(opt.get("ech", 64))); K.images(opt["nuit"], False, True, "_n")      # gravures eclairees, poste dans le noir : a comparer a la photo 03f
if "controle" in a:
    import controle, livraison
    controle.tout(ZONE); L = livraison.defauts(ZONE, [o for o in coll("BAS").objects if o.type == "MESH"]); print("livraison : %d defaut(s)" % len(L)); [print("   -", x) for x in L]
print("cuit.py fini en %.0f s" % (time.time() - T_), flush=True)

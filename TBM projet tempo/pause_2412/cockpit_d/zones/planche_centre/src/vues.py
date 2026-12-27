# -*- coding: utf-8 -*-
"""vues.py : images des fichiers livres (sortie/planche_centre_bas.blend et ses cartes), seuls ou avec les zones voisines.
Dans Blender : blender -b --factory-startup --python vues.py -- zones=planche_centre[,planche_cotes] im=oeil,gmc suf=_f [ech=64]"""
import sys
sys.dont_write_bytecode = True
Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/"; S = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"
for q in (S, Z + "src"):
    if q not in sys.path: sys.path.insert(0, q)
import construit as CT, assemble as AS, atelier as A, rendu as RE
k = dict(q.split("=") for q in sys.argv[sys.argv.index("--") + 1:]); AS.ATLAS = Z + "travail/atlas_vues"      # rien n'est ecrit dans le socle
A.vide(); L, d = AS.reunit(k.get("zones", "planche_centre").split(",")); print("defauts :", d); AS.habille(L); AS.textes(L); AS.hautes(L); RE.prepare("studio", int(k.get("ech", 64)), tuple(int(v) for v in k.get("taille", "1280x720").split("x"))); mo = CT.montre


def montre(haut):
    """Mes voyants d'un vol en croisiere ; ceux des autres zones restent eteints. Les formes basses remplacees par une forme haute restent cachees."""
    for o in A.coll("BAS").objects:
        if "_LUM" in o.name: o.hide_render = o.name not in CT.VOL


CT.montre = montre; CT.images(k["im"].split(","), False, k.get("suf", "_f"))

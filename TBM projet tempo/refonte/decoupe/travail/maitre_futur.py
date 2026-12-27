# -*- coding: utf-8 -*-
"""Fichier maitre d'essai qui ressemble a celui de la refonte : l'avion d'aujourd'hui, ou les modules deja refaits (refonte/essais/<zone>/projet/TBM960_FUSELAGE.blend) remplacent les anciens.
Sert a eprouver exporter_fus.py avec les nouvelles planches (F, P, T, C, G, S, H, N, U, R, M, X) ; ne touche a aucun fichier de la chaine.
bl maitre_futur.py <maitre de depart> <maitre a ecrire> <faces_vues 0|1> <maitre d'essai 1> [maitre d'essai 2...]"""
import bpy, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.environ["SF"])
import msfs
A = sys.argv[sys.argv.index("--") + 1:]; SRC, DST, VUES, ESSAIS = A[0], A[1], int(A[2]), A[3:]
msfs.active(); bpy.ops.wm.open_mainfile(filepath=SRC); SC = bpy.context.scene
ANCIENS = {"cabine_parois": "cabine", "cabine_meubles": "cabine", "sieges": "cabine"}      # le module cabine d'aujourd'hui est d'un seul bloc : ses pieces restent, les nouvelles s'y ajoutent sous un autre nom si besoin
avant = {o.name for o in bpy.data.objects if o.type == "MESH"}; ajoutes = 0
for f in ESSAIS:
    with bpy.data.libraries.load(f, link=False) as (d, v): v.objects = [n for n in d.objects]
    N = [o for o in v.objects if o is not None and o.type == "MESH" and len(o.data.polygons) and o.get("module")]
    base = lambda o: o.name[:-4] if o.name[-4:-3] == "." and o.name[-3:].isdigit() else o.name
    mods = {o["module"] for o in N}; oter = [o for o in bpy.data.objects if o.type == "MESH" and o not in N and (o.get("module") in mods - set(ANCIENS) or o.name in {base(x) for x in N})]
    print(os.path.basename(os.path.dirname(os.path.dirname(f))), "modules", sorted(mods), ": %d pieces a la place de %d" % (len(N), len(oter)), "planches", "".join(sorted({o["atlas"] for o in N})))
    for o in oter: bpy.data.objects.remove(o)
    for o in N:
        o.modifiers.clear(); o.parent = None; o.name = base(o)
        if o.name not in SC.collection.all_objects: SC.collection.objects.link(o)
        for s in o.material_slots:
            b = s.material.name if s.material else ""
            if b[-4:-3] == "." and b[-3:].isdigit() and b[:-4] in bpy.data.materials: s.material = bpy.data.materials[b[:-4]]
    ajoutes += len(N)
    for o in [x for x in v.objects if x is not None and x not in N]: bpy.data.objects.remove(o)
SC["faces_vues"] = VUES
T = [o for o in bpy.data.objects if o.type == "MESH" and len(o.data.polygons)]; doubles = [o.name for o in T if o.name[-4:-3] == "." and o.name[-3:].isdigit()]
print("pieces : %d avant, %d apres, %d ajoutees ; noms en double : %s" % (len(avant), len(T), ajoutes, doubles[:8] or "aucun")); print("planches :", "".join(sorted({o["atlas"] for o in T}))); print("matieres :", sorted({s.material.name for o in T for s in o.material_slots if s.material}))
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=DST, copy=True, compress=True); print("ecrit", DST, flush=True)

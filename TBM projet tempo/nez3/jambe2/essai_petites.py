# -*- coding: utf-8 -*-
"""Essai rapide des petites pieces (mastic, raccord, butees, index, axes) posees dans l'apercu du fut, sans attendre la construction complete."""
import sys
sys.dont_write_bytecode = True; J = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/jambe2/"; sys.path.insert(0, J + "src")
import bpy, numpy as np, time
t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=J + "t/essai_fut.blend")
import cotes_train as K, geo, pieces_train_corps as C, pieces_train_bas as B
MAT = {m.name: m for m in bpy.data.materials}
for nom, fn in (("CORPS_MASTIC", C.mastic), ("CORPS_VALVE", C.valve), ("CORPS_BUTEES", C.butees), ("BAS_INDEX", B.index), ("BAS_BOULON_HAUT", B.boulon_haut), ("BAS_BOULON_BAS", B.boulon_bas)):
    old = bpy.data.objects.get(nom)
    if old is None: print("absent", nom); continue
    p = fn(); o = p if hasattr(p, "data") else geo.objet(C.net(p).T(K.T2H), nom + "_essai"); me = o.data
    W = np.linalg.inv(np.array(old.matrix_world)); co = np.array([v.co for v in me.vertices]); a = np.array([v.co for v in old.data.vertices])
    print(nom, len(me.polygons), "faces ; boite neuve", np.round(co.min(0), 3), np.round(co.max(0), 3), "ancienne", np.round(a.min(0), 3), np.round(a.max(0), 3), [m.name if m else None for m in me.materials])
    for i, m in enumerate(me.materials):
        n = m.name.split(".")[0] if m else ""
        if n in MAT: me.materials[i] = MAT[n]
        else: print("  matiere absente de la base", n)
    old.data = me; bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=J + "t/essai_petites.blend", copy=True); print("ecrit", round(time.time() - t0, 1))
import bmesh
for nom in ("CORPS_MASTIC", "CORPS_VALVE", "CORPS_BUTEES", "BAS_INDEX", "BAS_BOULON_HAUT", "BAS_BOULON_BAS"):
    o = bpy.data.objects[nom]; bm = bmesh.new(); bm.from_mesh(o.data); print("CONTROLE", nom, "triangles", sum(len(f.verts) - 2 for f in bm.faces), "bords ouverts", sum(1 for e in bm.edges if len(e.link_faces) == 1), "aretes a 3 faces", sum(1 for e in bm.edges if len(e.link_faces) > 2)); bm.free()

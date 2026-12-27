# -*- coding: utf-8 -*-
"""Memes images que rendre.py, mais depuis TBM960_HELICE.blend seul (le nez n'est pas assemble ici).
blender --background --python rendre_helice.py -- <dossier du projet> <dossier des images> <vues> <largeur> <echantillons>"""
import sys, os
sys.dont_write_bytecode = True
import bpy
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/helice/src/rendre.py"
t = open(R, encoding="utf-8").read().replace("\r\n", "\n")
def r(a, b):
    global t
    assert t.count(a) >= 1, a[:60]; t = t.replace(a, b)
r('"TBM960_ENSEMBLE.blend"', '"TBM960_HELICE.blend"')
r('CMD = bpy.data.objects["COMMANDES"]', 'CMD = bpy.data.objects.get("COMMANDES") or bpy.data.objects.new("COMMANDES", None); print("collections", [c.name for c in bpy.data.collections], "commandes", dict(CMD.items()) if CMD.keys() else {})')
r('for o in list(bpy.data.collections["PRESENTATION"].objects):', 'for o in list(bpy.data.objects):')
r('cam = SC.camera;', 'cam = SC.camera or bpy.data.objects.new("cam_h", bpy.data.cameras.new("cam_h"));\nif cam.name not in SC.collection.all_objects: SC.collection.objects.link(cam)\nSC.camera = cam;')
exec(compile(t, "rendre_patch", "exec"))

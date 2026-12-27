# -*- coding: utf-8 -*-
"""Squelette de l'helice et animation PROPELLER_PITCH (image = 90 - calage, 0 a 360)."""
import math
import bpy
from mathutils import Matrix, Vector, Quaternion
import cotes as C
from geo import IN, VERS_BLENDER
from pieces_pale import mat_pale

B0 = C.BETA_MILIEU                                   # calage de la pose de repos
OS = ["FIXE"] + ["PALE_%d" % (k + 1) for k in range(5)] + ["FOURCHE", "BETA"]


def cree(nom, coll, prefixe="", os_=OS):
    """Squelette dans le repere Blender : nez vers -Y, haut +Z."""
    arm = bpy.data.armatures.new(nom); rig = bpy.data.objects.new(nom, arm); coll.objects.link(rig)
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = rig; rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")

    def un(n, tete, queue, roulis, parent=None):
        b = arm.edit_bones.new(prefixe + n); b.head = Vector(tete) * IN; b.tail = Vector(queue) * IN; b.align_roll(Vector(roulis)); b.parent = parent; b.use_deform = True
        return b
    racine = un("FIXE", (0, 2.0, 0), (0, -2.0, 0), (0, 0, 1))
    for k in range(5):
        er = VERS_BLENDER[:3, :3] @ mat_pale(k, B0)[:3, 2]
        un("PALE_%d" % (k + 1), er * 3.6, er * 12.0, (0, -1, 0), racine)
    if "FOURCHE" in os_:
        un("FOURCHE", (0, 0, 0), (0, -5.0, 0), (0, 0, 1), racine)
    if "BETA" in os_:
        un("BETA", (0, 5.2, 0), (0, 1.5, 0), (0, 0, 1), racine)
    bpy.ops.object.mode_set(mode="OBJECT")
    return rig


def courbes(a):
    if hasattr(a, "fcurves"):
        return list(a.fcurves)
    return [fc for l in a.layers for s in l.strips for bag in s.channelbags for fc in bag.fcurves]


def anime(rig, act, prefixe=""):
    """Pose les cles du pas. Les limites sont celles du PIM : au-dela, le mecanisme reste en butee."""
    rig.animation_data_create(); rig.animation_data.action = act
    pb = rig.pose.bones
    for b in pb:
        b.rotation_mode = "QUATERNION"
    cles = sorted(set([0, 90 - C.BETA_DRAPEAU, 90 - C.BETA_REVERSE, 90 - C.BETA_PETIT_PAS - C.MARGE_BETA, 360] + list(range(4, 100, 3))))
    for fr in cles:
        b = C.borne(90 - fr); d = math.radians(b - B0)
        for k in range(5):
            p = pb[prefixe + "PALE_%d" % (k + 1)]; p.rotation_quaternion = Quaternion((0, 1, 0), d); p.keyframe_insert("rotation_quaternion", frame=fr)
        for n, f in (("FOURCHE", C.course_fourche), ("BETA", C.course_beta)):
            if prefixe + n in pb:
                pb[prefixe + n].location = (0, f(b) * IN, 0); pb[prefixe + n].keyframe_insert("location", frame=fr)
    for fc in courbes(act):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"

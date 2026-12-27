# -*- coding: utf-8 -*-
"""Courbes d'une action Blender, anciennes ou nouvelles (couches)."""


def courbes(a):
    if hasattr(a, "fcurves"): return list(a.fcurves)
    return [fc for l in a.layers for s in l.strips for bag in s.channelbags for fc in bag.fcurves]

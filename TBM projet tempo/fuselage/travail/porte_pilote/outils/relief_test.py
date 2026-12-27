# -*- coding: utf-8 -*-
"""charge pieces_fus_porte_pilote hors de Blender (bpy factice) : contours, relief et champs utilisables avec numpy seul."""
import types, sys, os
os.environ.setdefault("PP_CACHE", "1")
class _Rien:
    def __getattr__(s, k): return _Rien()
    def __call__(s, *a, **k): return _Rien()
    def __iter__(s): return iter(())
class _Mod(types.ModuleType):
    def __getattr__(s, k):
        if k.startswith("__"): raise AttributeError(k)
        return _Rien()
for _m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"): sys.modules.setdefault(_m, _Mod(_m))
from commun import *
import math, time, os
import pieces_fus_porte_pilote as PPM
def _rot(axe, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); M = np.eye(4); i, j = {"X": (1, 2), "Y": (2, 0), "Z": (0, 1)}[axe]; M[i, i] = M[j, j] = c; M[i, j], M[j, i] = -s, s; return M
PPM.rot = _rot
globals().update({k: v for k, v in vars(PPM).items() if not k.startswith("__")})
def touche(o, d, f, t0=20., t1=220., pas=.05):
    """premier point du rayon o + t d ou f(P) <= 0"""
    t = np.arange(t0, t1, pas); P = o + t[:, None] * d / np.linalg.norm(d); v = f(P); i = np.nonzero(v <= 0)[0]
    if not len(i): return None
    i = i[0]
    if i == 0: return P[0]
    k = v[i - 1] / (v[i - 1] - v[i]); return P[i - 1] + k * (P[i] - P[i - 1])

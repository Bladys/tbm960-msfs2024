# importe mes modules hors de Blender, pour mesurer : bpy, bmesh et mathutils sont remplaces par des coquilles vides
import sys, types
class _M(types.ModuleType):
    def __getattr__(s, n):
        if n.startswith("__"): raise AttributeError(n)
        return _M(n)
    def __call__(s, *a, **k): return _M("x")
for n in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry", "mathutils.kdtree"): sys.modules.setdefault(n, _M(n))
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/cabine_parois/arbre/src"; sys.path[:0] = [R + "/fuselage", R]; sys.dont_write_bytecode = True
